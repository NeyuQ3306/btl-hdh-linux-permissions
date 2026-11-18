# Checklist bàn giao W3

Phạm vi hiện hành theo quyết định Minh Quyền ngày 14/11/2026: **6 phút trình bày + 4 phút vấn đáp**. Quyền làm slide; Vương và Quyền trình bày; **Khanh thao tác trên máy/VM của Khanh**. Không yêu cầu DOCX, kiểm máy thứ hai, ba lượt tổng duyệt hay kiểm VM dự phòng/restore.

## Những phần đã có hồ sơ

- Candidate kiểm thử: `2d8a6e7b27c13ebca79266b730fd53e378a14763`.
- [Vương bàn giao bằng chứng và 25/25 launcher](https://github.com/NeyuQ3306/btl-hdh-linux-permissions/pull/31#issuecomment-6789348059).
- [Phong approve phần D](https://github.com/NeyuQ3306/btl-hdh-linux-permissions/pull/31#pullrequestreview-5855109300).
- [Review P/G theo ủy nhiệm Quyền](https://github.com/NeyuQ3306/btl-hdh-linux-permissions/pull/31#pullrequestreview-5867851872), không phải chữ ký Việt.
- Số liệu VM dẫn theo hồ sơ Vương. Giữ giới hạn OBSERVED_SCOPED/NOT_VERIFIED/NOT_RUN trong báo cáo lịch sử; không nâng thành kiểm đầy đủ mọi ca.

## Cần hoàn tất trước nộp

- [x] Quyền chỉ định cập nhật và merge ngày 18/11/2026, không chờ Vương xác nhận thêm cho lần này.
- Merge và SHA: xem trạng thái [PR #31](https://github.com/NeyuQ3306/btl-hdh-linux-permissions/pull/31). SHA commit squash merge được ghi trong mô tả PR ngay sau khi merge để Khanh lấy đúng nguồn.
- [x] Đối chiếu byte/mode scripts/demos với candidate đã kiểm: không đổi. Kết quả đối chiếu không tạo lượt VM mới.
- [x] Quyền xác nhận [slide W3-20261118-r01](slides/SLIDE_BTL_HDH_6_PHUT.pptx) hoàn tất: 7 slide chính, 2 phụ lục, 6+4 phút.
- [x] Góp ý kỹ thuật D03 và setgid/umask đã phản ánh trong nội dung/Notes. Việc chấp nhận bản slide lần này do Quyền xác nhận, không gán là chữ ký Việt/Phong.
- [ ] Khanh dùng đúng SHA trên máy demo của mình, biết lệnh và điểm giữ output. Không yêu cầu dựng máy thứ hai.
- [ ] Khanh gửi video theo SHA cuối và link có quyền truy cập; Quyền/Vương đối chiếu nội dung.
- [ ] Cả nhóm chuẩn bị 4 phút vấn đáp theo [kịch bản](demo-script.md) và [Q&A](qa.md).

Không đánh dấu các ô dựa trên dự kiến hoặc suy từ kết quả phiên bản cũ. Tập phối hợp và bấm giờ trên máy Khanh khi cần; không đặt số lượt bắt buộc.
