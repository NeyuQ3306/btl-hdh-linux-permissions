# Review bổ sung PR21 — 27/10/2026

Kết luận: COMMENT tại head 9fbf3f0636ac4bc8d5f984614e78568f09339a01, chưa APPROVE.
Review: https://github.com/NeyuQ3306/btl-hdh-linux-permissions/pull/21#pullrequestreview-5667745098
PR vẫn Open/Draft, chưa merge. Đã kiểm tra lại head ngay trước đăng review.

## Phần đã xác minh

Delta từ df0099e58e01c55998c04b26d249b24551ee784e đúng 2 tệp:
.gitattributes và docs/plan/w2-q-setup-clone-provenance.md. Không đổi mã/test/raw.
Tải nguyên byte bằng GitHub Contents API base64, kiểm 14 Git blob: 7 tệp
bổ sung/raw và 7 nguồn. Nguồn thực thi tại head hiện tại khớp 7 blob đã review
ở 05127aa; không chạy lại kiểm thử adopt/helper/reset/launcher hoặc guard cũ.

Gói r02: source/results/raw/minh-quyen/20261026-003640-w2-fresh-demo-clone-r02/.
4/4 SHA256SUMS khớp; result.txt khớp các nhãn raw setup-test.log.
Nguồn chạy05127aa; b8a37a6 là commit đóng gói, không gọi là commit đã chạy.
Metadata ghi Ubuntu24.04.5/kernel7.0.0-38/VirtualBox và dirty hai thư mục evidence.
Phạm vi là Full Clone đã dọn riêng demo, không phải Ubuntu cài mới.

Tài liệu mới giải thích test ! -e, test ! -L dưới set-e, getent capture rc,
run_check bảo toàn rc và setup không --adopt-w1. Khối lệnh chép từ hội thoại,
không phải script/hash/xtrace ghi cùng lượt; không thực thi khối cleanup trong tài liệu.

.gitattributes kiểm trong Git repo tạm: CSV CRLF giữ nguyên byte trong index,
raw text/eol đều unset; script vẫn text/eol=lf. Không sửa Git index của repo chính.

## Đầu vào còn thiếu

Tài liệu dòng67–70 thừa nhận thiếu argv/xtrace và id/findmnt trong cùng gói r02.
Prompt người dùng hoặc findmnt tại thời điểm khác không thay metadata cùng lượt.
Không có bản ghi máy đủ nối chính xác toàn bộ khối lệnh, filesystem và coordinator/root
context với lượt r02. Vì vậy chưa đủ nghiệm thu nhánh setup tạo mới; không biến
thiếu bằng chứng thành lỗi hành vi code hoặc sửa nhãn/checksum lịch sử.

Đã đăng yêu cầu Quyền cung cấp bản ghi gốc còn lưu, hoặc đúng một lượt setup mới
trên clone/snapshot cô lập có capture argv/cwd/output/stderr/exit/source/state/id/fs.
Không xóa account/sandbox VM W1, không chạy lại các ca đã đạt.

## Gói đã chuẩn bị

w2-q-fresh-setup-9fbf3f0.tar.gz chứa collector mới của Vương và export source giữ nguyên
của Quyền. README ghi rõ đây là gói mới, không phải collector r02 lịch sử.
Guard từ chối sandbox/symlink/account/primary-group/team đã tồn tại hoặc getent lỗi.
Không có cleanup/userdel/groupdel/adopt/reset/scenario. Chỉ khi đầu vào vắng hợp lệ
mới setup/verify, thu source trước chạy, argv/output/exit, xtrace, id/VM/fs và state.
5 test guard cô lập đạt, Python compile và git diff --check đạt; không sudo hoặc sửa /srv.
Chưa thực thi gói trên clone VM, không ghi PASS setup từ các test helper.

Phiên hiện tại chạy trong VM Vương đã có demo; không thấy CLI quản lý hypervisor
VBoxManage/virsh/vmrun hoặc cấu hình SSH chỉ đến clone sạch. Đã hỏi Vương về clone;
Vương trả lời không biết. Chưa có đường truy cập clone sạch được xác nhận, nên dừng
phần thực thi phụ thuộc và chờ Quyền bổ sung bằng chứng. Không suy ra clone không tồn tại.

P/G phần1 đã đạt ở export riêng chỉ là thông tin phụ thuộc; không dùng thay bằng chứng
setup hoặc nghiệm thu launcher all/nguồn tích hợp. Không thực hiện phần3–4.
