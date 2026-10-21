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
- **Đặc tính `sticky bit` (`chmod +t`):** Khi áp dụng cho một thư mục dùng chung (dù có quyền write `777`), người dùng chỉ có quyền xóa hoặc đổi tên tệp do chính mình sở hữu.
- **Ngoại lệ:** Chỉ chủ sở hữu tệp, chủ sở hữu thư mục cha, hoặc tài khoản `root` mới có quyền xóa/đổi tên tệp của người khác.

---

## 3. Môi trường và thiết kế 3 tình huống
- **Cấu hình môi trường:**
  - Thao tác trong thư mục sandbox phân lập `/srv/hdh-permissions-demo` trên đĩa Linux native (ext4/xfs).
  - Khởi tạo 3 người dùng test: `alice`, `bob` (cùng thuộc nhóm `project_team`) và `charlie` (người dùng ngoài nhóm).
- **Thiết kế 3 tình huống demo:**
  1. *Tình huống 1 (Tệp riêng tư):* Alice tạo tệp riêng tư -> Bob cố đọc/sửa nhưng bị từ chối (`Permission denied`) -> Alice thay đổi quyền (`chmod 0640`) cho phép Bob chỉ đọc.
  2. *Tình huống 2 (Chia sẻ nhóm):* Cấu hình thư mục làm việc chung cho nhóm `project_team`. Thử nghiệm khi không có `setgid` vs khi bật `setgid` + điều chỉnh `umask`. Khống chế người ngoài (`charlie`) bị chặn hoàn toàn.
  3. *Tình huống 3 (Thư mục chung & Sticky bit):* Tạo thư mục giao lưu dùng chung. So sánh hành vi xóa/đổi tên tệp trước khi đặt sticky bit (Bob xóa được tệp của Alice) và sau khi đặt sticky bit (Bob bị chặn `Operation not permitted`).

---

## 4. Cách nhóm triển khai setup/reset, scenario và kiểm thử
- **Đóng gói Script tự động:**
  - `scripts/setup.sh`: Tạo môi trường sandbox, tạo user/group test, cấp cấu hình ban đầu.
  - `scripts/reset.sh`: Khôi phục trạng thái ban đầu, kiểm tra marker file an toàn, không làm ảnh hưởng dữ liệu cá nhân hay xóa log.
  - `run_demo.sh` & các script kịch bản (`demos/*/run.sh`): Tự động hóa từng tình huống demo.
- **Quy trình kiểm thử:**
  - Sử dụng ma trận kiểm thử (`tests/manual/acceptance.md` và `tests/automated/run_all.sh`).
  - Đảm bảo các ca kiểm thử kiểm tra cả mã thoát (exit code), thông báo lỗi kỳ vọng và thuộc tính tệp thực tế (`stat`, `ls -l`).

---

## 5. Kết quả thực nghiệm
- Bảng tổng hợp đối chiếu kết quả kỳ vọng (Expected) và kết quả thực tế (Actual) cho toàn bộ các ca kiểm thử (P01–P04, G01–G03, D01–D04).
- Trích dẫn log kiểm thử thực tế có gắn mã SHA commit và chi tiết tài khoản/quyền thực thi.
*(Lưu ý: Bảng số liệu và log chi tiết sẽ được hoàn thiện và bổ sung sau khi nghiệm thu Tuần 1–2).*

---

## 6. Hạn chế, bài học và kết luận
- **Bài học đạt được:** Hiểu rõ nguyên lý hoạt động của phân quyền POSIX chuẩn, vai trò của `setgid`, `umask` và `sticky bit` trong quản trị hệ thống Linux thực tế.
- **Hạn chế của mô hình:** Quyền chuẩn POSIX chỉ giới hạn ở 3 cấp (u/g/o). Trong môi trường doanh nghiệp phức tạp hơn, cần kết hợp thêm ACL (Access Control Lists) hoặc các hệ thống kiểm soát truy cập bắt buộc (SELinux/AppArmor).
- **Kết luận:** Mô hình xây dựng đáp ứng đầy đủ yêu cầu bài tập lớn, cho phép thao tác diễn ra nhất quán, an toàn và dễ dàng chạy lặp lại thông qua script tự động.
