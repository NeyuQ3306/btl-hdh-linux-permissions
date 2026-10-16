# Giao diện tích hợp tuần 1

Chủ trì: Minh Quyền. Chốt cho triển khai theo ủy quyền trực tiếp của Quyền
ngày 16/10/2026. Quyết định này thay bản đề xuất tên file/tham số trước đây;
không ghi thay xác nhận review của Việt, Phong hoặc Vương. Review và nghiệm
thu trên Ubuntu VM vẫn là điều kiện trước khi merge theo CONTRIBUTING.md.

## 1. Phạm vi và nguồn

Dùng nguyên giao diện code hiện có, không yêu cầu các bạn đổi tên workload:

| Phần | Nguồn đã đối chiếu | Giao diện được chọn |
|---|---|---|
| CPU của Việt | PR #5, `97b051fe57df451d8be5ebd700250880c89d9afa` | `workloads/cpu/cpu_work.py --iterations N` |
| RAM của Phong | PR #6, `73b34f0707cd996bee24ab50a9659e221460f4a7` | `workloads/memory/memory_work.py --mib M --block-mib B --hold-seconds S` |
| Collector của Vương | PR #7, `f4ff8aba8beff952f3b3923ab1b45708e3e4dc9b` | `tools/collect_metrics.py`, CSV v1, ready/finish |

Bản tích hợp mang theo bản sao nguyên nội dung các dependency cần chạy và
tài liệu schema của Vương. Đây là tích hợp nguồn để thử trên nhánh Quyền,
không phải duyệt hoặc merge các PR của thành viên vào main.
`docs/data-format.md` và `tools/README.md` giữ nguyên lời bàn giao của Vương;
trạng thái chọn giao diện cho runner được ghi ở tài liệu này.

## 2. Lệnh chạy chung

Chạy từng thí nghiệm trong Ubuntu VM, bằng tài khoản thường có sudo:

```bash
bash scripts/run_demo.sh check
bash scripts/run_demo.sh cpu baseline --iterations 50000000
bash scripts/run_demo.sh cpu 50 --iterations 50000000
bash scripts/run_demo.sh memory baseline --mib 400 --block-mib 10 --hold-seconds 5
bash scripts/run_demo.sh memory 200 --mib 400 --block-mib 10 --hold-seconds 5
```

- CPU giữ cùng số vòng, thuật toán, code và cấu hình VM khi so sánh.
  `work_size` trong CSV được ánh xạ thành `iterations` của workload.
- CPU stdout gồm `iterations=`, `checksum=`, `elapsed_seconds=`. Thời gian
  được workload tự đo bằng monotonic; không dùng thời gian polling thay thế.
- RAM: `mib` 1..1024; `block-mib` 1..mib; `hold-seconds` 0..60.
  Workload cấp phát, chạm, giữ dữ liệu; nghỉ 0.1 giây mỗi khối theo code Phong.
- Các tùy chọn chung: `--operator minh-quyen`, `--repeat 1`, `--timeout 120`
  (tối đa 600 giây). `--plan` chỉ in cấu hình, không cần sudo, không chạy tải.
- Nhãn collector: `baseline`, `quota50`, `mem200m-noswap`.
  CPU 25% và đo lặp thống kê thuộc giai đoạn sau.

## 3. Quyền sở hữu vòng đời

Runner `scripts/common/run_experiment.py` do Quyền phụ trách:

1. Kiểm tra user thường, systemd PID 1, VM, cgroup v2, dependency và sudo.
   Khóa theo tài khoản để tránh hai runner chung chạy đồng thời.
2. Tạo transient service với tên UUID riêng, system manager, user hiện tại,
   `Type=exec`, `Restart=no`, `KillMode=control-group`, timeout dự phòng.
3. Wrapper `hold_workload.py` chạy trong service, chưa tạo workload.
   Runner lấy ControlGroup từ systemd và kiểm tra `memory.oom.group=0`.
4. Khởi chạy collector ngoài cgroup; chờ `ready.json` sau mẫu đầu hợp lệ.
5. Cho wrapper chạy workload và ghi đúng hai log theo ready. Sau khi workload
   kết thúc và log đã đóng, wrapper ghi `finish.json` bằng rename nguyên tử.
6. Giữ wrapper/cgroup sống đến khi collector thu mẫu cuối, đóng CSV/metadata
   và thoát. Runner kiểm tra bằng chứng, rồi dừng đúng unit của lần chạy.
7. Ghi kết quả kiểm tra và cleanup riêng trong `runner-result.json`.
   Không sửa metadata hay snapshot collector đã xuất.

Wrapper dùng `OOMScoreAdjust=-1000` do systemd thiết lập để tồn tại qua kernel
OOM. Tiến trình con tự đặt `/proc/self/oom_score_adj` về `0`, kiểm tra lại rồi
mới exec workload; workload vẫn chạy tài khoản thường. `OOMPolicy=continue`
cho phép unit tiếp tục khi con bị OOM kill. Runner kiểm tra giá trị cgroup thật,
không giả định unit active nghĩa là workload còn chạy.

RAM vẫn tính bộ nhớ của cả wrapper và workload; không đồng nhất 200 MiB cgroup
với đúng 200 MiB dữ liệu Python. Collector nằm ngoài nên không chịu giới hạn
thử nghiệm. Cần kiểm chứng cơ chế giữ wrapper trên VM của nhóm; nếu cgroup mất,
collector phải báo thiếu/không hợp lệ, không lấy mẫu gần nhất thay mẫu cuối.

Cấu hình giới hạn: CPU 50% đặt `CPUQuota=50%`; RAM 200 đặt `MemoryMax=200M`,
`MemorySwapMax=0`. Baseline không đặt quota/RAM max tại unit; giới hạn cgroup
cha vẫn được collector lưu. Không đổi giới hạn toàn máy hay dừng service khác.

## 4. Giao thức và dữ liệu

Giữ CSV v1 và run-id của Vương:
`<YYYYMMDDTHHMMSSffffffZ>-<operator>-<cpu|memory>-<configuration>-r<NN>`.
Output: `results/raw/<operator>/<run-id>/`; không ghi đè run trước.

- `ready.json`: run_id, stdout_path, stderr_path. Chỉ chạy tải sau ready.
- `finish.json`: run_id, đúng một trong exit_code 0..255 hoặc signal 1..64.
  CPU hoàn thành còn có elapsed_seconds lấy từ stdout của workload.
- Mã 2 của RAM có thể là tham số sai hoặc MemoryError; đọc stderr để phân biệt.
- SIGKILL không tự chứng minh OOM. Bản RAM giới hạn chỉ PASS khi collector đầy đủ,
  giới hạn thực đúng, signal=9 và mức tăng oom_kill lớn hơn 0.
- CPU 50% chỉ PASS khi workload hoàn thành, quota/period đúng 0.5 và có tăng
  nr_throttled/throttled_usec. Tải quá ngắn chưa throttling: tăng iterations.
- Hash nguồn trước chạy nằm trong run-spec; hash sau chạy ở runner-result.
  Nguồn đổi giữa lần chạy làm lần đo thất bại. Log CPU cũ lệch hash vẫn giữ nguyên;
  đo mới không tự hợp thức hóa bộ bằng chứng cũ.

## 5. Lỗi và cleanup

Mã runner: 0 khi bằng chứng và cleanup đạt; 2 khi không đạt/lỗi; 130 khi Ctrl+C;
143 khi SIGTERM. Nếu cleanup thất bại, trả 2 và ghi lỗi. Mã collector 0 chỉ nói
thu đầy đủ, không tự suy ra workload thành công.

Khi lỗi/ngắt, runner cho collector kết thúc trước rồi dừng unit; giữ mọi log
đã thu. Wrapper có thời hạn chờ; unit có RuntimeMaxSec làm dự phòng nếu runner
bị kill không xử lý được. SIGKILL hoặc mất điện không thể bảo đảm tạo báo cáo
cleanup; sau sự cố cần kiểm tra đúng unit từ log, không dừng hàng loạt.

`unit-status.txt` ghi lúc wrapper được giữ nên có thể vẫn active.
`runner-result.json` ghi before_cleanup, after_cleanup, cleanup_errors và mã
runner; không nhầm ExecMainStatus của wrapper với kết quả workload.

## 6. Trách nhiệm còn lại

- Quyền: code runner, tài liệu và lệnh chạy đã được triển khai trên PR #3;
  kiểm chứng trên VM với Vương, sửa lỗi thực tế nếu xuất hiện.
- Việt: xác minh nguồn CPU cũ hoặc dùng bộ đo mới; review tham số và số liệu CPU.
- Phong: review RAM, xác nhận bằng chứng memory.events/OOM của lần tích hợp mới.
- Vương: review runner và chạy thật; kiểm tra CSV, giữ cgroup, timeout/Ctrl+C.
- Khanh: câu hỏi và nhật ký tự chạy theo README sau khi demo đạt.

Chưa có xác nhận review thay cho thành viên; chưa tuyên bố tuần 1 hoàn thành.

## Căn cứ kỹ thuật

- [systemd 255 OOMPolicy](https://github.com/systemd/systemd/blob/v255/man/systemd.service.xml)
- [Linux oom_score_adj](https://www.man7.org/linux/man-pages/man5/proc_pid_oom_score_adj.5.html)
- [cgroups v2](https://docs.kernel.org/admin-guide/cgroup-v2.html)
