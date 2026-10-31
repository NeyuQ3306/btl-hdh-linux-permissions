# W3-Q — Chốt phiên bản nền và bàn giao phần Quyền

Ngày chuẩn bị: 30/10/2026. Reviewer: Đại Vương. Tuần 3: 31/10–06/11.
Nguồn nền đã chốt W2: `547879598149187f46c1a93efda366c059311418`. CI main tại mốc này đạt.
Đây là phiên bản nền để ổn định chức năng, chưa phải bản phát hành/nộp cuối.

## Phạm vi đã chuẩn bị
- [Manifest mã thực thi](w3-functional-baseline.json): ghim đủ 31 file scripts/demos theo Git blob và mode.
- [Hướng dẫn chuẩn bị và chạy demo](../demo-operations.md): checkout riêng đúng SHA, kiểm môi trường, lệnh chạy và xử lý lỗi.
- [Checklist gói nộp](../release.md): phân người xác nhận, bỏ yêu cầu VM thứ hai và tách bước thực tế chưa làm.
- README dẫn vào phần W3; không đổi mã chức năng/raw/checksum lịch sử.

Giữ account/group/path và CLI hiện có. Chỉ sửa lỗi chặn demo hoặc sai nội dung kỹ thuật; mỗi sửa đổi có PR/reviewer, Vương đánh giá ảnh hưởng và kiểm lại đúng ca bị ảnh hưởng.
Nếu đổi mã sau baseline, lập SHA/manifest mới và ghi bằng chứng tương ứng; không gán PASS cũ cho nguồn mới.
Các PR tài liệu có thể tiến hành song song; commit nộp cuối phải chứa đủ tài liệu đã duyệt và được ghi riêng trong release checklist.

## Bằng chứng được kế thừa
- W2 tích hợp: nguồn VM 9bf3724, 29 kết quả của 11 mã ca, hai lượt all 11/11 PASS, reset lặp và verify đầu/cuối đạt.
- Audit #26 và closure #28 đối chiếu bảo toàn nguồn; không thực thi VM mới ở SHA sau merge.
- Snapshot nguồn/tài khoản và giới hạn từng lượt giữ nguyên. Một VM là phạm vi nghiệm thu; VM thứ hai đã bỏ theo #27.
- #23 được review theo PNG. PDF/ZIP chưa được xác nhận đồng nhất với ảnh; Khanh kiểm bản xuất và Việt/Phong xác nhận nội dung trước phát hành.

## Việc Quyền còn phải thực hiện trên máy thật
- [x] Chuẩn bị checkout nền và chạy readiness ngày 31/10: adopt/verify/all/reset hai lượt đạt theo hồ sơ; chờ Vương review bằng chứng.
  Hồ sơ: [readiness r01](../../results/raw/minh-quyen/20261031-000743-w3-readiness-r01/README.md).
- [ ] Tạo snapshot VM và ghi đúng tên/thời điểm/SHA; thử mở bộ lệnh dự phòng.
- [ ] Chạy phần thao tác trong ba lượt tổng duyệt cùng nhóm; mỗi lượt <=10 phút, mục tiêu 9 phút.
- [ ] Nhận xác nhận regression của Vương và tài liệu cuối của Khanh/Việt/Phong.
- [ ] Điền SHA bản nộp cuối, kiểm quyền mở link/video/gói nộp; ghi biên bản cuối ngày 06/11.

Chỉ mục readiness có bằng chứng người dùng cung cấp; các ô còn trống chưa được xác nhận. Trợ lý không thực thi VM. Trợ lý chuẩn bị tài liệu và tích hợp sau review.
Sau khi nội dung W3 hoàn thiện, tổng hợp một file ôn chung cho nhóm và ôn vấn đáp theo yêu cầu Quyền.

## Lịch bàn giao
31/10–02/11: Quyền chuẩn bị máy/bản nền; Khanh hoàn thiện tài liệu; Việt/Phong review; Vương regression theo ảnh hưởng.
03–05/11: ba lượt tổng duyệt, ghi thời lượng/lỗi, quay video và thử dự phòng.
06/11: Quyền/Khanh kiểm gói nộp và chốt SHA cuối; cả nhóm xác nhận sẵn sàng.
