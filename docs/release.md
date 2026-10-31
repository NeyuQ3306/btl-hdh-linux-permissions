# Checklist gói nộp — Quyền và Khanh

Phiên bản nền W3: `547879598149187f46c1a93efda366c059311418`. [Phân việc Quyền](plan/w3-quyen-release.md) · [Thao tác demo](demo-operations.md).
SHA bản nộp cuối: **chưa chốt**. Không dùng baseline làm bằng chứng đã hoàn tất tổng duyệt/bản xuất.

## Đã có ở nền W2
- [x] W2 chốt qua #28 sau Vương approve; các phần Q/V/P/W/K đã tích hợp.
- [x] Có bằng chứng 11 mã ca, launcher và reset lặp; nguồn VM và nguồn đối chiếu giữ riêng.
- [x] Phạm vi nghiệm thu một VM; yêu cầu VM thứ hai đã bỏ qua #27.

## Phải hoàn tất trước phát hành
| Chủ việc | Điều kiện | Trạng thái/bằng chứng cần điền |
|---|---|---|
| Quyền | Checkout/SHA nền đúng; môi trường/launcher/reset theo runbook | Readiness 31/10 đã có log adopt/verify/all/reset lặp; chờ Vương review |
| Quyền | Snapshot VM dự phòng, ghi tên/ngày/SHA; log mới lưu ngoài trước restore | Chưa xác nhận |
| Vương | Đối chiếu mã cuối; regression phần bị ảnh hưởng nếu đổi mã; final.md | Chưa bàn giao W3 |
| Khanh + Việt/Phong | Báo cáo/slide đúng phiên bản, tài khoản, số liệu và kỹ thuật | Hoàn thiện bản cuối |
| Khanh | Đối chiếu PNG/PDF/ZIP, mở offline, không cắt/mất nội dung | Chưa xác minh độc lập |
| Cả nhóm + Vương ghi | Ba tổng duyệt <=10 phút, mục tiêu 9 phút; ghi lỗi/reset | 0/3 lượt được ghi W3 |
| Khanh + Quyền | Video dự phòng/snapshot ngoài repo; link đúng quyền truy cập | Chưa kiểm |
| Quyền + Khanh | SHA cuối, danh mục file nộp, không thiếu tệp, không dữ liệu nhạy cảm | Chưa chốt |
| Cả nhóm | Xác nhận sẵn sàng theo phần phụ trách | Chưa tổng hợp |

Quyền ghi SHA cuối sau tích hợp tài liệu được review; nếu có thay đổi hành vi, Vương kiểm lại ca ảnh hưởng trước nghiệm thu. Không tự sửa raw hoặc gán PASS cũ cho SHA mới.
Video/VM để ngoài repo; ghi đường dẫn/link đã kiểm và quyền mở thực tế trong biên bản cuối.
Sau khi W3 hoàn thiện, tổng hợp file ôn chung và ôn vấn đáp; Q&A được gom dần, chưa đánh dấu cả nhóm đã ôn.

Bằng chứng readiness Quyền: [hồ sơ r01](../results/raw/minh-quyen/20261031-000743-w3-readiness-r01/README.md). Readiness không thay ba lượt tổng duyệt hoặc xác nhận snapshot.
