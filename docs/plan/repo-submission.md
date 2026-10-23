# Tên repo và link nộp
Tên hiện tại: btl-hdh-linux-permissions.
Mô tả: Bài tập lớn Hệ điều hành: demo quyền tệp, chia sẻ nhóm và sticky bit trên Linux; nhóm 5 thành viên, kế hoạch 3 tuần.

## Đổi tên và mô tả
Đã đổi tên repo ngày 19/10/2026 và cập nhật mô tả đúng đề tài phân quyền Linux.
Không cần chạy lại lệnh rename. Repo vẫn private.

## Cập nhật từng máy đã clone
Trong thư mục repo, sau khi đổi tên thành công:
```bash
git remote set-url origin https://github.com/NeyuQ3306/btl-hdh-linux-permissions.git
git remote -v
git fetch origin
```
Thư mục local btl-hdh-cgroups-v2 vẫn dùng được; không bắt buộc đổi tên thư mục.
Gửi tên/remote mới cho các thành viên qua kênh nhóm.

## Trước khi nộp
- #8/#9 đã được Vương review và merge; #12/#11 đã tích hợp ngày 22/10.
- PR #13 đã merge 1893f8a; hoàn tất review/tích hợp #10/#14 và biên bản chốt tuần 1 trước khi mô tả là tuần 1 đã hoàn thành.
- Kiểm tra trang Code mặc định hiển thị README đề tài phân quyền và tiến độ hiện tại.
- Link repo hiện tại: https://github.com/NeyuQ3306/btl-hdh-linux-permissions.
- Repo hiện private; xác nhận giảng viên có quyền truy cập theo yêu cầu môn.
  Chưa đổi repo sang public.
- Có môi trường và ba manual trên main; bộ 11 PASS độc lập đã tích hợp qua #13, giữ đúng nguồn ghim.
  Chưa có xác nhận chạy lại đủ 11 ca trên main tích hợp và chưa hoàn thiện tự động hóa tuần 2.
- Kiểm tra lại link sau khi đổi tên; tránh tạo một repo khác mang tên cũ.
