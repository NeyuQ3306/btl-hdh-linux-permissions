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
  - **Nguyên nhân:** Thao tác xóa một tệp bản chất là chỉnh sửa danh sách liên kết tệp (directory entry) nằm trong **thư mục cha** chứa tệp đó. Do đó, quyền xóa tệp phụ thuộc vào quyền ghi (`w`) và thực thi (`x`) của người dùng trên **thư mục cha**, chứ không phụ thuộc vào quyền ghi trên bản thân tệp.
  - **Ngoại lệ:** Trong điều kiện demo thông thường, xóa tên tệp cần `w+x` trên thư mục cha, không cần `w` trên tệp; tuy nhiên, sticky bit hoặc các hạn chế hệ thống khác có thể chặn thao tác dù người dùng đã có đủ `w+x`.
  - **Về lệnh `rm`:** Lệnh `rm` chỉ có thể hỏi xác nhận tùy thuộc vào tùy chọn và đầu vào terminal; lệnh `rm -f` có tác dụng bỏ câu hỏi xác nhận, hoàn toàn không có khả năng vượt quyền hệ thống.

---

### Q3: Vì sao bắt buộc phải thử nghiệm bằng tài khoản người dùng thường (user thường) mà không dùng `root`?
- **Trả lời:**
  - Tài khoản `root` (superuser) có đặc quyền hệ thống cao nhất, tự động bỏ qua (bypass) hầu hết các lớp kiểm tra phân quyền chuẩn (`rwx`, `umask`, `sticky bit`).
  - Nếu thực nghiệm bằng `root`, phần lớn các thao tác sẽ tự động thành công (tuy không phải là tất cả, ví dụ `root` vẫn bị chặn thao tác nếu tệp bị khóa thuộc tính immutable hoặc nằm trên phân vùng mount chỉ đọc). Điều này khiến việc demo kiểm thử bị sai lệch và không phản ánh đúng cơ chế bảo mật phân quyền đối với người dùng thông thường trong thực tế.

---

### Q4: Khi nào việc thay đổi nhóm (Group) của người dùng chưa có hiệu lực ngay trong phiên làm việc (session) hiện tại?
- **Trả lời:**
  - Khi một tài khoản được thêm vào nhóm mới (ví dụ dùng lệnh `usermod -aG group user`), danh sách nhóm của phiên làm việc shell hiện tại đã được nạp sẵn tại thời điểm người dùng đăng nhập.
  - Vì vậy, thay đổi nhóm chưa có hiệu lực ngay trong shell đang mở. Để có hiệu lực, người dùng phải đăng nhập lại (re-login), mở phiên làm việc mới, hoặc thực thi lệnh `newgrp <group_name>`, `su - <user>` (đối với tài khoản có shell đăng nhập bình thường), hoặc sử dụng `su -s /bin/bash <user>` (đối với các tài khoản hệ thống được cấu hình shell là `nologin`) để làm mới danh sách nhóm phụ trong phiên hiện tại.

---

### Q5: Quyền `setgid` có tự động cấp quyền ghi cho nhóm (`group-write`) không? `umask` có vai trò gì trong đó?
- **Trả lời:**
  - **`setgid` KHÔNG tự động cấp quyền ghi cho nhóm.** Khi bật `setgid` trên thư mục (`chmod g+s`), nó chỉ có tác dụng ép các tệp/thư mục con được tạo ra bên trong kế thừa **Group sở hữu** của thư mục cha.
  - **Vai trò của `umask`:** Quyền thực tế (`mode`) của tệp mới sinh ra bị chi phối bởi giá trị `umask` của tiến trình tạo tệp. Nếu `umask` mặc định là `0022` (tước quyền write của group), tệp mới sinh ra sẽ chỉ có quyền `0644` (`rw-r--r--`, group không sửa được). Do đó, cần thiết lập `umask 0002` để tệp sinh ra tự động có quyền `0664` (`rw-rw-r--`), hoặc thiết lập `umask 0007` để tệp sinh ra có quyền `0660` (`rw-rw----`), đảm bảo nhóm có quyền ghi (`group-write`).

---

### Q6: `Sticky bit` cấm điều gì? Chủ tệp, chủ thư mục và tài khoản `root` có ngoại lệ gì không?
- **Trả lời:**
  - **Cấm:** Ngăn cản người dùng xóa hoặc đổi tên tệp/thư mục con nằm trong thư mục chung nếu người dùng đó **không phải là chủ sở hữu (owner)** của tệp/thư mục con đó, kể cả khi thư mục chung cấp full quyền ghi.
  - **Các ngoại lệ (những trường hợp VẪN CÓ QUYỀN xóa/đổi tên):**
    1. Chủ sở hữu của tệp/thư mục con đó (File owner).
    2. Chủ sở hữu của thư mục cha chứa tệp (Directory owner).
    3. Tài khoản siêu quản trị `root`.
  - **Lưu ý quan trọng về ngoại lệ:** Chủ sở hữu (owner) vẫn phải đáp ứng quyền thư mục thông thường (cần `w+x` trên thư mục cha). Sticky bit không cấp thêm quyền `w+x` và không bảo vệ nội dung tệp khi quyền của tệp cho phép ghi.
  - **Ví dụ về mode:** 
    - `0777` là chưa sticky.
    - `1777` hiển thị `rwxrwxrwt`. 
    - Demo nhóm dùng `1770`, hiển thị `drwxrwx--T`.

---

### Q7: Vì sao bài tập lớn chọn thực hiện trên đĩa Linux native thay vì sử dụng thư mục chia sẻ từ Windows (Shared Folder)?
- **Trả lời:**
  - Đĩa cục bộ trên Linux hỗ trợ đầy đủ chuẩn phân quyền POSIX. Ngoài ra, thư mục gốc `/srv/hdh-permissions-demo` được thiết lập do `root` sở hữu với mode `0755` để đảm bảo tính phân lập, các user thí nghiệm có thể đi qua nhưng không thể phá hoại cấu trúc thư mục cha.
  - Nếu dùng thư mục chia sẻ từ Windows, hệ thống bắt buộc phải ánh xạ quyền (NTFS sang Linux), làm sai lệch các tính năng đặc thù như `setgid`, `sticky bit` hay `umask`.

---

### Q8: Nhóm tự phát triển những gì trong bài tập lớn? Lệnh `reset` có nguy cơ ảnh hưởng đến dữ liệu ngoài demo không?
- **Trả lời:**
  - **Phần nhóm tự phát triển:**
    - Toàn bộ kịch bản tình huống thực nghiệm.
    - Script khởi tạo môi trường (`scripts/setup.sh`) và khôi phục trạng thái (`scripts/reset.sh`) (đang hoàn thiện cho Tuần 2).
    - Bộ công cụ kiểm thử tự động kiểm tra mã lỗi và trạng thái tệp.
  - **Mức độ an toàn của lệnh `reset`:** Script được thiết kế kiểm soát chặt chẽ để không ảnh hưởng dữ liệu ngoài demo:
    - Chỉ thao tác khoanh vùng chính xác bên trong thư mục sandbox.
    - Kiểm tra nghiêm ngặt sự tồn tại của `marker file` định danh sandbox trước khi thực thi xóa.
    - Không can thiệp vào thư mục cá nhân (`/home/*`) hay dữ liệu hệ thống thật.
    - Giữ nguyên thư mục lưu trữ log kiểm thử để phục vụ đối chiếu.
