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
- **Cơ chế mặt nạ `umask`:** Tước bỏ các bit quyền khi khởi tạo tệp/thư mục mới (umask chỉ loại bỏ quyền, không tự cấp thêm). Ví dụ: Nếu chương trình yêu cầu tạo tệp với mode `0666`, việc kết hợp `setgid` với `umask 0002` sẽ tạo ra tệp mode `0664` (đảm bảo group-write). Nếu chương trình chỉ yêu cầu `0600`, umask không thể tự thêm quyền cho nhóm.

### 2.3. Cơ chế bảo vệ thư mục dùng chung (`sticky bit`)
- **Đặc tính `sticky bit` (`chmod +t`):** Khi áp dụng cho một thư mục dùng chung, người dùng chỉ có quyền xóa hoặc đổi tên tệp do chính mình sở hữu.
- **Ngoại lệ & Hạn chế:** Chỉ chủ sở hữu tệp, chủ sở hữu thư mục cha, hoặc tài khoản `root` mới có quyền xóa/đổi tên tệp của người khác. Tuy nhiên, chủ sở hữu tệp (owner) vẫn phải đáp ứng quyền thư mục thông thường (cần `w+x` trên thư mục cha). Sticky bit không cấp thêm quyền `w+x` và hoàn toàn không bảo vệ nội dung tệp khi quyền của tệp cho phép ghi.
- **Ký hiệu mode & Ví dụ:**
  - `0777` là chưa sticky.
  - `1777` hiển thị là `drwxrwxrwt` (hoặc `rwxrwxrwt`).
  - Demo nhóm dùng `1770`, hiển thị là `drwxrwx--T`.

---

## 3. Môi trường và thiết kế 3 tình huống
- **Cấu hình môi trường:**
  - Thao tác trong thư mục sandbox phân lập tại `/srv/hdh-permissions-demo` trên đĩa Linux native (Ubuntu 24.04 LTS), không dùng thư mục chia sẻ Windows. Thư mục gốc này do `root` sở hữu với mode `0755` nhằm đảm bảo tính phân lập, mọi thư mục cha đều được cấu hình cho phép user thử nghiệm đi qua.
  - Khởi tạo 3 người dùng test: `hdperm_alice`, `hdperm_bob` (cùng thuộc nhóm `hdperm_team`) và `hdperm_outside` (người dùng ngoài nhóm).
  - **Đặc tả bảo mật:** Các user thí nghiệm bị khóa mật khẩu, sử dụng shell `/usr/sbin/nologin`, không được tạo thư mục `home` và không có quyền `sudo`. Mọi thao tác kiểm chứng được điều phối an toàn thông qua lệnh `sudo -u USER -- COMMAND`.
- **Thiết kế 3 tình huống demo:**
  1. *Tình huống 1 (Tệp riêng tư):* Tại thư mục `private/` (Alice chỉ có quyền traversal, không có `w`), `root` chuẩn bị sẵn tệp `secret.txt` (mode `0600`, thuộc về `hdperm_alice`). `hdperm_alice` kiểm chứng việc đọc/ghi thành công; `hdperm_bob` cố đọc/sửa nhưng bị từ chối -> Đổi mode thành `0640` và cấp group `hdperm_team` để `hdperm_bob` chỉ có thể đọc.
  2. *Tình huống 2 (Chia sẻ nhóm):* Cấu hình thư mục `project/` (`root:hdperm_team`, mode `2770`). Tệp `report.txt` (mode `0660`) cho phép Alice và Bob cùng đọc, sửa; người ngoài bị chặn. Bật `setgid` kết hợp `umask 0002` để tệp mới tự động có group-write (vì bản thân `setgid` không tự cấp quyền ghi).
  3. *Tình huống 3 (Thư mục chung, Traversal & Sticky bit):* Tại thư mục `shared/` (`root:hdperm_team`). Ban đầu cấp mode `0770`, `hdperm_bob` xóa thành công tệp `0644` của `hdperm_alice`. Sau đó đổi mode thư mục lên `1770` (bật sticky bit) để chặn `hdperm_bob` xóa/đổi tên tệp của người khác. Bổ sung thêm ca rút quyền thực thi (`x`) của thư mục để minh họa việc mất quyền traversal.

---

## 4. Triển khai Tự động hóa (Kết quả Tuần 2)
- Nhóm đang hoàn thiện chuyển đổi từ thao tác thủ công sang tự động hóa bằng bash script và runner:
  - `scripts/setup.sh --adopt-w1`: Khởi tạo môi trường sandbox trên nền đã có.
  - `scripts/reset.sh`: Xác minh inventory từ `specs()` trong `environment.py` và tệp `.hdperm-manifest` trước khi thực hiện `unlink` fixture.
  - `run_demo.sh` & các scenario tự động (`shared-dir`, ...).
- **Quy trình kiểm thử tự động (Dự kiến):** Kịch bản `run_all.sh` đang trong quá trình tích hợp (chờ bàn giao runner chính thức). Khi hoàn thiện, script sẽ bắt exit code, mã lỗi `errno` dạng JSON từ Python actor và trạng thái tệp (owner/group/mode/hash/inode) để đánh giá PASS/FAIL. Nhánh `main` mới hiện vẫn chờ nghiệm thu đủ 11 ca tích hợp, launcher all, reset lặp và VM thứ hai.

---

## 5. Kết quả thực nghiệm

- **Môi trường chạy thực tế:** Máy ảo Ubuntu 24.04.4 LTS (kernel 7.0.0-38-generic), chạy trên nền VirtualBox với hệ thống tệp ext4. Các thao tác đọc/ghi/tạo/xóa đều được thực thi dưới quyền người dùng demo thông qua lệnh `sudo -u` để đảm bảo tính phân lập.
- **Kết quả Tuần 1 (Kiểm thử thủ công ngày 21/10/2026):** Hoàn tất 11/11 ca kiểm thử, kết quả đạt **11 PASS, 0 FAIL, 0 NOT_RUN** (người chạy: Đại Vương; ghim bằng chứng tại commit `2eceba3` gồm `result.csv`, `terminal.log`, `metadata.txt`, `review.json`).
- **Tiến độ kiểm thử Tuần 2:**
  - Đã nghiệm thu kết quả W2-D (phần thư mục chung / sticky bit của Phong) chạy 3 lượt, được Vương approve tại PR #20 (commit `d938e82`).
  - Đã có kết quả W2-Q tại commit `05127aa`.
  - Kết quả tổng hợp `run_all.sh` 11 ca trên nhánh `main` mới sẽ được cập nhật sau khi tích hợp xong.

---

## 6. Hạn chế, bài học và kết luận
- **Bài học đạt được:** Hiểu rõ nguyên lý hoạt động của phân quyền POSIX chuẩn (sticky bit kiểm soát xóa/đổi tên, quyền tệp kiểm soát nội dung), vai trò của `setgid`, `umask` và kỹ năng xây dựng script kiểm thử tự động an toàn.
- **Hạn chế của mô hình:** Quyền chuẩn POSIX chỉ giới hạn ở 3 cấp (u/g/o). Trong môi trường doanh nghiệp phức tạp hơn, cần kết hợp thêm ACL (Access Control Lists) hoặc SELinux/AppArmor.
- **Kết luận:** Mô hình xây dựng đáp ứng đầy đủ yêu cầu Bài tập lớn. Nhóm đang tập trung đóng gói tự động hóa và tích hợp kiểm thử, hướng tới nghiệm thu chốt toàn bộ 11 ca trên nhánh `main` mới trước mốc 30/10.