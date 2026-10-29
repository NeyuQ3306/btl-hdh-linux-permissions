# Bổ sung setup tạo mới W2-Q — gói mới, không phải script r02 lịch sử

Chỉ chạy trên clone/snapshot Ubuntu24.04 cô lập, đã lưu snapshot để khôi phục.
Không chạy trên VM W1 hiện tại của Vương. Gói không có bước xóa/move sandbox,
userdel/groupdel, adopt/reset hoặc chạy scenario. Nếu sandbox, symlink hay bất kỳ
account/primary-group/team demo nào tồn tại, gói ghi NOT_RUN rồi dừng, không dọn hộ.
Chọn clone/snapshot vốn chưa có môi trường demo; nếu không có, dừng và báo reviewer.

Nguồn setup/verify và phụ thuộc là export nguyên byte tại PR21 head
9fbf3f0636ac4bc8d5f984614e78568f09339a01, 7 Git blob khớp nguồn 05127aa đã review.
SOURCE-PROVENANCE.json ghi nguồn/hash/blob từng tệp. Không thay mã của Quyền.
Collector của Vương được chuẩn bị ngày27/10, không trình bày như collector đã chạy r02.

Sau khi chép và giải nén gói vào clone cô lập, từ thư mục fresh-setup-package:

```bash
sha256sum -c SHA256SUMS
python3 capture.py --environment-label 'TEN-CLONE / SNAPSHOT / NGUON-TAO-CLONE'
```

Chạy bằng tài khoản thường có sudo; chỉ nhập mật khẩu ở Terminal khi sudo hỏi.
Gói chỉ chạy mới setup (không --adopt-w1), verify và snapshot đọc trạng thái.
Nhãn môi trường do người chạy cung cấp; không tự coi nhãn là bằng chứng Ubuntu cài mới.
Collector lưu chính source trước thực thi, argv/output/stderr/exit từng lệnh, id thường/root,
OS/kernel/VM/filesystem trước/sau, predicate vắng sandbox, getent passwd/group, bash xtrace
của setup/verify, manifest/account map và owner/group/mode thư mục. SHA/dirty của checkout
nếu có chỉ là context; nguồn export được xác định bởi provenance/source snapshot.

Đầu ra nằm trong results/<timestamp>-fresh-setup-r01. Giữ cả lượt lỗi và gửi nguyên thư mục
hoặc tar.gz cho Vương đối chiếu độc lập; nhãn PASS của collector chưa tự thay review PR.
Chỉ gói log của lượt MỚI này được dùng để bổ sung bằng chứng, không sửa log/checksum cũ.

5 kiểm tra guard cô lập đạt (không sudo hoặc /srv writes): môi trường vắng, sandbox/symlink
đã tồn tại, account/primary-group đã tồn tại, lỗi getent và nguồn bị sửa. Chưa chạy gói trên
clone VM; các test này không được tính là PASS setup VM.
