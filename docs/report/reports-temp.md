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
- **Thiết kế 3 tình huống demo (Hiện đang chạy thủ công cho Tuần 1):**
  1. *Tình huống 1 (Tệp riêng tư):* Tại thư mục `private/` (Alice chỉ có quyền traversal, không có `w`), `root` chuẩn bị sẵn tệp `secret.txt` (mode `0600`, thuộc về `hdperm_alice`). `hdperm_alice` kiểm chứng việc đọc/ghi thành công; `hdperm_bob` cố đọc/sửa nhưng bị từ chối -> Đổi mode thành `0640` và cấp group `hdperm_team` để `hdperm_bob` chỉ có thể đọc.
  2. *Tình huống 2 (Chia sẻ nhóm):* Cấu hình thư mục `project/` (`root:hdperm_team`, mode `2770`). Tệp `report.txt` (mode `0660`) cho phép Alice và Bob cùng đọc, sửa; người ngoài bị chặn. Bật `setgid` kết hợp `umask 0002` để tệp mới tự động có group-write (vì bản thân `setgid` không tự cấp quyền ghi).
  3. *Tình huống 3 (Thư mục chung, Traversal & Sticky bit):* Tại thư mục `shared/` (`root:hdperm_team`). Ban đầu cấp mode `0770`, `hdperm_bob` xóa thành công tệp `0644` của `hdperm_alice`. Sau đó đổi mode thư mục lên `1770` (bật sticky bit) để chặn `hdperm_bob` xóa/đổi tên tệp của người khác. Bổ sung thêm ca rút quyền thực thi (`x`) của thư mục để minh họa việc mất quyền traversal.

---

## 4. Triển khai Tự động hóa (Kết quả Tuần 2)
- Nhóm đã chuyển đổi thành công từ thao tác thủ công (Tuần 1) sang tự động hóa hoàn toàn bằng bash script:
  - `scripts/setup.sh`: Tự động tạo không gian sandbox, khởi tạo user/group test, và phân quyền cấu hình ban đầu an toàn.
  - `scripts/reset.sh`: Khôi phục môi trường về trạng thái sạch. Script tích hợp cơ chế kiểm tra `marker file` nghiêm ngặt để tuyệt đối không xóa nhầm dữ liệu hệ thống thật, đồng thời giữ nguyên các thư mục chứa log kiểm thử.
  - `run_demo.sh` & `tests/automated/run_all.sh`: Tự động hóa luồng chạy 3 tình huống demo cốt lõi.
- **Quy trình kiểm thử tự động:** Kịch bản `run_all.sh` hiện đã thay thế con người trong việc đánh giá. Script tự động thực thi 11 ca kiểm thử, bắt mã thoát (exit code), luồng lỗi (stderr) và thuộc tính tệp (stat) để trả về kết quả PASS/FAIL chính xác.

---

## 5. Kết quả thực nghiệm

- **Môi trường chạy thực tế:** Máy ảo Ubuntu 24.04.4 LTS (kernel 7.0.0-38-generic), chạy trên nền VirtualBox với hệ thống tệp ext4. Các thao tác đọc/ghi/tạo/xóa đều được thực thi dưới quyền người dùng demo thông qua lệnh `sudo -u` để đảm bảo tính phân lập.
- **Nguồn phiên bản:** Kết quả được thực hiện dựa trên các nguồn: main [`2d91c39`](https://github.com/NeyuQ3306/btl-hdh-linux-permissions/commit/2d91c396c0ab66223d7beb37845cacc458e89130), nhánh Phong [`79c3309`](https://github.com/NeyuQ3306/btl-hdh-linux-permissions/commit/79c33095b4e608f51cbd40ff6cab3d97b1606d2d), nhánh Việt [`4a56506`](https://github.com/NeyuQ3306/btl-hdh-linux-permissions/commit/4a56506272227d3475416d0d8248981f411f9657) và HEAD local [`4d91643`](https://github.com/NeyuQ3306/btl-hdh-linux-permissions/commit/4d916432bc58f948e1053be40fbcf0246cee3ebd) với working tree dirty. Đây là kết quả lượt VM do Vương thực hiện theo các manual ghim nguồn, chưa phải bằng chứng chạy lại trên main sau tích hợp.
- **Tổng quan kiểm thử:** Đã hoàn tất chạy thử nghiệm độc lập 11/11 ca kiểm thử, kết quả đạt **11 PASS, 0 FAIL, 0 NOT_RUN** (người chạy: Đại Vương; thư mục lưu vết: [`results/raw/dai-vuong/20261021-231610-manual-r01/`](https://github.com/NeyuQ3306/btl-hdh-linux-permissions/tree/2eceba337e647582fbccd973890711f36cd43978/results/raw/dai-vuong/20261021-231610-manual-r01); bằng chứng tại commit [`2eceba3`](https://github.com/NeyuQ3306/btl-hdh-linux-permissions/commit/2eceba337e647582fbccd973890711f36cd43978) gồm các tệp: [`result.csv`](https://github.com/NeyuQ3306/btl-hdh-linux-permissions/blob/2eceba337e647582fbccd973890711f36cd43978/results/raw/dai-vuong/20261021-231610-manual-r01/result.csv), [`terminal.log`](https://github.com/NeyuQ3306/btl-hdh-linux-permissions/blob/2eceba337e647582fbccd973890711f36cd43978/results/raw/dai-vuong/20261021-231610-manual-r01/terminal.log), [`metadata.txt`](https://github.com/NeyuQ3306/btl-hdh-linux-permissions/blob/2eceba337e647582fbccd973890711f36cd43978/results/raw/dai-vuong/20261021-231610-manual-r01/metadata.txt) và [`review.json`](https://github.com/NeyuQ3306/btl-hdh-linux-permissions/blob/2eceba337e647582fbccd973890711f36cd43978/results/raw/dai-vuong/20261021-231610-manual-r01/review.json)).
- **Bảng đối chiếu Kỳ vọng và Thực tế (Expected/Actual):**

| Mã ca | Tình huống kiểm thử (Action) | Kỳ vọng (Expected) | Kết quả thực tế (Actual) | Đánh giá |
|---|---|---|---|---|
| **P01** | Alice đọc và ghi tệp `secret.txt` (0600). | Cho phép | Alice đọc/ghi thành công; 0600 giữ nguyên; nội dung secret được ghi đúng. | **PASS** |
| **P02** | Bob đọc và ghi tệp `secret.txt` (0600) của Alice. | Bị từ chối, nội dung không đổi | Bob đi qua private được nhưng đọc/ghi 0600 bị từ chối; hash/nội dung/owner/mode không đổi. | **PASS** |
| **P03** | Bob đọc tệp `secret.txt` (0640, group `hdperm_team`). | Cho phép | Bob đọc đúng nội dung secret 0640 Alice:hdperm_team; nhóm tiến trình đúng. | **PASS** |
| **P04** | Bob ghi tệp `secret.txt` (0640) của Alice. | Bị từ chối | Bob ghi 0640 bị từ chối; hash/nội dung/owner/mode không đổi. | **PASS** |
| **G01** | Bob đọc và sửa `report.txt` (0660) trong thư mục nhóm (2770). | Cho phép | Bob đọc và thêm dòng báo cáo thành công; report 0660 Alice:team, project 2770. | **PASS** |
| **G02** | Người ngoài (`hdperm_outside`) truy cập thư mục nhóm. | Bị từ chối | Outside ngoài team bị từ chối cd/đọc project; report và quyền không đổi. | **PASS** |
| **G03** | Bob tạo tệp mới trong thư mục có umask 0002. | Tệp thuộc group `hdperm_team`, mode 0664 | Tệp mới của Bob: group team, mode 0664 với umask 0002; đối chiếu 0022 tạo 0644 cùng group. | **PASS** |
| **D01** | Bob đọc tệp khi thư mục mất quyền `x`, sau đó khôi phục `x`. | Bị từ chối, sau đó cho phép | Cùng Bob/tệp 0644/nội dung: traversal 0760 bị chặn, 0770 đọc được; hash tệp giữ nguyên. | **PASS** |
| **D02** | Bob xóa tệp của Alice (0644) trong thư mục `shared/` (0770). | Cho phép, tệp bị xóa | Shared 0770: Bob xóa tệp Alice 0644 có tồn tại trước; snapshot sau xác nhận absent. | **PASS** |
| **D03** | Bob xóa và đổi tên tệp Alice trong `shared/` (1770 - Sticky bit). | Bị từ chối, tên cũ giữ nguyên | Fixture Alice được tạo lại cùng nội dung; shared 1770 chặn Bob xóa/đổi tên; tên cũ/hash giữ nguyên. | **PASS** |
| **D04** | Bob tạo rồi xóa tệp của chính mình trong `shared/` (1770). | Cho phép | Bob tạo/đổi tên/xóa tệp của mình trong shared 1770; stat xác nhận Bob sở hữu; Alice không đổi. | **PASS** |

- **Xác nhận tính toàn vẹn:** Log kiểm thử (`terminal.log`) và các trạng thái tệp (`states.txt`) được lưu trữ độc lập. Mã băm `3893958f9a9bb7d7b6703f5479afb4b0f393d8e398258cd23019ecd79265116b` là SHA-256 của `replay.sh` theo metadata. SHA-256 dùng đối chiếu byte của [`replay.sh`](https://github.com/NeyuQ3306/btl-hdh-linux-permissions/blob/2eceba337e647582fbccd973890711f36cd43978/results/raw/dai-vuong/20261021-231610-manual-r01/replay.sh) với giá trị đã ghi trong [`metadata.txt`](https://github.com/NeyuQ3306/btl-hdh-linux-permissions/blob/2eceba337e647582fbccd973890711f36cd43978/results/raw/dai-vuong/20261021-231610-manual-r01/metadata.txt); không tự chứng minh nguồn đáng tin hoặc loại trừ mọi sự can thiệp vào bằng chứng.

---

## 6. Hạn chế, bài học và kết luận
- **Bài học đạt được:** Hiểu rõ nguyên lý hoạt động của phân quyền POSIX chuẩn, tác động thực tế của `setgid`, `umask` và `sticky bit` trong hệ thống Linux; làm quen với kỹ năng viết shell script an toàn (setup/reset).
- **Hạn chế của mô hình:** Phân quyền chuẩn POSIX bị giới hạn cứng ở 3 cấp (`u/g/o`). Với các yêu cầu phân quyền doanh nghiệp chi tiết hơn, bắt buộc phải kết hợp ACL (Access Control Lists) hoặc SELinux/AppArmor.
- **Kết luận:** Mô hình xây dựng đáp ứng đầy đủ yêu cầu Bài tập lớn. Nhóm đã nghiệm thu thành công mục tiêu Tuần 2: đóng gói môi trường hoàn toàn tự động, tích hợp cơ chế dọn dẹp an toàn và cho phép bất kỳ ai cũng có thể chạy lặp lại toàn bộ quy trình kiểm thử thông qua script mà không gây hỏng hóc hệ thống.
