# Bộ Câu hỏi Chuẩn bị Bảo vệ (Q&A)

---

### Q1: Bảng quyền `rwx` trên tệp khác với trên thư mục như thế nào?
- **Trả lời:**
  - **Đối với Tệp (File):**
    - `r` (Read): Cho phép đọc/xem nội dung tệp (ví dụ: `cat`, `less`).
    - `w` (Write): Cho phép chỉnh sửa, ghi thêm hoặc xóa nội dung bên trong tệp.
    - `x` (Execute): Cho phép thực thi tệp như một chương trình binary hoặc script.
  - **Đối với Thư mục (Directory):**
    - `r` (Read): Cho phép xem danh sách tên các tệp/thư mục con bên trong (`ls`). Nếu không có quyền `x`, không thể xem chi tiết kích thước, quyền hay nội dung tệp.
    - `w` (Write): Cho phép tạo mới, xóa, hoặc đổi tên các tệp/thư mục con bên trong (cần kết hợp với quyền `x`).
    - `x` (Execute): Cho phép đi qua/băng qua thư mục (`cd` vào thư mục, mở hoặc đọc tệp con bên trong nếu biết chính xác đường dẫn).

---

### Q2: Người dùng không có quyền ghi (`w`) trên một tệp thì có xóa được tệp đó không? Vì sao?
- **Trả lời:**
  - **CÓ THỂ XÓA ĐƯỢC.**
  - **Nguyên nhân:** Thao tác xóa một tệp bản chất là chỉnh sửa danh sách liên kết tệp (directory entry) nằm trong **thư mục cha** chứa tệp đó. Do đó, quyền xóa tệp phụ thuộc hoàn toàn vào quyền ghi (`w`) và thực thi (`x`) của người dùng trên **thư mục cha**, chứ không phụ thuộc vào quyền ghi trên bản thân tệp.
  - *(Lưu ý: Nếu tệp là read-only, lệnh `rm` sẽ đưa ra lời cảnh báo hỏi xác nhận, nhưng nếu chọn `yes`, tệp vẫn bị xóa thành công).*

---

### Q3: Vì sao bắt buộc phải thử nghiệm bằng tài khoản người dùng thường (user thường) mà không dùng `root`?
- **Trả lời:**
  - Tài khoản `root` (superuser) có đặc quyền hệ thống cao nhất, tự động bỏ qua (bypass) hầu hết các lớp kiểm tra phân quyền chuẩn (`rwx`, `umask`, `sticky bit`).
  - Nếu thực nghiệm bằng `root`, mọi thao tác đọc, ghi, xóa luôn luôn thành công, khiến việc demo kiểm thử bị sai lệch và không phản ánh đúng cơ chế bảo mật phân quyền đối với người dùng thông thường trong thực tế.

---

### Q4: Khi nào việc thay đổi nhóm (Group) của người dùng chưa có hiệu lực ngay trong phiên làm việc (session) hiện tại?
- **Trả lời:**
  - Khi một tài khoản được thêm vào nhóm mới (ví dụ dùng lệnh `usermod -aG group user`), danh sách nhóm của phiên làm việc shell hiện tại đã được nạp sẵn tại thời điểm người dùng đăng nhập.
  - Vì vậy, thay đổi nhóm chưa có hiệu lực ngay trong shell đang mở. Để có hiệu lực, người dùng phải đăng nhập lại (re-login), mở phiên làm việc mới, hoặc thực thi lệnh `newgrp <group_name>` / `su - <user>` để làm mới danh sách nhóm phụ trong phiên hiện tại.

---

### Q5: Quyền `setgid` có tự động cấp quyền ghi cho nhóm (`group-write`) không? `umask` có vai trò gì trong đó?
- **Trả lời:**
  - **`setgid` KHÔNG tự động cấp quyền ghi cho nhóm.** Khi bật `setgid` trên thư mục (`chmod g+s`), nó chỉ có tác dụng ép các tệp/thư mục con được tạo ra bên trong kế thừa **Group sở hữu** của thư mục cha.
  - **Vai trò của `umask`:** Quyền thực tế (`mode`) của tệp mới sinh ra bị chi phối bởi giá trị `umask` của tiến trình tạo tệp. Nếu `umask` mặc định là `0022` (tước quyền write của group), tệp mới sinh ra sẽ chỉ có quyền `rw-r--r--` (group không sửa được). Do đó, cần thiết lập `umask 0002` (hoặc `0007`) để tệp sinh ra tự động có quyền `rw-rw-r--` (`group-write`).

---

### Q6: `Sticky bit` cấm điều gì? Chủ tệp, chủ thư mục và tài khoản `root` có ngoại lệ gì không?
- **Trả lời:**
  - **Cấm:** Ngăn cản người dùng xóa hoặc đổi tên tệp/thư mục con nằm trong thư mục chung nếu người dùng đó **không phải là chủ sở hữu (owner)** của tệp/thư mục con đó, kể cả khi thư mục chung cấp full quyền ghi cho tất cả mọi người (`777` hoặc `rwxrwxrwt`).
  - **Các ngoại lệ (những trường hợp VẪN CÓ QUYỀN xóa/đổi tên):**
    1. Chủ sở hữu của tệp/thư mục con đó (File owner).
    2. Chủ sở hữu của thư mục cha chứa tệp (Directory owner).
    3. Tài khoản siêu quản trị `root`.

---

### Q7: Vì sao bài tập lớn chọn thực hiện trên đĩa Linux native thay vì sử dụng thư mục chia sẻ từ Windows (Shared Folder)?
- **Trả lời:**
  - Đĩa cục bộ trên Linux (định dạng `ext4`/`xfs`) hỗ trợ đầy đủ và nguyên bản chuẩn phân quyền POSIX (User/Group/Other, permission bits, `setgid`, `sticky bit`, `umask`, UID/GID).
  - Nếu dùng thư mục chia sẻ từ Windows (như mount Samba/CIFS hoặc VirtualBox Shared Folder `vboxsf`), hệ điều hành bắt buộc phải ánh xạ (map) quyền của hệ thống tệp Windows (NTFS) sang Linux. Quá trình này sẽ làm sai lệch hoặc không hỗ trợ chính xác các tính năng đặc thù của Linux như `setgid`, `sticky bit` hay kiểm soát `umask`.

---

### Q8: Nhóm tự phát triển những gì trong bài tập lớn? Lệnh `reset` có nguy cơ ảnh hưởng đến dữ liệu ngoài demo không?
- **Trả lời:**
  - **Phần nhóm tự phát triển:**
    - Toàn bộ kịch bản tình huống thực nghiệm.
    - Script khởi tạo môi trường (`scripts/setup.sh`) và khôi phục trạng thái (`scripts/reset.sh`).
    - Script chạy tự động kịch bản demo (`run_demo.sh` và các script con).
    - Bộ công cụ kiểm thử tự động kiểm tra mã lỗi và trạng thái tệp (`tests/automated/run_all.sh`).
  - **An toàn của lệnh `reset`:** Lệnh `reset.sh` **KHÔNG** làm ảnh hưởng dữ liệu ngoài demo. Script được lập trình an toàn tuyệt đối:
    - Chỉ thao tác khoanh vùng chính xác bên trong thư mục sandbox `/srv/hdh-permissions-demo`.
    - Kiểm tra nghiêm ngặt sự tồn tại của `marker file` định danh sandbox trước khi thực thi xóa.
    - Không can thiệp vào thư mục cá nhân (`/home/*`) hay dữ liệu hệ thống thật.
    - Giữ nguyên thư mục lưu trữ log kiểm thử để phục vụ đối chiếu.
