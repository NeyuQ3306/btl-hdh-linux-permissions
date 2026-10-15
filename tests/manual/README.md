# Checklist nghiệm thu tuần 1 — CPU, RAM và dữ liệu

Người chuẩn bị: Đại Vương. Người review: Việt và Phong.
Trạng thái tài liệu: **checklist chưa thực thi**, chưa có kết quả đo thật.

Áp dụng theo [CSV v1](../../docs/data-format.md),
[hướng dẫn bộ thu](../../tools/README.md) và
[quy tắc làm việc nhóm](../../CONTRIBUTING.md).
Schema và giao thức runner còn chờ nhóm xác nhận; repo hiện chưa có workload/
runner thực hiện giao thức. Mục phụ thuộc phần chưa có phải ghi `BLOCKED`.

## 1. Cách ghi kết quả

- Mỗi ô chỉ đánh dấu sau khi đã chạy và lưu bằng chứng; ô chưa đánh dấu không
  được hiểu là đã đạt. Ghi `PASS`, `FAIL`, `BLOCKED` hoặc `NOT_RUN` trong biên bản.
- Mỗi lần đo dùng thư mục riêng `results/raw/dai-vuong/<run_id>/`. Điền
  [mẫu biên bản](RUN_REPORT.md) vào `manual-review.md` trong thư mục đó.
  Nếu chưa tạo được run, ghi biên bản trong `results/summary/` và nêu lý do.
- Mỗi tiêu chí có mã để dẫn bằng chứng bằng đường dẫn tệp, hàng CSV, khóa JSON
  hoặc thời điểm trong log. Ảnh hỗ trợ trình bày, không thay log và số liệu gốc.
- Chỉ nghiệm thu khi mọi mục bắt buộc của ca chạy đều `PASS`; `BLOCKED`,
  `NOT_RUN` hoặc thiếu bằng chứng chưa đủ điều kiện nghiệm thu.

## 2. Chuẩn bị trên VM

- [ ] **ENV-01:** Chạy tải và OOM trong VM Ubuntu của nhóm. Ghi thực tế phiên bản
  OS, kernel, systemd, Python, số vCPU, RAM và loại ảo hóa vào metadata.
- [ ] **ENV-02:** PID 1 là systemd; mount đang dùng có kiểu `cgroup2fs`; controller
  `cpu` và `memory` khả dụng. Ghi đúng system/user manager và tài khoản sử dụng.
- [ ] **ENV-03:** Ghi commit SHA đầy đủ trước khi tạo output. Nếu working tree có
  thay đổi, lưu diff và nguồn mới liên quan; kiểm tra `source.patch`,
  `source-untracked/` đủ tái lập phiên bản được đo.
- [ ] **ENV-04:** Runner/workload hỗ trợ chờ `ready.json`, báo `finish.json`, lưu
  stdout/stderr và giữ cgroup đến khi bộ thu thoát; có timeout và cleanup đúng
  unit của demo. Chưa hỗ trợ thì dừng ca đo với `BLOCKED`.
- [ ] **ENV-05:** Chốt tham số trước khi chạy: work size, quota/period, dung lượng
  cấp phát/chạm/giữ, giới hạn RAM/swap, timeout và chu kỳ lấy mẫu. Đóng các tải
  không liên quan và giữ môi trường so sánh ổn định.

Các lệnh quan sát có thể chạy trước khi đo:

```bash
ps -p 1 -o comm=
uname -r
systemctl --version
python3 --version
stat -fc %T /sys/fs/cgroup
cat /sys/fs/cgroup/cgroup.controllers
git rev-parse HEAD
git status --short
```

## 3. Đúng cgroup và mốc thu

- [ ] **CG-01:** `snapshots/initial.systemd.txt` có `ControlGroup` không rỗng,
  không phải `/`; khớp `metadata.cgroup_path`. Dùng mount thực tế trong
  `mountinfo.txt`, không đoán cgroup bằng tên unit.
- [ ] **CG-02:** `membership.txt` chứng minh PID wrapper/workload thuộc unit;
  bộ thu nằm ngoài cgroup đó và mọi cgroup con của nó. Đối chiếu PID workload
  thực tế do runner ghi, không chỉ dựa vào tên tiến trình.
- [ ] **CG-03:** Snapshot `start.*` được ghi trước `ready.json`; runner chỉ cho
  công việc bắt đầu sau ready. Snapshot `end.*` được ghi sau finish và trước
  cleanup. Lưu log runner có thời điểm các mốc để đối chiếu với `collector.log`.
- [ ] **CG-04:** Unit không restart, `InvocationID`, đường dẫn và danh tính cgroup
  không đổi trong lần đo; không có lỗi xác minh trong `collector.log`.
- [ ] **CG-05:** `ready.json`, `finish.json` và metadata có cùng `run_id`.
  Finish được ghi nguyên tử; stdout/stderr đã flush/đóng trước khi báo finish.

`unit-status.txt` của bộ thu được lấy khi unit còn được giữ, có thể vẫn `active`.
Trạng thái này không chứng minh workload đã kết thúc hoặc cleanup đã xong.

## 4. CPU: lượng công việc, quota và throttling

Ma trận dự kiến: `baseline`, `quota50`, `quota25`; ít nhất 3 lần mỗi cấu hình
theo README. Nghiệm thu demo tuần 1 tối thiểu cần một cặp baseline/quota50 đủ
bằng chứng; ghi rõ nếu ma trận còn thiếu, không báo đã hoàn thành toàn bộ.

- [ ] **CPU-01:** Các run so sánh có cùng thuật toán, `work_size`, số worker và
  tham số ảnh hưởng lượng việc. So sánh `run-spec.json`, nguồn theo commit/diff
  và log hoàn thành; đối chiếu kết quả/checksum nếu workload có cung cấp.
- [ ] **CPU-02:** Workload hoàn thành lượng việc cố định, không thay bằng chạy
  trong một khoảng giây cố định. `finish.exit_code=0`; `elapsed_seconds` lấy từ
  đồng hồ monotonic trong workload, không gồm thời gian chờ ready/cleanup.
- [ ] **CPU-03:** `start.cpu.max` và `end.cpu.max` giữ đúng quota/period đã chốt:
  `quota50` có tỷ lệ `0.5`, `quota25` có tỷ lệ `0.25` của một CPU theo đề xuất v1.
  Baseline có quota `max` tại unit. Kiểm tra thêm snapshot giới hạn cgroup cha
  để phát hiện giới hạn thừa kế; không suy luận chỉ từ nhãn cấu hình.
- [ ] **CPU-04:** Tự tính `end - start` cho `usage_usec`, `nr_throttled`,
  `throttled_usec`; khớp chính xác ba cột `_delta` trong `cpu.csv`, không âm.
  Mốc đầu có thể khác 0 và không được bỏ qua khi tính delta.
- [ ] **CPU-05:** Run có quota dùng làm bằng chứng throttling có
  `nr_throttled_delta > 0` và `throttled_usec_delta > 0`, kèm hai snapshot gốc.
  Nếu không thấy throttling, ghi `FAIL` cho mục này và điều tra workload/mốc đo;
  không sửa số hoặc mặc định có throttling chỉ vì đã đặt quota.
- [ ] **CPU-06:** CSV có đúng một hàng kết quả, `data_status=complete`; metadata
  có `run_status=completed`, `data_status=complete`, bộ thu thoát `0`.

Không lấy việc thời gian quota50 phải đúng gấp đôi baseline làm điều kiện cứng.
Ghi kết quả thực tế và điều tra sai lệch; bằng chứng quota và throttling phải
đến từ cgroup, không chỉ từ thời gian chạy hoặc ảnh htop.

## 5. RAM: giới hạn, OOM và cleanup

Ma trận tuần 1: baseline và `mem200m-noswap`, cùng workload cấp phát/chạm/giữ
khoảng 400 MiB theo thông số đã chốt với Phong.

- [ ] **RAM-01:** Cùng tham số cấp phát giữa các cấu hình. Log/nguồn chứng minh
  workload chạm dữ liệu và giữ tham chiếu; không chỉ dành vùng địa chỉ mà chưa
  sử dụng bộ nhớ. Ghi rõ byte/MiB và thời gian giữ.
- [ ] **RAM-02:** `start.memory.max`, `end.memory.max` đúng số byte sau chuẩn hóa
  cấu hình `MemoryMax=200M` đã chốt; `memory.swap.max=0` trong run giới hạn.
  Baseline ghi giới hạn thực tế và kiểm tra cgroup cha, không mặc định vô hạn.
- [ ] **RAM-03:** Có `start.memory.events`, `end.memory.events` cùng chuỗi mẫu
  `memory.current`. Mốc đầu trước khi cấp phát, mốc cuối trước khi mất cgroup;
  không thay mẫu cuối bằng mẫu gần nhất nếu đã mất cgroup.
- [ ] **RAM-04:** Run giới hạn có bằng chứng OOM tại cgroup: mức tăng `oom` và
  `oom_kill` dương trong `memory.events`; CSV khớp số cuối trừ số đầu. Đối chiếu
  thêm bộ đếm `max` trong snapshot, giới hạn thực tế, log và kết quả workload.
- [ ] **RAM-05:** Runner xác nhận đúng workload bị kill và ghi `signal` thực tế
  vào finish. `signal=9` riêng lẻ, exit code `137` riêng lẻ hoặc unit biến mất
  không đủ kết luận cgroup OOM. Không lấy trạng thái wrapper thay cho workload.
- [ ] **RAM-06:** Baseline hoàn thành thành công; run OOM được ghi là kết quả
  thử nghiệm mong đợi trong biên bản. Không ghi workload OOM là exit thành công.
  Bộ thu vẫn phải hoàn thành và lưu đủ bằng chứng cho cả hai run.
- [ ] **RAM-07:** Ghi chu kỳ lấy mẫu thực tế bằng timestamp/elapsed giữa các hàng.
  Không coi đỉnh từ lấy mẫu là đỉnh tuyệt đối; không yêu cầu mẫu cuối còn giữ
  lượng RAM trước khi kill hoặc `memory.current` bằng chính xác `memory.max`.
- [ ] **CLEAN-01:** Sau khi bộ thu thoát, runner thực hiện cleanup đúng unit/PID
  của run. Ghi lệnh đã chạy, mã thoát và thời điểm vào `cleanup.txt` hoặc log
  runner riêng; không kill hàng loạt theo tên tiến trình.
- [ ] **CLEAN-02:** Xác minh unit đã dừng/không còn tải, không còn tiến trình demo
  hoặc cgroup con còn sống, giới hạn/tài nguyên tạm do runner tạo đã được dọn.
  Đối chiếu PID kèm thời điểm khởi tạo nếu kiểm tra sau khi PID có thể tái sử dụng.
  Nếu unit/cgroup chưa bị xóa, ghi rõ lý do và chứng minh không còn tải.
- [ ] **CLEAN-03:** Xác minh cleanup cả khi timeout, workload lỗi hoặc bộ thu bị
  ngắt. Bảo toàn bằng chứng trước cleanup; không sửa log gốc để báo thành công.
  `metadata.outcome.cleanup_status=not_attempted` là trạng thái của bộ thu;
  kết quả cleanup của runner phải có bằng chứng riêng.

## 6. Dữ liệu và khả năng truy ngược

- [ ] **DATA-01:** Header CSV đúng tên/thứ tự trong CSV v1; UTF-8, LF, phân cách
  dấu phẩy. Số không kèm chữ đơn vị hoặc dấu phân cách hàng nghìn.
- [ ] **DATA-02:** Byte, microsecond và giây đúng theo cột; thời gian lịch là UTC.
  RAM `elapsed_seconds` tính từ mẫu đầu; CPU là thời gian công việc cố định.
- [ ] **DATA-03:** Ô thiếu để rỗng, JSON dùng `null` kèm lý do trong log;
  không thay bằng 0. Phân biệt số 0 đo được với `max` biểu thị không đặt giới hạn.
- [ ] **DATA-04:** `run_id`, cấu hình, repeat và commit SHA đầy đủ khớp giữa CSV,
  metadata, ready/finish và thư mục output. Mỗi run có thư mục riêng, không ghi đè.
- [ ] **DATA-05:** Metadata có môi trường thực tế, unit/manager, mount/cgroup,
  tham số yêu cầu và giới hạn quan sát được. Nguồn, stdout/stderr, trạng thái
  systemd và snapshot gốc đủ để người khác kiểm tra lại kết luận.
- [ ] **DATA-06:** RAM có `sample_index` tăng từ 0, thời gian monotonic không giảm;
  delta OOM mỗi hàng tính từ mẫu đầu, không phải từ hàng liền trước.
- [ ] **DATA-07:** Chỉ đưa run đủ bằng chứng vào bảng so sánh. Run `partial`/
  `invalid`, timeout hoặc workload CPU lỗi được giữ để điều tra, ghi rõ lý do
  loại; dữ liệu minh họa không trộn vào kết quả thật.
- [ ] **DATA-08:** Bảng dẫn xuất trong `results/summary/` giữ `run_id` và đường dẫn
  nguồn. Các bản ghi/log gốc không bị sửa sau bàn giao.

## 7. Kiểm tra tình huống lỗi của bộ thu

Chạy trước bộ kiểm tra không tạo tải:

```bash
python3 -m unittest discover -s tools/tests -v
```

Kết quả test giả không thay thế các ca tích hợp VM dưới đây. Chỉ thực hiện với
unit riêng của demo, ghi biên bản từng ca và cleanup sau đó.

- [ ] **ERR-01:** Unit không tồn tại/ControlGroup không hợp lệ: bộ thu thoát khác
  0, không phát ready, không đọc cgroup gốc thay thế; giữ metadata và log lỗi.
- [ ] **ERR-02:** Bộ thu ở trong cgroup thử nghiệm: bị từ chối trước ready.
- [ ] **ERR-03:** Unit mất trước mốc cuối: giữ mẫu đã thu, đánh dấu thiếu/không hợp
  lệ, không điền delta giả hoặc tự kết luận OOM.
- [ ] **ERR-04:** Unit restart/đổi cgroup trong khi thu: không ghép bộ đếm giữa
  hai vòng đời, run bị đánh dấu không hợp lệ.
- [ ] **ERR-05:** Timeout/Ctrl+C: lưu bằng chứng còn có, mã thoát khác 0; runner
  cleanup đúng unit. Timeout không biến mẫu polling thành mốc cuối công việc.
- [ ] **ERR-06:** Chạy lại với cùng `run_id`/thư mục đã có: bị từ chối, tệp cũ
  nguyên vẹn. Ghi lại danh sách/hash trước và sau nếu cần đối chứng.

## 8. Chốt nghiệm thu

- [ ] **REVIEW-01:** Biên bản có người chạy, người kiểm tra, run_id của cả các
  cấu hình so sánh, kết quả từng tiêu chí và đường dẫn bằng chứng.
- [ ] **REVIEW-02:** Việt xác nhận phần CPU; Phong xác nhận RAM/OOM; Quyền xác
  nhận vòng đời runner và cleanup khi tích hợp. Ghi xác nhận thực tế trên PR/
  Issue; không đánh dấu thay người chưa kiểm tra.
- [ ] **REVIEW-03:** Mọi điểm thiếu/lỗi còn lại có mô tả và việc xử lý; chỉ ghi
  “đạt demo tuần 1” khi các ca bắt buộc đã thực thi và đủ bằng chứng.
