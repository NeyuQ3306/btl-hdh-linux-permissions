# Kịch bản Mục tiêu Demo (Thời lượng: ≤ 10 phút)

**Ghi chú chung:**
- Tổng thời lượng thực tế phải kiểm soát nghiêm ngặt ≤ 10 phút.
- Minh Quyền đại diện thao tác trực tiếp trên Terminal duy nhất để giảm thiểu thời gian chuyển đổi máy/màn hình.

---

| Thời gian | Nội dung trình bày & Thao tác | Người phụ trách |
|---|---|---|
| **0:00–0:45** | **Tình huống & Mục tiêu:**<br>- Mở đầu, giới thiệu nhóm 5 và đề tài Quản lý quyền truy cập/chia sẻ dữ liệu trên Linux.<br>- Nêu ngắn gọn 3 tình huống demo cốt lõi. | **Khanh** |
| **0:45–2:00** | **Cơ sở môi trường & Lý thuyết:**<br>- Trình bày mô hình 3 user (`hdperm_alice`, `hdperm_bob`, `hdperm_outside`) và nhóm `hdperm_team`.<br>- Giải thích cơ bản về `rwx`, `u/g/o` và vị trí môi trường thử nghiệm sandbox. | **Quyền** |
| **2:00–4:00** | **Tình huống 1 (Tệp riêng tư):**<br>- *Thao tác:* `hdperm_alice` tạo tệp `private.txt` (mode `0600`). `hdperm_bob` thử đọc/sửa -> Bị từ chối (`Permission denied`).<br>- *Thao tác:* `hdperm_alice` thay đổi quyền (`chmod 0640`). `hdperm_bob` đọc lại tệp -> Thành công; sửa tệp -> Bị từ chối. | **Việt** |
| **4:00–5:30** | **Tình huống 2 (Chia sẻ trong nhóm):**<br>- *Thao tác:* Tạo thư mục nhóm. Chứng minh khi không dùng `setgid`, tệp do `hdperm_alice` tạo ra mang primary group của `hdperm_alice`, `hdperm_bob` không ghi được.<br>- *Thao tác:* Áp dụng `setgid` (`chmod g+s`) và chỉnh `umask 0002`. `hdperm_alice` tạo tệp mới. `hdperm_bob` ghi thành công. Người ngoài (`hdperm_outside`) truy cập -> Bị chặn. | **Việt** |
| **5:30–7:30** | **Tình huống 3 (Quyền xóa thư mục & Sticky bit):**<br>- *Thao tác:* Mở thư mục dùng chung cấp mode `0770` (chưa bật sticky bit). `hdperm_alice` tạo tệp. `hdperm_bob` dùng lệnh `rm` xóa tệp của `hdperm_alice` -> Xóa thành công.<br>- *Thao tác:* Đổi mode thư mục lên `1770` (bật Sticky bit `+t`). Reset lại fixture. `hdperm_bob` thử xóa hoặc đổi tên tệp của `hdperm_alice` -> Bị chặn (`Operation not permitted`). `hdperm_bob` thử xóa tệp của chính mình -> Thành công. | **Phong** |
| **7:30–8:30** | **Đối chiếu Kiểm thử & Khả năng Reset:**<br>- Báo cáo kết quả chạy kiểm thử thủ công/tự động.<br>- Minh họa việc đưa môi trường về trạng thái sạch mà không mất log, không ảnh hưởng hệ thống thật. | **Vương** |
| **8:30–9:00** | **Kết luận & Hạn chế:**<br>- Tóm tắt kết quả đạt được qua 3 tình huống.<br>- Nêu ngắn gọn hạn chế của phân quyền POSIX chuẩn. | **Khanh** |
| **9:00–10:00**| **Quỹ thời gian dự phòng:**<br>- Dành cho các thao tác gõ lệnh phát sinh hoặc xử lý sự cố kịch bản. | **Cả nhóm** |

---

*Lưu ý: Tuần 3 cả nhóm phải tổ chức tổng duyệt ít nhất 3 lượt và ghi chép thời lượng thực tế vào biên bản.*
