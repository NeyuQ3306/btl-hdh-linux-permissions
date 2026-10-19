# Tên repo và link nộp
Tên mục tiêu: btl-hdh-linux-permissions.
Mô tả: Bài tập lớn Hệ điều hành: demo quyền tệp, chia sẻ nhóm và sticky bit trên Linux; nhóm 5 thành viên, kế hoạch 3 tuần.

## Đổi tên và mô tả
Thực hiện một lần bằng tài khoản chủ repo đã đăng nhập GitHub CLI:
```bash
gh repo rename btl-hdh-linux-permissions --repo NeyuQ3306/btl-hdh-cgroups-v2 --yes
gh repo edit NeyuQ3306/btl-hdh-linux-permissions --description "Bài tập lớn Hệ điều hành: demo quyền tệp, chia sẻ nhóm và sticky bit trên Linux; nhóm 5 thành viên, kế hoạch 3 tuần."
```
Chỉ chạy lệnh thứ hai sau khi đổi tên thành công. Không đổi visibility trong hai lệnh này.
Nếu không đủ quyền quản trị, chủ repo vào Settings > General > Repository name để đổi tên,
và sửa Description trong mục About tại trang Code.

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
- Vương review PR #8 và #9 theo quy tắc; nội dung mới phải được tích hợp lên main.
- Kiểm tra trang Code mặc định hiển thị README đề tài phân quyền và tiến độ hiện tại.
- Link mục tiêu sau khi đổi tên: https://github.com/NeyuQ3306/btl-hdh-linux-permissions.
- Repo hiện private; xác nhận giảng viên có quyền truy cập theo yêu cầu môn.
  Chưa đổi repo sang public.
- Mới có môi trường W1-Q đạt; không mô tả dự án là demo hoàn chỉnh.
- Kiểm tra lại link sau khi đổi tên; tránh tạo một repo khác mang tên cũ.
