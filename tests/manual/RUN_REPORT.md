# Mẫu biên bản kiểm tra thủ công

Đây là **mẫu chưa chạy**, không phải bằng chứng nghiệm thu.
Sao chép thành `manual-review.md` trong thư mục run và điền thông tin thật.
Tham chiếu mã tiêu chí trong [checklist](README.md).

## Thông tin lần kiểm tra

| Trường | Giá trị cần điền |
|---|---|
| Người chạy / người kiểm tra | Chưa điền |
| Bắt đầu / kết thúc (UTC) | Chưa điền |
| Run ID chính / cấu hình / repeat | Chưa điền |
| Các run so sánh / đường dẫn nguồn | Chưa điền |
| Commit SHA đầy đủ / git_dirty / snapshot nguồn | Chưa điền |
| VM, OS, kernel, systemd, Python, vCPU, RAM | Chưa điền |
| Unit / system hoặc user manager | Chưa điền |
| Cgroup mount / ControlGroup | Chưa điền |
| Lệnh runner/bộ thu, run spec và tham số thực tế | Chưa điền |
| Mã thoát bộ thu / kết quả workload | Chưa điền |
| Metadata run_status / data_status | Chưa điền |

## Kết quả từng tiêu chí

Thêm một hàng cho **từng mã** áp dụng; không dùng một hàng PASS cho cả nhóm.
Nếu không áp dụng (ví dụ CPU-01 cho run RAM), ghi rõ lý do ở ghi chú.

| Mã tiêu chí | PASS / FAIL / BLOCKED / NOT_RUN | Bằng chứng: tệp, hàng/khóa, thời điểm | Giá trị quan sát và ghi chú |
|---|---|---|---|
| Điền mã từ checklist | NOT_RUN | Chưa có | Chưa thực hiện |

## Đối chiếu số liệu

Chỉ điền bảng liên quan. Bộ đếm thiếu phải ghi rõ “thiếu”, không điền 0.

| Bộ đếm | Start | End | End − Start | Giá trị CSV | Khớp? |
|---|---|---|---|---|---|
| CPU usage_usec | Chưa đo | Chưa đo | Chưa tính | Chưa có | Chưa kiểm tra |
| CPU nr_throttled | Chưa đo | Chưa đo | Chưa tính | Chưa có | Chưa kiểm tra |
| CPU throttled_usec | Chưa đo | Chưa đo | Chưa tính | Chưa có | Chưa kiểm tra |
| RAM oom | Chưa đo | Chưa đo | Chưa tính | Chưa có | Chưa kiểm tra |
| RAM oom_kill | Chưa đo | Chưa đo | Chưa tính | Chưa có | Chưa kiểm tra |

Giới hạn thực tế và nguồn snapshot: **chưa điền**.
Giới hạn cgroup cha / yếu tố ảnh hưởng so sánh: **chưa điền**.

## Cleanup và kết luận

- Lệnh cleanup đúng unit/PID, thời điểm, mã thoát và đường dẫn log: **chưa điền**.
- Bằng chứng sau cleanup không còn tiến trình/tải của demo: **chưa có**.
- Lỗi, dữ liệu thiếu, tiêu chí bị chặn và hướng xử lý: **chưa điền**.
- Kết luận: **NOT_RUN — chưa kiểm tra**.
- Xác nhận của người review / liên kết Issue hoặc PR: **chưa có**.

Không sửa metadata/snapshot của bộ thu để phản ánh cleanup về sau; ghi kết quả
runner riêng tại đây và trong `cleanup.txt` hoặc log runner.
