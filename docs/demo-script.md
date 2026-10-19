# Kịch bản Demo (Tổng thời lượng: 10 phút)

**00:00 - 02:00 | Mở đầu & Giới thiệu (Thế Khanh & Minh Quyền)**
- **Khanh:** Chào thầy và các bạn, nhóm 5 xin trình bày chức năng: Phân quyền truy cập và chia sẻ dữ liệu trên Linux. Nhóm sẽ tập trung biểu diễn thực tế cơ chế setgid, umask và sticky bit.
- **Quyền:** Giải thích nhanh môi trường VM. Ta có 3 user test: Alice, Bob (cùng nhóm) và Charlie (ngoài nhóm). Các thao tác diễn ra trong sandbox phân lập.

**02:00 - 05:30 | Tình huống 1 & 2: Tệp cá nhân & Quyền Nhóm (Văn Việt)**
- *Thao tác 1 (Tệp cá nhân):* Đăng nhập Alice tạo tệp. Đăng nhập Bob cố gắng ghi đè nội dung -> Màn hình báo `Permission denied`. Đổi lại mode 0640 để Bob chỉ có thể `cat` (đọc).
- *Thao tác 2 (Chia sẻ nhóm):* Chuyển sang thư mục làm việc chung. Chứng minh việc tạo tệp mà không có `setgid` khiến thành viên khác không sửa được. Sau đó, bật `setgid` và thiết lập lại `umask` để mọi tệp sinh ra đều trơn tru cho nhóm.

**05:30 - 07:30 | Tình huống 3: Bảo vệ thư mục chung (Thế Phong)**
- *Thao tác 1:* Demo trên thư mục cấp quyền `777` thông thường. Bob `rm` (xóa) thành công tệp của Alice -> Dữ liệu không an toàn.
- *Thao tác 2:* Set sticky bit cho thư mục (`chmod +t`).
- *Thao tác 3:* Bob lặp lại lệnh xóa tệp của Alice -> Bị chặn (`Operation not permitted`). Bob thử đổi tên tệp của Alice -> Tiếp tục bị chặn.

**07:30 - 08:30 | Đối chiếu kiểm thử (Đại Vương)**
- **Vương:** Xác nhận các ca test chạy thủ công đúng với script tự động. Lỗi trả về đúng mã exit code dự kiến, không có sự cố tràn quyền ra ngoài phạm vi thư mục bài tập lớn.

**08:30 - 09:00 | Kết luận (Thế Khanh)**
- **Khanh:** Tóm lược lại tính ứng dụng của 3 tính năng. Kết thúc bài trình bày và chuyển sang Q&A.

**09:00 - 10:00 | Thời gian dự phòng**
