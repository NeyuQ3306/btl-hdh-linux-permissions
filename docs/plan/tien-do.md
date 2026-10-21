# Tiến độ đề tài phân quyền Linux
Cập nhật 19/10/2026. Nguồn: nội dung nhánh feat/quyen-w1-env và bằng chứng VM đã push.
Không suy ra tiến độ thực tế của thành viên từ việc chưa có file trên nhánh này.

| Mã | Chủ phần | Kết quả hiện có | Việc tiếp |
|---|---|---|---|
| W1-Q | Minh Quyền | Đặc tả, hướng dẫn, verifier và 5 file bằng chứng VM đạt | Vương review; Việt/Phong xác nhận account/path |
| W1-V | Văn Việt | Có phạm vi và thư mục được phân công | Nộp manual private/group-share, giải thích và log P01–P04/G01–G03 |
| W1-P | Thế Phong | Có phạm vi và thư mục được phân công | Nộp manual shared-dir, giải thích và log D01–D04 |
| W1-W | Đại Vương | Có ma trận 11 ca và quy ước bằng chứng | Review W1-Q; kiểm thử độc lập khi nhận manual |
| W1-K | Thế Khanh | Có khung báo cáo, kịch bản và Q&A | Bổ sung lý thuyết; dùng môi trường thật và kết quả đã review |

## Môi trường đã xác minh
Run: results/raw/minh-quyen/20261019-194935-environment-r01/.
Code chạy: 4815ffe; commit bằng chứng: 5780600.
Ubuntu 24.04.5 LTS; kernel 7.0.0-38-generic; ext4 /dev/sda2.
Verifier exit 0. Alice/Bob trong team; Outside ngoài team;
ba account khóa mật khẩu, nologin, không được chạy sudo.
Sandbox và private/project/shared đúng mode nền.

## Nghiệm thu
- Môi trường: đạt kiểm tra VM, chờ review độc lập.
- Scenario P/G/D: chưa có kết quả nghiệm thu trên nhánh này.
- Tuần 1 cả nhóm: chưa chốt; hạn 23/10.
- Tuần 2/3: kế hoạch trong phan-cong-3-tuan.md, chưa ghi hoàn thành.

## Tích hợp và lịch sử
PR #8 đưa bộ khung đề tài mới vào main, đang chờ review.
PR #9 bổ sung W1-Q, bằng chứng VM và tài liệu tiến độ; hiện base là nhánh PR #8.
Sau khi #8 merge, đổi base #9 về main và kiểm tra diff trước merge.
Quy tắc hiện hành cần Vương review phần của Quyền.
PR cgroups #2–#7 đã đóng ngày 19/10; giữ nhánh/commit để tham khảo.
