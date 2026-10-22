# Ghi chú lượt chạy D01–D04

Bảng result.csv tổng hợp các lần chạy hoàn chỉnh sau khi sửa lỗi thao tác.
Giữ nguyên terminal.log, gồm cả các lần thử ban đầu.

- D01 lần đầu: bỏ sót bước tạo readme.txt. Kết quả Permission denied
  khi đó không đủ để kết luận PASS. Đã cấp lại quyền thư mục,
  tạo fixture rồi chạy lại: thiếu x bị chặn; có x đọc được.
- D02 lần đầu: rm hỏi xác nhận với tệp chống ghi. Dòng lệnh dán tiếp
  bị nhận thành câu trả lời; tệp không bị xóa dù rm trả 0.
  Đã chạy lại bằng rm -f và xác nhận tệp không còn.
- D03: xóa và đổi tên tệp Alice đều bị chặn; tệp gốc còn tồn tại,
  tên mới không tồn tại, SHA-256 không đổi.
- D04: Bob tạo, đổi tên và xóa tệp của mình thành công;
  tệp Alice giữ nguyên nội dung.
- states.txt ghi trạng thái cuối. Trạng thái trong quá trình thử
  được ghi trong terminal.log.
- Môi trường được bổ sung thủ công từ các tài khoản vừa tạo trên VM:
  đổi shell sang nologin, bổ sung private/project và manifest
  theo UID/GID thực tế; verifier sau đó trả 0.
- Đây là kết quả tự kiểm tra trên VM của Phong, chưa có xác nhận
  chạy lại từ reviewer Vương.
