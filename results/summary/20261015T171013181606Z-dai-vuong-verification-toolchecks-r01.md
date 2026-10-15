# Kết quả kiểm tra công cụ — 16/10/2026 (UTC+7)

Run ID: `20261015T171013181606Z-dai-vuong-verification-toolchecks-r01`.
Thời gian thực thi: `2026-10-15T17:10:13Z` đến `17:10:14Z` (UTC), tương ứng
khoảng 00:10 ngày 16/10/2026 tại UTC+7.

**Đã kiểm tra công cụ; chưa có kết quả demo hiệu năng CPU/RAM hoặc OOM thật.**

| Nhóm ca kiểm tra | Kết quả | Loại bằng chứng |
|---|---|---|
| 22 unittest, gồm dữ liệu thiếu, lỗi quyền đọc, dữ liệu sai định dạng, lỗi bus, restart, timeout và giao thức file | 22 PASS, 0 lỗi | `synthetic_fixture`: systemd/cgroup và bộ đếm giả |
| Unit cố ý không tồn tại trên systemd thật | PASS: exit 2, metadata invalid, không có ready, delta CPU rỗng | `real_negative_probe`: truy vấn thật, không chạy workload |
| CPU baseline/quota50 | BLOCKED | Chưa có workload CPU và runner tích hợp |
| RAM baseline/giới hạn/OOM/cleanup | BLOCKED | Chưa có workload RAM và runner tích hợp |

## Môi trường và phiên bản nguồn

- Ngoài sandbox: PID 1 là systemd, trạng thái `running`; phát hiện ảo hóa `oracle`
  (VirtualBox), có mount cgroup2 `/sys/fs/cgroup` với gốc `/`.
- Kernel: `7.0.0-38-generic`; Python: `3.12.3`.
- Commit HEAD: `f3c8b012e5063de3f915ef3bdc1d0d266705883b`; working tree có thay đổi.
  Nguồn dùng trong lần kiểm tra được lưu ở `source-snapshot/` cùng `source.patch`.
- Kết nối systemd trong sandbox bị từ chối; preflight và ca unit không tồn tại
  đã được chạy ngoài sandbox. Không kết luận VM thiếu systemd từ lỗi sandbox.

## Lỗi đã phát hiện và sửa trước lần kiểm tra này

Bộ thu từng phân loại việc không đọc được `memory.max` ở mẫu cuối thành
`invalid` do so sánh ô thiếu với giới hạn ban đầu. Đã sửa: chỉ kết luận giới hạn
thay đổi khi đọc được cả hai giá trị và chúng khác nhau. Nếu mất tệp/lỗi đọc,
giữ bằng chứng cũ, để ô rỗng và ghi `partial`. Ca hồi quy
`test_missing_ram_limit_is_partial_not_a_limit_change` đã PASS.

## Nguồn bằng chứng

- [Bảng tổng hợp từng ca](20261015T171013181606Z-dai-vuong-verification-toolchecks-r01.csv).
- [Phân loại và bố trí bằng chứng](../raw/dai-vuong/20261015T171013181606Z-dai-vuong-verification-toolchecks-r01/README.md).
- [Metadata kiểm tra và preflight](../raw/dai-vuong/20261015T171013181606Z-dai-vuong-verification-toolchecks-r01/verification.json).
- [Log 22 unittest](../raw/dai-vuong/20261015T171013181606Z-dai-vuong-verification-toolchecks-r01/unittest.log).
- [Lệnh và kết quả truy vấn bộ thu thật](../raw/dai-vuong/20261015T171013181606Z-dai-vuong-verification-toolchecks-r01/negative-probe-command.json).
- [SHA256 của các tệp bằng chứng](../raw/dai-vuong/20261015T171013181606Z-dai-vuong-verification-toolchecks-r01/SHA256SUMS).

CSV trong `fixtures/` có số liệu giả, kể cả SHA giả phục vụ assertion; nhãn
`synthetic_fixture` áp dụng cho toàn bộ thư mục. Ca `negative-probe/` không tạo
workload, nên hàng CPU của nó chỉ ghi lỗi, không phải phép đo. Không gộp hai
nhóm này vào thống kê hiệu năng hoặc dùng làm bằng chứng throttling/OOM thật.

## Điều kiện để chạy demo tiếp

Các đầu vào còn thiếu lúc kiểm tra: `workloads/cpu/cpu_work.py`, workload Python
trong `workloads/memory/` và `scripts/run_demo.sh`.
Khi nhóm bổ sung, xác nhận giao thức ready/finish và giữ cgroup, chạy CPU/RAM
trong VM, thu bằng chứng cleanup của runner rồi điền checklist thủ công. Phần
nghiệm thu thật vẫn chưa hoàn thành; chưa có xác nhận review của Việt/Phong.
