# Slide — Minh Quyền

Cập nhật phân công ngày 14/11/2026. Quyền biên soạn, chỉnh sửa và xuất slide để thống nhất nội dung giữa hai người báo cáo là Vương và Quyền. Bỏ hạng mục báo cáo DOCX. Trình bày 6 phút và trả lời vấn đáp 4 phút. Khanh dùng máy/VM của mình để demo; không kiểm lại trên máy thứ hai.

- Vương giới thiệu đề tài, giải thích lệnh dùng chung và trình bày demo 1.
- Quyền trình bày demo 2–3 và kết luận.
- Khanh thao tác toàn bộ lệnh trên máy demo, chờ output rồi dừng màn hình để người nói giải thích. Khanh chuẩn bị video theo SHA cuối.
- Việt rà kỹ thuật tệp/nhóm, umask, setgid; Phong rà quyền thư mục, sticky bit, xóa/đổi tên.

Slide theo [kịch bản 6 phút](../demo-script.md): giới thiệu chức năng, lệnh dùng nhiều lần, ba demo và kết luận. Ảnh Terminal cần đọc được; mỗi demo nêu tình huống, giải thích output và liên hệ thực tế nếu còn thời gian.

Quyền bàn giao bản xuất slide và phiên bản đã rà. Việt/Phong gửi xác nhận kỹ thuật hoặc điểm cần sửa, Vương đối chiếu số liệu với bằng chứng. [Phân công](../plan/phan-cong-3-tuan.md).

## Bố cục để Quyền làm slide

| Slide | Người nói | Nội dung và điểm chuyển Terminal |
|---|---|---|
| 1 | Vương | Tên đề tài, ba chức năng và mục tiêu bảo vệ/chia sẻ dữ liệu. 25 giây. |
| 2 | Vương | Giải thích id, ls -l, chmod, chown; r/w/x và PASS/denial trước các demo. 30 giây. |
| 3 | Vương | Private: 0600 và 0640, P01–P04. Khanh chạy private và giữ output. 70 giây tính cả lệnh. |
| 4 | Quyền | Group-share: G01–G03, setgid kế thừa nhóm và umask 0002/0022. 80 giây tính cả lệnh. |
| 5 | Quyền | Shared-dir: D01–D04, w+x, sticky và quyền ghi nội dung. 105 giây tính cả lệnh. |
| 6 | Quyền | Tổng kết và ứng dụng nếu còn thời gian. 20 giây. |
| Phụ lục | Theo câu hỏi | Câu hỏi nền tảng, phạm vi kiểm thử, SHA nguồn và link bằng chứng. Dùng trong 4 phút vấn đáp. |

30 giây còn lại trong 6 phút là khoảng dự phòng độ trễ. Bố cục này là hướng dẫn nội dung, chưa phải bản xuất slide mới. PDF/ZIP/ảnh đã có trong thư mục là bản cũ cho tới khi Quyền xuất và đối chiếu lại.

Khi xuất bản cuối: ghi SHA nguồn, giữ chữ/output đủ đọc, tách speaker notes khỏi nội dung chiếu. Không dùng số liệu lịch sử như kết quả chạy mới trên máy Khanh. Xem [checklist](../release.md) và [bàn giao Quyền](../plan/w3-quyen-handoff.md).
