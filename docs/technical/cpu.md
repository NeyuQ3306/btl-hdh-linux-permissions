# Thử nghiệm giới hạn CPU bằng cgroups v2

Người thực hiện: Văn Việt.
Người kiểm tra: Minh Quyền.
Trạng thái: đã chạy thử trên VM, chờ review.

## 1. Môi trường

- Ubuntu 24.04 LTS trong VirtualBox.
- VM cấu hình 2 vCPU, RAM 4 GB.
- cgroups v2: hệ thống tệp cgroup2fs, có controller cpu.
- PID 1 là systemd.
- Python 3.12.3.
- Môi trường chi tiết, commit SHA và trạng thái Git được ghi
  trong metadata.txt của mỗi lần chạy.

## 2. Workload

Tệp: workloads/cpu/cpu_work.py.

Chương trình Python dùng một tiến trình, một luồng, thực hiện
số vòng lặp cố định. Mỗi vòng tính số nguyên và giới hạn kết quả
trong 32 bit.

- Tham số: --iterations, mặc định 50000000.
- Hai cấu hình đều chạy 50000000 vòng.
- Đo thời gian bằng time.monotonic().
- Xuất iterations, checksum và elapsed_seconds.
- Số vòng phải là số nguyên dương.

Giữ nguyên số vòng để so sánh cùng khối lượng công việc.

## 3. Quota và period

cpu.max chứa hai giá trị: quota và period, đơn vị microsecond.

- Baseline: max 100000, không đặt quota riêng cho unit.
- CPU 50%: 50000 100000, tối đa 50 ms CPU trong mỗi chu kỳ 100 ms.
- 50% được tính theo một CPU, không phải 50% tổng 2 vCPU.
- CPUWeight=100 là trọng số mặc định, không phải giới hạn 100% CPU.

## 4. Cách chạy và thu bằng chứng

Chỉ chạy thử nghiệm trong Ubuntu VM.

Từ thư mục gốc repo:

bash -n scripts/cpu/run_cpu.sh
bash scripts/cpu/run_cpu.sh baseline
bash scripts/cpu/run_cpu.sh 50



Script tạo systemd service riêng cho mỗi lần chạy, lấy ControlGroup
bằng systemctl show và đọc đúng đường dẫn do systemd trả về.

Bộ thu chạy bên ngoài nhóm thử nghiệm. Worker chờ tín hiệu start,
chạy workload rồi tạm giữ cgroup để bộ thu đọc thống kê cuối.

Mỗi lần tạo thư mục mới trong results/raw/viet/<run-id>/ gồm:

- metadata.txt: môi trường, tham số, commit SHA, trạng thái Git,
  checksum SHA-256 của tệp workload, unit và ControlGroup.
- workload.log: đầu ra workload và lỗi nếu có.
- cpu.max: cấu hình quota và period.
- cpu.stat.before và cpu.stat.after: thống kê trước và sau.
- exit-code.txt: mã thoát của workload.
- worker.sh và start: tệp hỗ trợ chạy thử.

Script dừng đúng unit của lần chạy khi hoàn tất hoặc có lỗi.
Thời gian chờ workload tối đa 140 giây; service có giới hạn 180 giây.
Không ghi đè hoặc chỉnh sửa log gốc.

## 5. Kết quả ban đầu

Đây là một lần chạy thành công cho mỗi cấu hình, chưa phải trung bình
của nhiều lần đo.

| Cấu hình | Số vòng | cpu.max | Thời gian (giây) | Mã thoát |
|---|---:|---|---:|---:|
| Baseline | 50000000 | max 100000 | 11.138746 | 0 |
| CPU 50% | 50000000 | 50000 100000 | 22.528263 | 0 |

Thống kê cuối lần baseline:
- nr_throttled = 0.
- throttled_usec = 0.

Thống kê cuối lần CPU 50%:
- nr_periods = 228.
- nr_throttled = 217.
- throttled_usec = 11455051.

Khi phân tích, lấy chênh lệch cpu.stat.after và cpu.stat.before.
Các bộ đếm của service có tính cả worker hỗ trợ, không chỉ Python.

## 6. Nhận xét và giới hạn

Với cùng khối lượng công việc, lần CPU 50% mất khoảng 2.02 lần
thời gian baseline. Quota đã được xác nhận qua cpu.max và có
bằng chứng throttling trong cpu.stat.

Thời gian thực tế còn chịu ảnh hưởng của tải VM, lịch CPU của máy
chủ và các tiến trình khác. Không chỉnh số liệu để khớp lý thuyết.

Cần đo lặp để đánh giá độ ổn định. Cấu hình CPU 25% và thống kê
nhiều lần chạy sẽ bổ sung ở giai đoạn tiếp theo.

Đường dẫn workload, tham số, output và cleanup hiện là triển khai
của phần CPU; cần thống nhất với Minh Quyền trước khi tích hợp
vào scripts/run_demo.sh.