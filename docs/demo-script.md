# Kịch bản: trình bày 6 phút, vấn đáp 4 phút

Cập nhật theo phân công ngày 14/11/2026. Vương và Quyền trình bày, Khanh thao tác toàn bộ lệnh. Quyền phụ trách slide và thống nhất nội dung với Vương. Bỏ hạng mục báo cáo DOCX. Khanh dùng máy/VM của mình để demo; không yêu cầu kiểm lại trên máy thứ hai.

## Thời lượng và thao tác

| Thời gian | Người trình bày | Nội dung | Khanh thao tác |
|---|---|---|---|
| 0:00–0:25 | Vương | Đề tài và ba chức năng bảo vệ tệp, chia sẻ nhóm, quyền thư mục | Slide tổng quan |
| 0:25–0:55 | Vương | chmod đổi quyền, chown đổi chủ/nhóm, ls -l xem quyền; r/w/x; PASS là đúng expected, gồm denial dự kiến | Slide chú giải |
| 0:55–2:05 | Vương | Demo 1 về tệp riêng tư | bash scripts/run_demo.sh private |
| 2:05–3:25 | Quyền | Demo 2 về chia sẻ nhóm | bash scripts/run_demo.sh group-share |
| 3:25–5:10 | Quyền | Demo 3 về quyền thư mục và sticky bit | bash scripts/run_demo.sh shared-dir |
| 5:10–5:30 | Quyền | Tổng kết quyền tệp/thư mục, setgid/umask và sticky bit | Slide kết luận |
| 5:30–6:00 | Cả nhóm | Dự phòng độ trễ | |

Các mốc dự kiến tính cả thời gian chạy lệnh. Trước giờ báo cáo, Khanh chuẩn bị môi trường, xác thực sudo tại Terminal chạy demo và mở đúng checkout theo SHA cuối đã bàn giao.

## Cách phối hợp từng demo

Người nói giới thiệu mục đích, Khanh chạy lệnh và chờ kết quả. Khanh giữ màn hình tại các dòng ca đang giải thích. Người nói nêu actor, thao tác, kết quả và ý nghĩa quyền tương ứng. Có thể thêm ứng dụng thực tế nếu còn thời gian.

### Demo 1 — Vương

Mục đích: bảo vệ tệp của Alice và cấp thêm quyền đọc cho Bob khi cần.
Dừng ở P01–P04. Với tệp 0600, Alice đọc/ghi được, Bob bị chặn. Với tệp 0640 và nhóm phù hợp, Bob đọc được nhưng không ghi được.
Ứng dụng có thể nêu: tài liệu cá nhân cần chia sẻ quyền xem cho đồng nghiệp.

### Demo 2 — Quyền

Mục đích: các thành viên cùng cập nhật tệp dự án và hạn chế người ngoài.
Dừng ở G01–G03. Alice/Bob cùng đọc và ghi tệp báo cáo; người ngoài nhóm bị chặn.
Giải thích setgid giúp tệp mới kế thừa nhóm thư mục cha. Đối chứng umask 0022 cho tệp 0644 với umask 0002 cho tệp 0664; setgid tự nó không cấp group-write.
Ứng dụng có thể nêu: thư mục làm việc chung của phòng ban.

### Demo 3 — Quyền

Dừng ở D01–D04:
- D01: thiếu x trên thư mục khiến Bob bị chặn truy cập tệp; khôi phục x cho phép đọc lại.
- D02: Bob có w+x trên thư mục cha nên xóa được tệp Alice trước khi bật sticky.
- D03: ở mode 0644, Bob bị chặn xóa/đổi tên tệp Alice do sticky (EPERM), và bị chặn ghi nội dung do quyền tệp (EACCES). Đổi tệp sang 0664, Bob ghi được nhưng thử xóa lại vẫn bị sticky chặn. Sticky là điều kiện bổ sung khi xóa/đổi tên; actor thường vẫn cần w+x ở thư mục cha. Chủ tệp, chủ thư mục hoặc tiến trình có đặc quyền có ngoại lệ tương ứng.
- D04: sau khi dựng lại fixture Alice đúng trạng thái, Bob tạo, đổi tên và xóa tệp của mình thành công.

Ứng dụng có thể nêu: thư mục dùng chung như /tmp cần hạn chế xóa tệp của người khác.

## Tổng kết và chuẩn bị nội dung

Quyền tổng kết cách phối hợp quyền tệp, quyền thư mục và nhóm; setgid/umask hỗ trợ chia sẻ, sticky kiểm soát xóa/đổi tên. Các câu liên hệ thực tế có thể lược nếu lệnh chạy lâu.

Việt rà kỹ thuật tệp/nhóm và ôn vấn đáp demo 2–3. Phong rà kỹ thuật thư mục/sticky và ôn vấn đáp demo 1. Vương đối chiếu số liệu kiểm thử với bằng chứng gắn SHA. Khanh chuẩn bị máy và video theo bản cuối. Thời lượng thực tế cần bấm giờ trên máy Khanh khi nhóm luyện phối hợp.

Lệnh setup/reset và kết quả kiểm thử lịch sử xem README cùng hồ sơ từng lượt. Khi báo cáo số liệu, dùng đúng nguồn và phạm vi bằng chứng được Vương bàn giao.

## Vấn đáp: 6:00–10:00

Dành 4 phút tiếp theo trả lời câu hỏi của giảng viên. Không chạy thêm ca lỗi hoặc công cụ gửi signal để minh họa nếu không cần cho câu hỏi. Người được hỏi trả lời trực tiếp; thành viên phụ trách bổ sung ngắn khi cần.

| Chủ đề | Ý chính cần trả lời |
|---|---|
| Quyền tệp và thư mục | r/w ở tệp điều khiển nội dung. x ở thư mục cho phép duyệt đường dẫn; xóa/đổi tên thường cần w+x ở thư mục cha. |
| 0600, 0640, 0660 | Tách quyền owner/group/other. Dùng id để xác định actor, không thử bằng root rồi suy ra quyền user thường. |
| setgid và umask | setgid thư mục cho tệp mới kế thừa nhóm. umask loại bit khỏi mode chương trình yêu cầu; trong demo tạo tệp bằng 0666, umask 0002/0022 cho 0664/0644 nếu không có default ACL. |
| Sticky bit | Giới hạn xóa/đổi tên tệp của người khác, có ngoại lệ owner/đặc quyền; không tự cấm ghi nội dung. |
| PASS và reset | Denial đúng expected có thể PASS. verify chỉ xác nhận môi trường; reset phục hồi fixture, giữ log. |
| Kiểm thử W3 | Dẫn số liệu đúng candidate và phạm vi Vương bàn giao. Đối chiếu nguồn không tạo lượt VM mới; không nói đã kiểm hai máy. |

Quyền trả lời tích hợp, cách chạy và phần trình bày của mình; Vương trả lời bằng chứng/kiểm thử. Việt ôn demo 2–3, Phong ôn demo 1 theo phân công; mỗi người vẫn cần nắm phần kỹ thuật mình viết. Khanh giải thích cách vận hành máy demo khi được hỏi.
