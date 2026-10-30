# Biên bản chốt tuần 2 — 30/10/2026

Trưởng nhóm: Minh Quyền. Quyết định: chốt W2 theo yêu cầu trực tiếp trong phiên sau khi đủ điều kiện tích hợp #23.
Nguồn tích hợp cuối: 6ee91cf1569e4c248f9b18e2e9d0982b02e6552b. Đây là mốc chức năng/tài liệu trước commit biên bản.

## Kết quả từng thành viên
| Người | Hoàn thành |
|---|---|
| Quyền | Setup/adopt/verify/reset/launcher/helper, sửa hai P2 mount/ancestor, bằng chứng fresh setup, review/tích hợp và kế hoạch |
| Việt | P01–P04/G01–G03, bằng chứng và checksum, review W2-W/P-G và tài liệu P/G |
| Phong | D01–D04, sửa protected_regular, review W2-W/D và tài liệu/slide D |
| Vương | Runner/collector/verifier, ma trận, 11 ca tích hợp, reset lặp, đối chiếu nguồn/bằng chứng sau merge |
| Khanh | Báo cáo nháp W2, 11 ảnh slide kèm PDF/ZIP, kịch bản và Q&A đã được review theo phần |

## Nguồn và review
- #21 Quyền: Vương approve 75e1edc; merge 5bdb03e.
- #20 Phong: Vương approve d938e82; merge 7a668f3.
- #22 Việt: Quyền approve 93c0865; merge 9bf3724.
- #24 Vương: Việt/Phong approve c99c800; merge 3f7b877, bảo toàn runner/raw sau đồng bộ.
- #25 điều phối: Vương approve 2613719; merge 7d392aa.
- #27 bỏ VM thứ hai: Vương approve 7ad8ea9; merge 0137ae2 theo quyết định Quyền.
- #26 audit: Việt/Phong approve 5173f71 kèm yêu cầu đồng bộ phạm vi; merge 3852f78 sau sửa ba câu.
- #23 Khanh: Việt approve P/G 1c7dd04; Phong approve D/chung 2d2089d. Delta chữ sau approval Việt sửa đúng góp ý và biên tập. Đồng bộ main giữ nguyên 17 blob tài liệu/slide; hai CI trên head tích hợp đạt; squash merge 6ee91cf1569e4c248f9b18e2e9d0982b02e6552b.

## Phạm vi bằng chứng
Vương thực thi ngày 28/10 trên 9bf3724: private 4 PASS, group-share 3 PASS, all-r01 11 PASS, all-r02 11 PASS. Tổng 29 kết quả của 11 mã ca. Reset hai lượt exit0 với baseline giống nhau, verify đầu/cuối exit0.
Nguồn: results/raw/dai-vuong/20261028-integrated-launcher-verification-r01/; xem assessment.md, verified-results.json và results/summary/week-2.md.
Đối chiếu cuối phiên: đủ 31/31 scripts/demos blob/mode khớp nguồn VM; tree squash #23 khớp tree đã chuẩn bị. Không gọi đó là thực thi VM mới trên SHA sau merge.
Fresh setup clone Quyền giữ nguồn và giới hạn riêng tại results/raw/minh-quyen/20261028-131444-498692-fresh-setup-r01/.
Gói Test.zip Khanh: xem [archive gốc, SHA256 và cách đối chiếu](../../results/raw/minh-quyen/20261030-khanh-test-review-r01/README.md). Kiểm chỉ đọc ghi nhận 23/23 checksum khớp, 11 hàng PASS của ba scenario nhất quán với log/state tại nguồn 3f7b877; đây không phải lượt VM mới của người review và không thay nghiệm thu launcher/reset của Vương.

## Giới hạn và việc chuyển tuần 3
- Nghiệm thu một VM Vương; bỏ tiêu chí máy thứ hai không tạo kết quả chạy trên hai máy.
- Slide đã review theo PNG. Chưa kiểm chứng độc lập PDF/ZIP/Canva đồng nhất với ảnh; kiểm bản xuất trước phát hành.
- W2 chốt mức triển khai, kiểm thử và tài liệu nháp. Không phải phát hành bản nộp cuối.
- Tuần 3: hoàn thiện báo cáo/slide/gói nộp, kiểm bản xuất, tổng duyệt ít nhất ba lượt không quá 10 phút; 9 phút là mục tiêu chưa đo. Tổng hợp file ôn chung và vấn đáp sau khi hoàn thiện tuần 3 theo quyết định Quyền.
- Không sửa log/checksum/nguồn ghim lịch sử và không phát sinh PASS mới cho sửa tài liệu.

Biên bản thuộc phần Quyền, cần Vương review nội dung theo CONTRIBUTING; ghi quyết định chốt của trưởng nhóm, không tự ghi approval thay Vương.
