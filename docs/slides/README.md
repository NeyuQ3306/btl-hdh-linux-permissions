# Slide W3 của Minh Quyền

## Bản trình bày được chốt ngày 18/11/2026

[Tải PowerPoint: SLIDE_BTL_HDH_6_PHUT.pptx](SLIDE_BTL_HDH_6_PHUT.pptx)

Minh Quyền đã xác nhận hoàn thành slide và yêu cầu cập nhật repo, merge PR #31, ghi SHA, không chờ Vương xác nhận thêm. Đây là quyết định riêng cho lần bàn giao này, không sửa quy tắc review chung.

- 7 slide chính cho **6 phút trình bày và demo**, 2 slide phụ lục phục vụ **4 phút vấn đáp**.
- Vương trình bày phần mở đầu, lệnh dùng chung và demo 1; Quyền trình bày demo 2–3 và tổng kết.
- Khanh thao tác trên máy/VM của Khanh. Mỗi demo: lý thuyết trên slide → chuyển Terminal chạy lệnh → chờ output → người nói giải thích → quay lại slide demo tiếp theo.
- Ghi chú Notes trong PowerPoint có lời nói, mốc thời gian và điểm phối hợp với Khanh.
- Không có hạng mục DOCX hoặc yêu cầu kiểm máy thứ hai, ba lượt tổng duyệt, kiểm VM dự phòng/restore.

| Slide | Người nói | Nội dung |
|---|---|---|
| 1 | Vương | Tiêu đề đề tài và thành viên |
| 2 | Vương | Nội dung đề tài, ba chức năng |
| 3 | Vương | Kiến thức và lệnh dùng chung |
| 4 | Vương | Tệp riêng tư, rồi Terminal chạy private và giải thích P01–P04 |
| 5 | Quyền | Chia sẻ nhóm, rồi Terminal chạy group-share và giải thích G01–G03 |
| 6 | Quyền | Quyền thư mục/sticky, rồi Terminal chạy shared-dir và giải thích D01–D04 |
| 7 | Quyền | Tổng kết và cảm ơn |
| 8–9 | Theo câu hỏi | Phụ lục kiến thức và vận hành, dùng khi vấn đáp |

## Phiên bản và nguồn

- Bản slide: `W3-20261118-r01`.
- SHA256 PPTX: `0b9c7bce5da2a2a91c5ad0860ba78c507e007eb091f6e32700b5f3c50af771c2`.
- Candidate code đã kiểm: `2d8a6e7b27c13ebca79266b730fd53e378a14763`. Code scripts/demos trong PR #31 được đối chiếu byte/mode, không đổi so với candidate.
- SHA bàn giao cho Khanh: SHA commit squash merge [PR #31](https://github.com/NeyuQ3306/btl-hdh-linux-permissions/pull/31), được ghi trong mô tả PR sau merge. Không dùng SHA head trước merge thay thế.
- Các PDF/ZIP/ảnh slide có sẵn trước lần cập nhật này là tài liệu lịch sử, không phải bản xuất tương ứng với PPTX mới.

Xem [kịch bản](../demo-script.md), [bàn giao Khanh](../plan/w3-quyen-handoff.md) và [checklist](../release.md). Chốt slide không tự xác nhận VM Khanh hoặc video đã hoàn tất.
