# Đề cương Báo cáo Bài tập lớn Hệ điều hành

**Đề tài:** Quản lý quyền truy cập và chia sẻ dữ liệu trên Linux  

---

## 1. Vấn đề: Bảo vệ và chia sẻ tệp trong nhóm
- **Đặt vấn đề:** Trong môi trường hệ điều hành đa người dùng (multi-user), việc quản lý quyền truy cập tệp và thư mục là yêu cầu cốt lõi nhằm bảo đảm tính an toàn, bảo mật và toàn vẹn dữ liệu.
- **Thách thức thực tế:**
  - Làm thế nào để người dùng bảo vệ tệp cá nhân khỏi sự truy cập trái phép từ tài khoản khác?
  - Làm thế nào để các thành viên trong cùng dự án/nhóm có thể cộng tác, chỉnh sửa tài liệu chung mà người ngoài không thể truy cập?
  - Làm thế nào để ngăn chặn hành vi vô tình hoặc cố ý xóa/đổi tên tệp của người khác trong thư mục dùng chung?
- **Phạm vi nghiên cứu:** Tập trung vào cơ chế phân quyền POSIX chuẩn trên Linux (User/Group/Other, permission bits `rwx`, `setgid`, `umask`, `sticky bit`). Không mở rộng sang ACL, SELinux/AppArmor, setuid hoặc ứng dụng web.

---

## 2. Cơ chế tối thiểu
### 2.1. Phân quyền chuẩn (User / Group / Other & rwx)
- **3 đối tượng quản lý:** Chủ sở hữu (User/Owner - `u`), Nhóm sở hữu (Group - `g`), Người dùng khác (Others - `o`).
- **Ý nghĩa quyền `rwx`:**
  - *Trên tệp:* `r` (xem nội dung), `w` (sửa/ghi nội dung), `x` (chạy script/chương trình).
  - *Trên thư mục:* `r` (xem danh sách tên tệp con - `ls`), `w` (tạo, xóa, đổi tên tệp con - kết hợp với `x`), `x` (truy cập/băng qua thư mục - `cd`, đọc thông tin chi tiết tệp con).
- **Các lệnh thao tác:** `chmod`, `chown`, `chgrp`.

### 2.2. Cơ chế kế thừa nhóm và mặt nạ quyền (`setgid` & `umask`)
- **Cơ chế `setgid` trên thư mục (`chmod g+s`):** Ép mọi tệp/thư mục con mới tạo ra tự động nhận **Group sở hữu** của thư mục cha, thay vì lấy primary group của người tạo.
- **Cơ chế mặt nạ `umask`:** Tước bỏ các bit quyền mặc định khi khởi tạo tệp/thư mục mới. Kết hợp `setgid` với `umask` thích hợp (ví dụ: `0002`) đảm bảo các thành viên trong nhóm luôn có quyền đọc/ghi (`rw-`) trên tài liệu dùng chung.

### 2.3. Cơ chế bảo vệ thư mục dùng chung (`sticky bit`)
- **Đặc tính `sticky bit` (`chmod +t`):** Khi áp dụng cho một thư mục dùng chung, người dùng chỉ có quyền xóa hoặc đổi tên tệp do chính mình sở hữu.
- **Ngoại lệ:** Chỉ chủ sở hữu tệp, chủ sở hữu thư mục cha, hoặc tài khoản `root` mới có quyền xóa/đổi tên tệp của người khác.

---

## 3. Môi trường và thiết kế 3 tình huống
- **Cấu hình môi trường:**
  - Thao tác trong thư mục sandbox phân lập trên đĩa Linux native.
  - Khởi tạo 3 người dùng test: `hdperm_alice`, `hdperm_bob` (cùng thuộc nhóm `hdperm_team`) và `hdperm_outside` (người dùng ngoài nhóm).
- **Thiết kế 3 tình huống demo (Hiện đang chạy thủ công cho Tuần 1):**
  1. *Tình huống 1 (Tệp riêng tư):* `hdperm_alice` tạo tệp riêng tư -> `hdperm_bob` cố đọc/sửa nhưng bị từ chối (`Permission denied`) -> `hdperm_alice` thay đổi quyền (`chmod 0640`) cho phép `hdperm_bob` chỉ đọc.
  2. *Tình huống 2 (Chia sẻ nhóm):* Cấu hình thư mục làm việc chung cho nhóm `hdperm_team`. Thử nghiệm khi không có `setgid` vs khi bật `setgid` + điều chỉnh `umask`. Khống chế người ngoài (`hdperm_outside`) bị chặn hoàn toàn.
  3. *Tình huống 3 (Thư mục chung & Sticky bit):* Đặt mode thư mục chia sẻ ban đầu là `0770`. So sánh hành vi xóa/đổi tên tệp trước khi đặt sticky bit và sau khi nâng cấp lên mode `1770` (đã bật sticky bit) để chặn `hdperm_bob` xóa tệp của `hdperm_alice`.

---

## 4. Cách nhóm triển khai (Dự kiến tự động hóa vào Tuần 2)
- Mặc dù Tuần 1 nhóm đang xác minh tính đúng đắn bằng các lệnh thủ công, thiết kế hướng tới Tuần 2 sẽ tự động hóa hoàn toàn bằng script:
  - `scripts/setup.sh`: Tạo môi trường sandbox, tạo user/group test, cấp cấu hình ban đầu.
  - `scripts/reset.sh`: Khôi phục trạng thái ban đầu, kiểm tra marker file an toàn, không xóa log.
  - `run_demo.sh` & các script kịch bản (`demos/*/run.sh`): Tự động hóa từng tình huống demo.
- **Quy trình kiểm thử dự kiến:** Sử dụng ma trận kiểm thử (`tests/manual/acceptance.md` và `tests/automated/run_all.sh`) để kiểm tra mã thoát (exit code), thông báo lỗi và thuộc tính tệp.

---

## 5. Kết quả thực nghiệm (Đang cập nhật)
- *(Mục này sẽ được hoàn thiện sau khi Đại Vương hoàn tất kiểm thử chéo phần của Việt và Phong, và cung cấp log/số liệu xác nhận cuối cùng cho 11 ca P/G/D).*

---

## 6. Hạn chế, bài học và kết luận
- **Bài học đạt được:** Hiểu rõ nguyên lý hoạt động của phân quyền POSIX chuẩn, vai trò của `setgid`, `umask` và `sticky bit` trong quản trị hệ thống Linux.
- **Hạn chế của mô hình:** Quyền chuẩn POSIX chỉ giới hạn ở 3 cấp (u/g/o). Trong môi trường doanh nghiệp phức tạp hơn, cần kết hợp thêm ACL (Access Control Lists) hoặc SELinux/AppArmor.
- **Kết luận:** Mô hình xây dựng đáp ứng đầy đủ yêu cầu bài tập lớn, cho phép thao tác diễn ra nhất quán và dễ dàng chạy lặp lại thông qua script.
