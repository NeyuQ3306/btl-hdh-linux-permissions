# Kiểm tra điều kiện chạy W1-W

Đây là bằng chứng thật của kiểm tra môi trường chỉ đọc trên VM Vương,
không phải lượt kiểm thử scenario P/G/D. Cả 11 ca giữ NOT_RUN.

VM: Ubuntu 24.04.4 LTS, VirtualBox (oracle), ext4. Kiểm tra được thực hiện
ngoài sandbox công cụ để phản ánh quyền user/group của VM thực tế.
Sudo không tương tác yêu cầu mật khẩu; chưa có 3 account, team và sandbox demo.
Không tạo user/group, đổi mode, chuẩn bị fixture hoặc chạy P/G/D.
Lỗi sudo/getent/stat giữ nguyên trong terminal.log, states.txt và commands/.

SHA trong metadata là HEAD nền; working tree có thay đổi chưa commit,
không được gọi là SHA code đã kiểm thử P/G/D. Hash các helper/tài liệu đã ghi.
github-handoffs.json ghi trạng thái PR/nhánh đã đọc; W1-Q có ở PR #9,
chưa thấy manual P/G/D được công bố. Người dùng chọn VM Vương và sẽ gửi bàn giao.
Không sao chép kết quả của Quyền/cgroups thành kết quả của Vương.
