# Đề cương Báo cáo: Quản lý quyền truy cập và chia sẻ dữ liệu trên Linux

## 1. Cơ sở lý thuyết tối thiểu
### 1.1. Hệ thống quyền truy cập cơ bản
- Định nghĩa phân quyền 3 cấp: Chủ sở hữu (Owner/u), Nhóm (Group/g), Người dùng khác (Others/o).
- Cơ chế rwx: Quyền đọc (Read - r/4), Quyền ghi/sửa (Write - w/2), Quyền thực thi (Execute - x/1).
- Các lệnh thao tác: `chmod` (thay đổi quyền), `chown` (chuyển chủ sở hữu), `chgrp` (chuyển nhóm).

### 1.2. Quyền truy cập đặc biệt (Special Permissions)
- **setgid (Set Group ID):** Khi thiết lập trên thư mục, các tệp tạo ra bên trong sẽ tự động kế thừa nhóm (group) của thư mục đó thay vì nhóm mặc định của người tạo.
- **umask:** Mặt nạ lọc quyền, quyết định quyền mặc định khi tệp/thư mục mới được sinh ra (Công thức: Quyền thực tế = Quyền tối đa mức hệ thống `AND NOT` umask).
- **Sticky bit:** Lớp bảo vệ bổ sung trên thư mục dùng chung. Ngăn chặn người dùng xóa hoặc đổi tên tệp do người khác sở hữu, dù thư mục đó có cấp quyền Write cho tất cả.

## 2. Phân tích các kịch bản thực nghiệm
### 2.1. Bảo vệ tệp cá nhân (Demo: Văn Việt)
- **Tình huống:** Tệp `private.txt` của Alice. Bob cố gắng đọc/sửa nhưng bị từ chối.
- **Giải pháp:** Sử dụng `chmod` thu hồi quyền của Others. Sau đó cấp lại quyền đọc (0640) để Bob có thể xem nhưng không thể sửa.

### 2.2. Chia sẻ tài liệu trong nhóm (Demo: Văn Việt)
- **Tình huống:** Nhóm làm việc `project_team` (Alice, Bob). Người dùng ngoài nhóm (Charlie) bị chặn hoàn toàn.
- **Giải pháp:** Cấp quyền cho Group. Đối chiếu sự khác biệt khi thư mục chung áp dụng `setgid` kết hợp điều chỉnh `umask` để tệp mới luôn mang quyền `rw-` cho cả nhóm.

### 2.3. Bảo vệ thư mục dùng chung (Demo: Thế Phong)
- **Tình huống:** Thư mục chung `/shared`. Bob cố tình xóa tệp của Alice.
- **Giải pháp:** Áp dụng `sticky bit` (`chmod +t`). Chứng minh Bob vẫn tạo được tệp của mình nhưng nhận lỗi `Operation not permitted` khi chạm vào tệp của Alice.
