# Giao diện tích hợp

Chủ trì: Minh Quyền.
Trạng thái: dự thảo, chờ Văn Việt, Thế Phong và Đại Vương xác nhận.
Các tên file và tham số dưới đây là đề xuất, chưa phải chức năng đã triển khai.

## 1. Quy ước chung

- Chạy lệnh từ thư mục gốc repository.
- Workload viết bằng Python 3, có tùy chọn --help.
- Workload chỉ tạo tải; script điều phối chịu trách nhiệm đặt giới hạn,
  đo số liệu, timeout và cleanup.
- Chạy từng thí nghiệm riêng, không chạy CPU và RAM đồng thời.

## 2. Workload đề xuất

### CPU — Văn Việt

- File: workloads/cpu/cpu_workload.py.
- Tham số: --work-size N, với N là số nguyên dương.
- Một tiến trình, một luồng tính toán.
- Kết thúc sau khi hoàn thành lượng công việc N.
- Giữ nguyên N khi so sánh các mức giới hạn CPU.
- Chốt giá trị N sau khi chạy thử trên VM của nhóm.

### RAM — Thế Phong

- File: workloads/memory/memory_workload.py.
- Tham số:
  - --target-mib: tổng lượng bộ nhớ muốn cấp phát.
  - --step-mib: lượng cấp phát mỗi bước.
  - --interval-ms: khoảng nghỉ giữa hai bước.
  - --hold-seconds: thời gian giữ bộ nhớ sau khi đạt mục tiêu.
- Các giá trị phải dương; step-mib không lớn hơn target-mib.
- Ghi dữ liệu vào vùng nhớ đã cấp phát và giữ tham chiếu đến khi kết thúc.
- Chốt mức cấp phát và giới hạn sau khi chạy thử.

## 3. Điều phối — Minh Quyền

- Dùng systemd transient service để quản lý từng lần chạy.
- Tên unit: cg-demo-<cpu|ram>-<run-id>.service.
- run-id duy nhất cho mỗi lần chạy, chỉ gồm chữ thường, số và dấu gạch ngang.
- Ghi lại tên unit và đường dẫn cgroup thực tế.
- Timeout dự kiến: 120 giây mỗi lần chạy.
- Workload không tự yêu cầu quyền root.

## 4. Kết quả — phối hợp Đại Vương

- Mỗi lần chạy lưu riêng tại results/raw/<ten-khong-dau>/<run-id>/.
- Lưu stdout.log, stderr.log và metadata.json.
- Metadata gồm: người đo, thời điểm, môi trường, commit SHA,
  lệnh chạy, tham số, giới hạn, unit, cgroup path và trạng thái kết thúc.
- Dữ liệu CPU/RAM theo docs/data-format.md.
- Bộ đếm tích lũy phải có giá trị đầu, cuối và mức tăng;
  ghi rõ giá trị nào được đưa vào bảng kết quả.
- Thu thập số liệu cuối và trạng thái unit trước khi cleanup.
- Không dùng dữ liệu mẫu làm kết quả thực nghiệm.

## 5. Kết thúc và cleanup

- Workload trả mã 0 khi hoàn thành; mã 2 nếu tham số không hợp lệ;
  mã 1 nếu có lỗi nội bộ được xử lý.
- Ghi riêng các trường hợp: thành công, lỗi, timeout, bị signal,
  hoặc có bằng chứng OOM.
- Không kết luận OOM chỉ từ mã thoát 137.
- Khi kết thúc hoặc nhấn Ctrl+C, dừng toàn bộ tiến trình của unit
  thuộc lần chạy đó.
- Chỉ cleanup tài nguyên do lần chạy hiện tại tạo ra.
- Giữ lại log và kết quả sau cleanup.

## 6. Xác nhận trước triển khai

- [ ] Việt xác nhận giao diện workload CPU.
- [ ] Phong xác nhận giao diện workload RAM.
- [ ] Vương xác nhận dữ liệu và cách đo.
- [ ] Quyền kiểm tra khả năng tích hợp trên VM.