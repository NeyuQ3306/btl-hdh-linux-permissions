# Checklist bàn giao W3

Phạm vi hiện hành theo quyết định Minh Quyền ngày 14/11/2026: **6 phút trình bày + 4 phút vấn đáp**. Quyền làm slide; Vương và Quyền trình bày; **Khanh thao tác trên máy/VM của Khanh**. Không yêu cầu DOCX, kiểm máy thứ hai, ba lượt tổng duyệt hay kiểm VM dự phòng/restore.

## Những phần đã có hồ sơ

- Candidate kiểm thử: `2d8a6e7b27c13ebca79266b730fd53e378a14763`.
- [Vương bàn giao bằng chứng và 25/25 launcher](https://github.com/NeyuQ3306/btl-hdh-linux-permissions/pull/31#issuecomment-6789348059).
- [Phong approve phần D](https://github.com/NeyuQ3306/btl-hdh-linux-permissions/pull/31#pullrequestreview-5855109300).
- [Review P/G theo ủy nhiệm Quyền](https://github.com/NeyuQ3306/btl-hdh-linux-permissions/pull/31#pullrequestreview-5867851872), không phải chữ ký Việt.
- Số liệu VM dẫn theo hồ sơ Vương. Giữ giới hạn OBSERVED_SCOPED/NOT_VERIFIED/NOT_RUN trong báo cáo lịch sử; không nâng thành kiểm đầy đủ mọi ca.

## Cần hoàn tất trước nộp

- [ ] Vương xác nhận bản tích hợp mới nhất, không còn nhận xét chặn merge.
- [ ] Quyền squash merge PR #31 và ghi SHA main thực tế vào [bàn giao](plan/w3-quyen-handoff.md).
- [ ] Đối chiếu scripts/demos bản tích hợp với candidate đã kiểm; nếu đổi hành vi, Vương kiểm lại phần bị ảnh hưởng.
- [ ] Quyền bàn giao bản xuất slide theo kịch bản 6 phút, thống nhất với Vương; ghi SHA và phiên bản slide.
- [ ] Việt/Phong rà bản xuất slide theo phần, xử lý góp ý D03 và setgid/umask.
- [ ] Khanh dùng đúng SHA trên máy demo của mình, biết lệnh và điểm giữ output. Không yêu cầu dựng máy thứ hai.
- [ ] Khanh gửi video theo SHA cuối và link có quyền truy cập; Quyền/Vương đối chiếu nội dung.
- [ ] Cả nhóm chuẩn bị 4 phút vấn đáp theo [kịch bản](demo-script.md) và [Q&A](qa.md).

Không đánh dấu các ô dựa trên dự kiến hoặc suy từ kết quả phiên bản cũ. Tập phối hợp và bấm giờ trên máy Khanh khi cần; không đặt số lượt bắt buộc.
