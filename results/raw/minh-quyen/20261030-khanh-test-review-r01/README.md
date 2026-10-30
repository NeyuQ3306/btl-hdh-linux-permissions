# Đối chiếu gói Test.zip do Quyền nhận từ Khanh

Nguồn: tệp Test.zip đính kèm trong phiên ngày 29/10/2026; công bố nguyên byte tại [Test.zip](Test.zip).
SHA256: `260cc21b80c17c6aa2f58633e8873ca310c20383e56135297001ef6d8a5ae1af`.
Git blob của archive: `41299839a7f676baabfd7f240568cb26c528669d`; kích thước 44.461 byte.
Người chạy được Quyền xác định là Khanh; metadata ghi coordinator k01em UID1000, Ubuntu24.04.5/VirtualBox/ext4.
Đây là bằng chứng do thành viên cung cấp, không phải lượt chạy của người review.

Tệp [verify.py](verify.py) kiểm chỉ đọc archive, 23 SHA256 nội bộ, 11 hàng CSV so với result event và states.txt so với state event. Chạy:
```bash
python3 verify.py
```
Không giải nén ra filesystem, không sudo hoặc thực thi mã scenario trong archive.

Kết quả đối chiếu ngày 30/10:
- 20261029-081549-605559-private-auto-r01: 4 hàng PASS P01–P04.
- 20261029-081554-646918-group-share-auto-r01: 3 hàng PASS G01–G03.
- 20261029-081558-710997-shared-dir-auto-r01: 4 hàng PASS D01–D04.
- 23/23 checksum nội bộ khớp. CSV/status/actual/exit khớp result events, snapshot khớp log.
- Metadata cả ba lượt ghi nguồn 3f7b877; private sạch, các lượt sau thêm thư mục log chưa track.
- Log có actor và JSON errno/state; bằng chứng gốc giữ nguyên trong archive, kể cả CSV CRLF.

Giới hạn: nhãn PASS trong archive là kết quả script cung cấp; kiểm ở đây đối chiếu tính nhất quán, không chạy VM lại hay thay approval Việt/Phong. Gói này không có capture launcher all, reset lặp hoặc fresh setup; không dùng thay nghiệm thu tích hợp Vương.
Đường dẫn tự sinh dưới van-viet trong metadata chỉ là mặc định script, không gán người chạy thành Việt.
Đây là hồ sơ review bổ sung của Quyền, không sửa raw của Khanh/Việt/Phong. Bằng chứng cũ của Vương giữ nguyên.
