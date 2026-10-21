# Kịch bản Mục tiêu Demo (Thời lượng: ≤ 10 phút)

**Ghi chú chung:**
- Tổng thời lượng thực tế phải kiểm soát nghiêm ngặt ≤ 10 phút.
- Minh Quyền đại diện thao tác trực tiếp trên Terminal duy nhất để giảm thiểu thời gian chuyển đổi máy/màn hình.

---

| Thời gian | Nội dung trình bày & Thao tác | Người phụ trách |
|---|---|---|
| **0:00–0:45** | **Tình huống & Mục tiêu:**<br>- Mở đầu, giới thiệu nhóm 5 và đề tài Quản lý quyền truy cập/chia sẻ dữ liệu trên Linux.<br>- Nêu ngắn gọn 3 tình huống demo cốt lõi. | **Khanh** |
| **0:45–2:00** | **Cơ sở môi trường & Lý thuyết:**<br>- Trình bày mô hình 3 user (`hdperm_alice`, `hdperm_bob`, `hdperm_outside`) và nhóm `hdperm_team`.<br>- Giải thích cơ bản về `rwx`, `u/g/o` và vị trí môi trường thử nghiệm sandbox. | **Quyền** |
| **2:00–4:00** | **Tình huống 1 (Tệp riêng tư):**<br>- *Thao tác:* Tại thư mục cha có quyền đi qua (traversal), `hdperm_alice` tạo `private/secret.txt` (mode `0600`). `hdperm_bob` bị từ chối đọc/sửa.<br>- *Thao tác:* `hdperm_alice` đổi mode thành `0640` **và đổi group thành `hdperm_team`**. `hdperm_bob` đọc thành công nhưng không thể sửa. | **Việt** |
| **4:00–5:30** | **Tình huống 2 (Chia sẻ trong nhóm):**<br>- *Thao tác:* Tại thư mục `project/` (`root:hdperm_team`, mode `2770`). Tệp `report.txt` (`Alice:hdperm_team`, mode `0660`) cho phép Alice/Bob cùng đọc, sửa. Người ngoài bị chặn.<br>- *Giải thích:* Bật `setgid` để giữ group cho tệp mới; kết hợp `umask 0002` để có group-write (vì bản thân `setgid` không tự cấp quyền ghi). | **Việt** |
| **5:30–7:30** | **Tình huống 3 (Quyền xóa thư mục, Traversal & Sticky bit):**<br>- *Thao tác 1:* Tại thư mục `shared/` (`root:hdperm_team`, mode `0770`). `hdperm_bob` xóa thành công tệp mode **`0644`** của `hdperm_alice`.<br>- *Thao tác 2 (Sticky bit):* Tạo lại tệp, đổi thư mục lên mode `1770` (`+t`). `hdperm_bob` không thể xóa/đổi tên tệp của Alice, nhưng vẫn tạo/xóa tệp của mình. (Lưu ý: sticky không cấm sửa nội dung nếu tệp cho phép ghi).<br>- *Thao tác 3 (Traversal):* Rút quyền `x` của thư mục để minh họa việc mất quyền đi qua (traversal). | **Phong** |
| **7:30–8:30** | **Đối chiếu Kiểm thử & Hướng đi Tuần 2:**<br>- Báo cáo kết quả chạy kiểm thử thủ công ở Tuần 1.<br>- Trình bày hướng thiết kế tự động hóa cho Tuần 2: Xây dựng script setup/reset đưa môi trường về trạng thái sạch mà không xóa log, không ảnh hưởng hệ thống thật. | **Vương** |
| **8:30–9:00** | **Kết luận & Hạn chế:**<br>- Tóm tắt kết quả đạt được qua 3 tình huống.<br>- Nêu ngắn gọn hạn chế của phân quyền POSIX chuẩn. | **Khanh** |
| **9:00–10:00**| **Quỹ thời gian dự phòng:**<br>- Dành cho các thao tác gõ lệnh phát sinh hoặc xử lý sự cố kịch bản. | **Cả nhóm** |

---

*Lưu ý: Tuần 3 cả nhóm phải tổ chức tổng duyệt ít nhất 3 lượt và ghi chép thời lượng thực tế vào biên bản.*
