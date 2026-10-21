# Kịch bản Mục tiêu Demo (Thời lượng: ≤ 10 phút)

**Ghi chú chung:**
- Tổng thời lượng thực tế phải kiểm soát nghiêm ngặt ≤ 10 phút.
- Minh Quyền đại diện thao tác trực tiếp trên Terminal duy nhất để giảm thiểu thời gian chuyển đổi máy/màn hình.

---

| Thời gian | Nội dung trình bày & Thao tác | Người phụ trách |
|---|---|---|
| **0:00–0:45** | **Tình huống & Mục tiêu:**<br>- Mở đầu, giới thiệu nhóm 5 và đề tài Quản lý quyền truy cập/chia sẻ dữ liệu trên Linux.<br>- Nêu ngắn gọn 3 tình huống demo cốt lõi và mục tiêu chứng minh tính an toàn/khả năng tái hiện. | **Khanh** |
| **0:45–2:00** | **Cơ sở môi trường & Lý thuyết:**<br>- Trình bày mô hình 3 user (`alice`, `bob`, `charlie`) và nhóm `project_team`.<br>- Giải thích cơ bản về `rwx`, `u/g/o` và vị trí môi trường thử nghiệm tại thư mục sandbox `/srv/hdh-permissions-demo`. | **Quyền** |
| **2:00–4:00** | **Tình huống 1 (Tệp riêng tư):**<br>- *Thao tác:* Alice tạo tệp `private.txt` (mode `0600`). Bob thử đọc/sửa -> Bị từ chối (`Permission denied`).<br>- *Thao tác:* Alice thay đổi quyền (`chmod 0640`). Bob đọc lại tệp -> Thành công; Bob sửa tệp -> Bị từ chối.<br>- *Giải thích:* Ý nghĩa quyền của owner vs group. | **Việt** |
| **4:00–5:30** | **Tình huống 2 (Chia sẻ trong nhóm):**<br>- *Thao tác:* Tạo thư mục nhóm. Chứng minh khi không dùng `setgid`, tệp do Alice tạo ra mang primary group của Alice, Bob không ghi được.<br>- *Thao tác:* Áp dụng `setgid` (`chmod g+s`) và chỉnh `umask 0002`. Alice tạo tệp mới -> Tệp kế thừa nhóm `project_team` và mode `0664`. Bob ghi thành công. Charlie (ngoài nhóm) truy cập -> Bị chặn. | **Việt** |
| **5:30–7:30** | **Tình huống 3 (Quyền xóa thư mục & Sticky bit):**<br>- *Thao tác:* Mở thư mục dùng chung `/shared` cấp quyền `777` (chưa bật sticky bit). Alice tạo tệp `alice_doc.txt`. Bob dùng lệnh `rm` xóa tệp của Alice -> Xóa thành công (do Bob có quyền `w` trên thư mục cha).<br>- *Thao tác:* Bật Sticky bit (`chmod +t /shared`). Reset lại fixture. Bob thử xóa hoặc đổi tên tệp của Alice -> Bị chặn (`Operation not permitted`). Bob thử xóa tệp do chính mình tạo -> Thành công. | **Phong** |
| **7:30–8:30** | **Đối chiếu Kiểm thử & Khả năng Reset:**<br>- Báo cáo kết quả chạy kiểm thử tự động (`run_all.sh`).<br>- Minh họa việc chạy `reset.sh` để đưa môi trường về trạng thái sạch mà không mất log, không ảnh hưởng hệ thống thật. | **Vương** |
| **8:30–9:00** | **Kết luận & Hạn chế:**<br>- Tóm tắt kết quả đạt được qua 3 tình huống.<br>- Nêu ngắn gọn hạn chế của phân quyền POSIX chuẩn và hướng mở rộng (ACL/SELinux). Cảm ơn và chuyển sang Q&A. | **Khanh** |
| **9:00–10:00**| **Quỹ thời gian dự phòng:**<br>- Dành cho các thao tác gõ lệnh phát sinh hoặc xử lý sự cố kịch bản. | **Cả nhóm** |

---

*Lưu ý: Tuần 3 cả nhóm phải tổ chức tổng duyệt ít nhất 3 lượt và ghi chép thời lượng thực tế vào biên bản.*
