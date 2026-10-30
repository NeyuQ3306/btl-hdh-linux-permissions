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
  - Tài khoản `root` (superuser) có đặc quyền hệ thống cao nhất, tự động bỏ qua (bypass) hầu hết các lớp kiểm tra phân quyền chuẩn (các kiểm tra DAC như `rwx`, `sticky bit`).
  - Nếu thực nghiệm bằng `root`, phần lớn các thao tác sẽ tự động thành công (tuy không phải là tất cả). Điều này khiến việc demo kiểm thử bị sai lệch và không phản ánh đúng cơ chế bảo mật đối với người dùng thông thường. (Lưu ý: `root` không vượt qua `umask`, mặt nạ quyền `umask` vẫn áp dụng bình thường cho tiến trình của `root`).

---

### Q4: Khi nào việc thay đổi nhóm (Group) của người dùng chưa có hiệu lực ngay trong phiên làm việc (session) hiện tại?
- **Trả lời:**
  - Khi một tài khoản được thêm vào nhóm mới, danh sách nhóm của phiên làm việc shell hiện tại đã được nạp sẵn tại thời điểm đăng nhập nên chưa có hiệu lực ngay.
  - **Cách xử lý cho tài khoản demo:** Do các tài khoản test (`hdperm_alice`, `hdperm_bob`) bị khóa mật khẩu và dùng shell `nologin`, ta không thể dùng các lệnh như `su` hay `newgrp`. Thay vào đó, phải dùng tài khoản điều phối (có quyền sudo) để tạo tiến trình mới: chạy `sudo -u hdperm_bob -- id` (hoặc `sudo -u hdperm_bob -- COMMAND`). Lúc này tiến trình mới sinh ra sẽ nhận danh sách nhóm đã được cập nhật.

---

### Q5: Quyền `setgid` có tự động cấp quyền ghi cho nhóm (`group-write`) không? `umask` có vai trò gì trong đó?
- **Trả lời:**
  - **`setgid` KHÔNG tự động cấp quyền ghi cho nhóm.** Khi bật `setgid` trên thư mục (`chmod g+s`), nó chỉ ép các tệp/thư mục con được tạo ra kế thừa **Group sở hữu** của thư mục cha.
  - **Vai trò của `umask`:** `umask` chỉ có chức năng **tước bỏ (loại quyền)**, không tự thêm quyền. Ví dụ: Nếu một chương trình yêu cầu tạo tệp mới với mode `0666`, việc thiết lập `umask 0002` sẽ giúp tệp sinh ra có quyền `0664` (`rw-rw-r--`, giữ được group-write). Tuy nhiên, nếu chương trình chỉ yêu cầu tạo tệp `0600`, thì `umask 0002` không thể tự động cấp thêm quyền ghi cho nhóm.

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
    - Script khởi tạo môi trường (`scripts/setup.sh`) và khôi phục trạng thái (`scripts/reset.sh`).
    - Bộ công cụ kiểm thử tự động kiểm tra mã lỗi và trạng thái tệp.
  - **Mức độ an toàn của lệnh `reset`:** Script được thiết kế kiểm soát trong phạm vi sandbox (giả định đã qua kiểm tra hợp lệ):
    - Dựa vào danh mục `specs()` trong `scripts/common/environment.py` và tệp `.hdperm-manifest` để xác minh inventory trước khi thực hiện `unlink`.
    - Không can thiệp vào thư mục cá nhân (`/home/*`) hay dữ liệu hệ thống thật.
    - Giữ nguyên thư mục lưu trữ log kiểm thử để phục vụ đối chiếu.

---

### Q9: Làm thế nào script kiểm thử tự động (`run_all.sh`) nhận biết được một thao tác là Thành công (PASS) hay Thất bại (FAIL) mà không cần mắt người nhìn?
- **Trả lời:**
  - Script không dựa vào `stat mode` hay chuỗi `stderr` đơn lẻ, và không xem các mã thoát `126` (Permission denied khi execute) hoặc `127` (Command not found) là bằng chứng chứng minh PASS hay bị từ chối quyền (denial) đúng nguyên nhân.
  - Script thực hiện kiểm tra đa tầng:
    1. **Xác minh actor:** Kiểm tra danh tính (UID/GID) và nhóm của tiến trình thực thi.
    2. **Mã thoát & Errno:** Kết hợp mã thoát tiến trình (`process exit`) với mã lỗi `errno` dạng JSON do Python actor trả về trên stdout. Ví dụ: `D03` thao tác `unlink`/`rename` bị sticky bit chặn trả về `EPERM=1` (Operation not permitted); `D01` thiếu quyền `x` hoặc cố ghi tệp `0644` trả về `EACCES=13` (Permission denied).
    3. **Đối chiếu trạng thái:** Kiểm tra toàn bộ thuộc tính tệp trước và sau thao tác (owner, group, mode, nội dung tệp, mã băm SHA-256, inode và tên tệp) để đảm bảo dữ liệu không bị thay đổi ngoài ý muốn.

---

### Q10: Việc chạy script khôi phục (`reset.sh`) có nguy cơ vô tình xóa nhầm dữ liệu thật của hệ thống hay không? Nhóm phòng chống thế nào?
- **Trả lời:**
  - Thao tác được kiểm soát an toàn trong phạm vi sandbox dựa trên giả định hệ thống đã được kiểm tra.
  - Tệp `.hdperm-manifest` do `setup.sh` sinh ra được dùng để xác minh đúng môi trường sandbox và tài khoản thử nghiệm. Danh mục (catalog) các tệp fixture không lưu trực tiếp trong manifest mà được quản lý tại hàm `specs()` trong `scripts/common/environment.py`.
  - Quá trình reset sẽ kiểm tra toàn bộ inventory (đối chiếu tên, owner, group, mode, nội dung, đồng thời loại trừ các symlink, hardlink hoặc điểm gắn mount lạ), sau đó mới thực hiện lệnh `unlink` xóa từng fixture cụ thể. Nhóm tuyệt đối không sử dụng các lệnh xóa đệ quy thiếu kiểm soát như `rm -rf`.

---

### Q11: Tại sao các lệnh kiểm chứng yêu cầu mô phỏng quyền User thường, nhưng quá trình tự động lại cần chuyển ngữ cảnh linh hoạt?
- **Trả lời:**
  - Kịch bản tự động được chia làm nhiều tầng để đảm bảo tính chính xác và an toàn phân quyền:
    1. **Coordinator thường (Launcher):** Chạy bằng user thường, đóng vai trò khởi tạo luồng và điều phối các scenario.
    2. **Worker root (`sudo`):** Sudo cấp quyền cho worker để xác minh, chuẩn bị fixture (đổi owner/mode), khôi phục, reset và thu thập trạng thái (snapshot). Tuyệt đối không đồng nhất root worker với actor.
    3. **Tiến trình actor riêng (`sudo -u USER`):** Các syscall kiểm thử quyền (như P/G/D) chạy dưới actor riêng không-root qua `sudo -u` với UID/GID/groups được ghi lại.
    4. **Runner:** Đọc lại bằng chứng không mặc định cần root; chế độ thực thi mới gọi công cụ theo giao diện đã ghim.
  - Mô hình này giúp kiểm soát an toàn thao tác trong phạm vi sandbox dựa trên giả định môi trường đã được kiểm tra hợp lệ, **không tuyên bố sandbox là cô lập tuyệt đối**.