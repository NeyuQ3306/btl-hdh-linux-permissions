# Danh sách Câu hỏi chuẩn bị (Q&A)

**Q1: Sự khác biệt cốt lõi giữa việc dùng quyền Group thông thường và sử dụng `setgid` trên thư mục là gì?**
- **Trả lời:** Nếu chỉ cấp quyền Group thông thường, khi user A tạo một tệp trong thư mục chung, tệp đó mang group cá nhân của user A, user B cùng nhóm vẫn có thể không sửa được. Khi có `setgid` trên thư mục, hệ điều hành tự động ép group của tệp mới sinh ra thành group của thư mục đó, đảm bảo chia sẻ liền mạch.

**Q2: Tại sao thư mục `/tmp` trên Linux cấp full quyền `777` nhưng các user không thể phá hoại tệp của nhau?**
- **Trả lời:** Do Linux áp dụng `sticky bit` (được hiển thị bằng chữ `t` ở quyền others: `rwxrwxrwt`). Cơ chế này quy định trong một thư mục dù cho phép ghi tự do, user chỉ được phép xóa hoặc đổi tên những tệp do chính user đó sở hữu.

**Q3: Lệnh `umask` có tác dụng gì và cách tính nó như thế nào?**
- **Trả lời:** `umask` là mặt nạ loại trừ quyền mặc định để tăng tính bảo mật khi tạo tệp/thư mục mới. Hệ thống lấy quyền khởi tạo tối đa (666 cho tệp, 777 cho thư mục) loại bỏ đi các bit được định nghĩa trong `umask`. Ví dụ: `umask 022` thì thư mục mới sẽ là `755` (bị tước đi quyền write của group và others).
