# Tiêu đề dự kiến

test: bàn giao W2-W và nghiệm thu 11 ca trên nguồn tích hợp

# Mô tả PR dự thảo

Trước đây kết quả W2-W được tổng hợp từ các export D/P/G riêng, chưa xác nhận luồng launcher chung. Phần này bổ sung ma trận 11 ca, runner/adapter kiểm chứng bằng chứng và collector launcher; bảng tuần 2 ghi kết quả mới trên nguồn tích hợp `9bf372426aa0d9455bad01308d2e48f2c3cdbca6` cùng provenance của bằng chứng tái sử dụng.

VM Vương ngày 28/10/2026: launcher private 4 PASS, group-share 3 PASS, hai lượt all mỗi lượt 11/11 PASS; hai reset exit0 với snapshot sau reset giống nhau, verify đầu/cuối exit0. Tổng 29 kết quả của 11 mã ca. Coordinator thường và actor được đối chiếu UID/GID/groups, syscall errno/exit, trạng thái trước–giữa–sau, CSV và checksum. 9 source check giữ đủ 376 hash/mode; 1.143 tệp lịch sử trong phạm vi theo dõi giữ nguyên.

Sửa lỗi collector r01 bỏ archive nguồn trong snapshot nhưng giữ manifest tham chiếu nó. Capture gốc giữ nguyên; capture dẫn xuất bổ sung đúng archive đã pin và provenance, không sửa log/CSV/metadata lịch sử. Verifier không bị nới lỏng; collector r02 kiểm đủ dependency sau sao chép. Không thay mã setup/reset/launcher/scenario của các chủ phần.

Kiểm chứng đã ghi:

- 27 test helper D/P/G và 5 guard collector setup từ giai đoạn trước; 17 test collector tích hợp sau sửa đóng gói, không SKIP trong các lượt đã ghi. Fixture mutation chỉ ở RAM/thư mục tạm, không phải ca VM mới.
- Lượt tích hợp trên Ubuntu24.04.4/VirtualBox/ext4, protected_regular=2. Không có kiểm chứng VM thứ hai hoặc restore snapshot mới, không chạy lại fresh setup/adopt/mount-ancestor chỉ để tổng hợp.
- Đọc `results/summary/week-2.md`, `results/raw/dai-vuong/20261028-integrated-launcher-verification-r01/assessment.md` và `result.csv` để truy vết kết quả. Gói bằng chứng gồm capture gốc, capture dẫn xuất, recovery-provenance và checksum.

Fixture test đã chuyển sang archive D/P-G và manifest trong repo, kiểm SHA256 trước đọc; biến môi trường chỉ đổi vị trí, không bỏ pin. Checkout riêng từ main đã chạy **32 helper/guard + 19 test tích hợp, 0 SKIP**; lượt test tích hợp dùng mặc định repo, không dựa archive ở home Vương. Hai test mới kiểm missing/mismatch và override vẫn giữ pin. Không đổi mã thực thi hoặc chạy lại VM. Log nguồn/dirty-state trong `results/raw/dai-vuong/20261028-w2-branch-preparation-r01/`.

Nhờ Việt/Phong review phạm vi kiểm thử và bảng kết quả; Quyền tích hợp sau review. Main sau merge phần W2-W vẫn cần đối chiếu; chỉ kiểm tra lại phần bị ảnh hưởng nếu nguồn thay đổi. Số liệu sẵn sàng để Vương bàn giao Khanh, chưa coi việc gửi bàn giao là đã thực hiện.

# Ghi chú chuẩn bị, không đưa vào body PR

Đây là bản dự thảo ở checkout riêng, chưa đăng. Đã tạo nhánh `test/vuong-w2-automated-checks`, base main đối chiếu GitHub trùng `9bf372426aa0d9455bad01308d2e48f2c3cdbca6` (delta rỗng); cần đọc lại main nếu có thay đổi trước lúc mở PR. Chỉ lấy phần **Mô tả PR dự thảo** làm body, tiêu đề dùng dòng dưới **Tiêu đề dự kiến**. Không gộp các sửa week-1/HANDOFF/AGENTS có sẵn trong workspace gốc; phạm vi ở W2-W-FILES.md.
