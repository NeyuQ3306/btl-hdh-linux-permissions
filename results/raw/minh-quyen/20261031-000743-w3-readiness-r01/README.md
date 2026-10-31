# W3-Q readiness — Quyền, 31/10/2026

Nguồn thực thi: `547879598149187f46c1a93efda366c059311418`.
Người thao tác: Minh Quyền, coordinator UID1000; Ubuntu24.04.5, kernel7.0.0-38-generic, ext4 /dev/sda2.
Quyền đã xác nhận công bố nguyên gói log lên repo trong phiên ngày 31/10.

[Archive gốc](capture.tar.gz) SHA256:
`95ac70ea5aaeb705cdb7d1c45083cbdd3b2c60d193280c537d85b7bd407d233e`.
Git blob: `f5f227e48cd8576f4c4b4dc661522d57e6d0d19e`.
Archive giữ nguyên byte tệp người dùng gửi; chứa 37 file theo bốn thư mục gốc, không di chuyển hoặc sửa nội dung manifest/log/CSV.

## Kết quả đối chiếu
- 33/33 checksum nội bộ khớp: readiness10, private9, group-share9, shared-dir5.
- Hai collector được lưu/hash trước chạy; hash khớp script trong archive.
- Adopt/verify/root identity exit0; launcher all exit0; 11 hàng CSV P01–P04/G01–G03/D01–D04 PASS khớp result event, states.txt khớp state event.
- Reset1/reset2 và verify sau mỗi lượt exit0; inventory đường dẫn/type/mode/UID/GID sau hai reset giống nhau. Không suy rộng phép so sánh này thành hash toàn bộ accounts/log/filesystem.
- 28 syscall actor trong transcript có UID/GID đúng; log ghi groups/errno/state. Đây là đọc lại bằng chứng thành viên cung cấp, không phải lượt VM của người review.
- 8 bản source snapshot (4 file riêng lặp trong P/G) có Git blob khớp nguồn nền; shared-dir không kèm snapshot nguồn, metadata ghi hash scenario/run.sh. Giữ rõ giới hạn đó.
- Metadata dirty-state chỉ có thư mục bằng chứng mới, không gán thành checkout sạch ở mọi thời điểm.
- Gói chứa đường dẫn sinh tự động dưới van-viet/the-phong; đó là mặc định script, người chạy lượt này là Quyền.

## Tái kiểm
Trong thư mục hồ sơ:
```bash
sha256sum -c ARCHIVE-SHA256SUMS
python3 verify-capture.py
```
Script kiểm chỉ đọc archive (không giải nén/không sudo/không thực thi mã trong archive).
Script xác minh SHA256, 33 manifest target, CSV/result/state, nhãn exit và hai inventory; không thay kiểm hành vi đầy đủ/approval của Vương.

## Việc chưa xác nhận
Snapshot tạo/restore: chưa có xác nhận từ người thao tác.
Ba tổng duyệt có đo thời gian: chưa thực hiện; readiness không được tính là một lượt tổng duyệt.
PDF/ZIP, video dự phòng, link nộp và SHA phát hành cuối: chờ phần W3 tương ứng.
Không chạy lại VM để review gói; chưa chốt toàn tuần 3.
