# Lượt chạy dừng trước scenario

Giữ nguyên terminal.log, replay.sh, metadata, replay-exit và result.csv gốc.

- W1-Q đã tạo account/group/sandbox trên VM Vương.
- Verifier nền trả `environment_verify_exit=0`.
- `sudo -l -U hdperm_alice` in thông báo account không được dùng sudo,
  nhưng trên VM này trả exit 0. Bản replay cũ giả định denial luôn trả khác 0,
  nên dừng với `replay_exit=2` dù thông báo chính sách phù hợp yêu cầu.
- Đây là lỗi điều kiện kiểm tra trong replay của Vương, không phải bằng chứng
  account Alice được cấp sudo và không phải lỗi scenario của Việt/Phong.
- Transcript chưa có marker `===== P01 =====`; chưa chạy P/G/D. Cả 11 ca NOT_RUN.
- states.txt chưa có snapshot vì replay dừng trước snapshot ENVIRONMENT.

Bản sửa kiểm tra toàn bộ thông báo denial đúng tên account, chấp nhận rc 0/1,
vẫn từ chối thông báo cấp quyền, lỗi sudo hoặc kết quả mơ hồ. Có kiểm thử hồi quy.
Dùng `replay_handoffs.py --existing-env` cho lượt mới: không tạo lại user/group,
verifier phải xác nhận manifest/UID/GID/mode và mọi fixture phải chưa tồn tại.
Không xóa account/sandbox để chạy lại; không ghi đè bằng chứng lượt này.
