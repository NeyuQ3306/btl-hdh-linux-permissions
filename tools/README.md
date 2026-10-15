# Bộ thu số liệu CSV v1

`collect_metrics.py` dùng Python 3.10+ và thư viện chuẩn, đọc một unit systemd đã
được runner tạo. Công cụ không tạo tải, đặt giới hạn, dừng unit hoặc cleanup.
Schema đang là đề xuất trong [data-format.md](../docs/data-format.md).

## Điều kiện và giao thức tích hợp

Chạy trong VM Linux có systemd và cgroup v2; bộ thu và systemd phải nhìn thấy
cùng cây cgroup, với mount gốc đầy đủ. Bộ thu phải nằm ngoài cây con của unit.
Với `--systemd-scope user`, chạy bằng đúng tài khoản sở hữu user manager;
không dùng `sudo` làm mất kết nối tới manager này.

Runner cần thực hiện trình tự sau:

1. Tạo unit có tên riêng cho lần chạy, không tự restart. Wrapper trong unit chờ
   tín hiệu bắt đầu; chưa chạy phần công việc CPU hoặc cấp phát RAM. Giữ wrapper
   sống trong cgroup kể cả sau khi tiến trình workload kết thúc hoặc bị OOM.
   Chỉ giữ trạng thái unit bằng `RemainAfterExit` không bảo đảm giữ được cgroup.
2. Chạy bộ thu từ terminal/runner bên ngoài cgroup đó. Bộ thu lấy `ControlGroup`
   từ `systemctl show`, kiểm tra membership của chính nó và MainPID, ghi mẫu đầu.
   Với `.scope` không có MainPID, truyền PID của wrapper bằng `--workload-pid`.
3. Đọc đường dẫn output ở dòng stdout đầu tiên; chờ `ready.json` trong đó.
   Nếu bộ thu thoát trước khi có ready, hủy lần đo và giữ log lỗi. Khi ready xuất
   hiện, runner mới cho workload bắt đầu và ghi stdout/stderr vào hai đường dẫn
   trong ready. Đây là log workload thật; bộ thu không tạo log rỗng thay thế.
4. Sau khi workload kết thúc, đóng/flush hai log và ghi `finish.json` bằng cách
   ghi tệp tạm rồi rename nguyên tử. `run_id` phải khớp ready. Ghi đúng một trong
   `exit_code` (0–255) hoặc `signal` (1–64); CPU thành công cần thời gian workload
   tự đo bằng monotonic. Bộ thu không lấy thời gian polling thay thế.
5. Giữ nguyên unit/cgroup đến khi bộ thu thoát. Bộ thu đọc mẫu cuối, xuất CSV và
   metadata. Sau đó runner thu trạng thái kết thúc/cleanup của mình vào tệp riêng
   trong thư mục run; không sửa snapshot hoặc metadata đã xuất.

Ví dụ nội dung `finish.json` (chỉ minh họa giao thức, không phải kết quả đo):

```json
{
  "run_id": "<run_id đọc từ ready.json>",
  "exit_code": 0,
  "elapsed_seconds": 12.345
}
```

Nếu workload bị kill, dùng `"signal": 9` thay cho `exit_code`, và bỏ thời gian
hoàn thành. Chỉ ghi `finish.json` sau khi xác nhận workload đã kết thúc, không
dùng việc một mẫu RAM đạt giới hạn làm tín hiệu kết thúc.

Giao thức file này là **đề xuất tích hợp**, cần Quyền, Việt và Phong xác nhận.
Hiện repo chưa có runner/workload thực hiện giao thức; chỉ gọi bộ thu vào một
workload đã chạy sẽ không bảo đảm mốc đầu đầy đủ.

## Lệnh chạy

Tạo run spec JSON mô tả lệnh và tham số thực tế; đường dẫn và giá trị bên dưới
là ví dụ, cần thay theo workload đã triển khai:

```json
{
  "argv": ["python3", "workloads/cpu/cpu_work.py", "--work-size", "1000000"],
  "workload_parameters": {"work_size": 1000000},
  "systemd_properties": {"CPUQuota": "50%"}
}
```

Giả sử runner đã tạo unit `cgroups-cpu-r01.service` và đang giữ workload chờ:

```bash
python3 tools/collect_metrics.py \
  --unit cgroups-cpu-r01.service \
  --workload cpu --configuration quota50 --work-size 1000000 \
  --operator dai-vuong --repeat 1 \
  --run-spec /tmp/cpu-run-spec.json --timeout 60
```

RAM dùng `--workload memory --configuration mem200m-noswap`, bỏ `--work-size`,
đặt spec tương ứng và có thể chỉnh `--interval 0.1`. Spec chỉ ghi cấu hình yêu
cầu; bộ thu luôn lưu giới hạn thực đọc từ cgroup. CPU cũng polling identity
theo interval để phát hiện restart hoặc unit bị xóa sớm.

`--run-id` cho phép runner định trước mã theo schema, bao gồm operator, workload,
configuration và repeat khớp các đối số. Mặc định sinh thời điểm UTC có microsecond.
Output mặc định: `results/raw/<operator>/<run_id>/`. Có thể đổi gốc bằng
`--output-root /tmp/metrics-check`; công cụ từ chối thư mục run đã tồn tại.

## Dữ liệu và lỗi

- `cpu.csv` có một hàng delta; `memory.csv` có hàng đầu, hàng lấy mẫu và hàng cuối.
  CSV dùng ô rỗng cho dữ liệu thiếu. RAM delta OOM tính so với mẫu đầu.
- `snapshots/` giữ nội dung đọc gốc và trạng thái systemd trước/sau mỗi lần lấy
  mẫu; `collector.log` ghi thời điểm đọc. `mountinfo.txt`, `membership.txt` và
  snapshot giới hạn cgroup cha giúp kiểm tra phạm vi thu.
- `metadata.json`, `run-spec.json`, `git-status.txt`, `source.patch` lưu nguồn và
  môi trường. Mã nguồn chưa theo dõi trong `tools/`, `workloads/`, `scripts/` và
  `docs/data-format.md` được chép vào `source-untracked/`; symlink/tệp trên 2 MiB
  bị bỏ qua và đánh dấu thiếu bằng chứng. Không đặt bí mật trong nguồn/spec/log.
- `unit-status.txt` là trạng thái systemd **lúc unit đang được giữ**, có thể còn
  `active`. `workload_result` trong metadata là kết quả riêng do runner báo qua
  finish, không nhầm `ExecMainStatus` của wrapper với exit code của workload.
- Mã thoát `0`: giao thức hoàn thành và dữ liệu đủ; `2`: lỗi, dữ liệu thiếu/
  không hợp lệ, timeout hoặc bị ngắt. `0` không khẳng định workload thành công;
  lần RAM bị OOM vẫn có thể thu đủ bằng chứng.
- Unit khởi động lại, đổi cgroup, đổi giới hạn hoặc bộ đếm giảm: `invalid`.
  Tệp biến mất/không đọc được: `partial`, giữ bằng chứng đã có. Timeout không
  dùng mẫu gần nhất làm mốc cuối. Bộ thu không tự kết luận OOM.
- Nếu Ctrl+C/timeout xảy ra, runner chịu trách nhiệm dừng và cleanup đúng unit;
  bộ thu không gửi signal hoặc thay đổi cgroup. `cleanup_status=not_attempted`
  mô tả hành động của bộ thu.

## Kiểm tra không tạo tải

```bash
python3 tools/collect_metrics.py --help
python3 -m unittest discover -s tools/tests -v
```

Test dùng cgroup và systemd giả trong thư mục tạm, không tạo unit, tải CPU hoặc
OOM. Việc nghiệm thu trên systemd/cgroup thật cần thực hiện trong VM sau khi
runner và workload đã hỗ trợ giao thức trên.

## Lưu bằng chứng kiểm tra công cụ

```bash
python3 tools/verify_metrics.py
```

Chạy từ terminal VM có quyền truy vấn systemd. Công cụ chạy unittest, lưu
fixture trước khi xóa thư mục tạm, kiểm tra unit cố ý không tồn tại trên
systemd thật và ghi bảng tổng hợp. Không tạo/dừng unit, không chạy tải hoặc OOM.
Mỗi lần tạo một thư mục mới tại `results/raw/dai-vuong/<verification-run-id>/`
và CSV riêng trong `results/summary/`.

Phân loại bằng `evidence_kind`: `synthetic_fixture` là số liệu giả cho test;
`real_negative_probe` là kiểm tra lỗi trên systemd thật; `real_demo` là demo
CPU/RAM, ghi `BLOCKED` khi chưa chạy được. `performance_result=false` và
`record_kind=tool_verification` giúp phân biệt metadata kiểm tra với metadata
đo CPU/RAM. Không lấy các CSV trong `fixtures/` hay `negative-probe/` làm kết quả
hiệu năng. Mã thoát 0 của lệnh kiểm tra không có nghĩa demo thật đã nghiệm thu;
phải đọc trạng thái từng ca trong bảng tổng hợp.

`verify_metrics.py` chỉ báo điều kiện và kiểm tra công cụ; sau khi workload/
runner sẵn sàng, chạy demo bằng runner đã thống nhất và nghiệm thu theo
`tests/manual/README.md`. Nó không tự khởi chạy demo khi thấy các tệp xuất hiện.
