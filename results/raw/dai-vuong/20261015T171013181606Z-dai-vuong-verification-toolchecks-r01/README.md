# Bằng chứng kiểm tra công cụ

Không phải kết quả đo hiệu năng CPU/RAM.

- `fixtures/`: số liệu giả để kiểm thử lỗi và tính delta; không dùng so sánh hiệu năng.
- `negative-probe/`: bộ thu thật truy vấn unit cố ý không tồn tại, không chạy workload.
- `preflight-*.json`: quan sát thật, không thay đổi cấu hình hệ thống.
- `source-snapshot/`: nguồn dùng trong lần kiểm tra; SHA256SUMS kiểm tra nội dung.
- `verification.json`: metadata kiểm tra, khác schema metadata đo CPU/RAM.
