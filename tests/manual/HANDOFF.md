# Bàn giao W1-W — Đại Vương

## Kết quả chuyển review

**11 PASS / 0 FAIL / 0 NOT_RUN** ở lượt hoàn chỉnh trên VM Vương ngày 21/10/2026,
bắt đầu 23:16:10 (+07:00). Đã đối chiếu actor, exit code, owner/group/mode,
nội dung/SHA-256 và trạng thái tệp trong transcript cùng 41 snapshot.

- [Bảng tuần 1](../../results/summary/week-1.md).
- [CSV kết quả](../../results/raw/dai-vuong/20261021-231610-manual-r01/result.csv).
- [Log lệnh](../../results/raw/dai-vuong/20261021-231610-manual-r01/terminal.log),
  [metadata](../../results/raw/dai-vuong/20261021-231610-manual-r01/metadata.txt),
  [states](../../results/raw/dai-vuong/20261021-231610-manual-r01/states.txt),
  [chi tiết đối chiếu](../../results/raw/dai-vuong/20261021-231610-manual-r01/review.json).
- [Lượt lỗi helper 23:11 đã giữ](../../results/raw/dai-vuong/20261021-231133-manual-r01/reviewer-notes.md):
  setup/verifier đạt nhưng dừng trước P01; 11 NOT_RUN. Đã sửa kiểm tra sudo policy
  và kiểm thử hồi quy, không ghi lỗi helper thành lỗi scenario của Việt/Phong.

## Phiên bản và giới hạn bằng chứng

| Nội dung | SHA thực sự tham chiếu lúc chạy |
|---|---|
| W1-Q/main | `2d91c396c0ab66223d7beb37845cacc458e89130` |
| Phong PR #11 | `79c33095b4e608f51cbd40ff6cab3d97b1606d2d` |
| Việt PR #12 | `4a56506272227d3475416d0d8248981f411f9657` |
| HEAD local | `4d916432bc58f948e1053be40fbcf0246cee3ebd`, **dirty** |

Bản đóng gói 2eceba3 được đồng bộ với main 2d91c39; nhánh bàn giao ngày 22/10 đã tích hợp
main 4024f88 bằng merge commit b8ac579. Đây là đồng bộ mã, không phải lượt chạy VM mới. Không ghi ngược SHA đóng gói
thành commit sạch đã chạy: metadata, replay.sh, execution-source và các hash vẫn giữ
đúng nguồn thực nghiệm. Snapshot nguồn bàn giao trong handoffs/ là bản sao chỉ để
truy vết/replay lịch sử; giữ nguyên byte và hash, không thay thế manual hiện tại trên main.
PR #8/#9/#11/#12 đã merge. Kết quả 11 PASS vẫn chỉ thuộc các nguồn ghim nêu trên;
main có sửa guard group-share e132601 sau lượt chạy này. Nếu cần nghiệm thu nguồn mới,
phải đối chiếu thay đổi và chạy lại phần bị ảnh hưởng, lưu run mới.

## Người nhận và phần cần xác nhận

| Người nhận | Nội dung cần review/sử dụng | Còn thiếu |
|---|---|---|
| Việt | P01–P04, G01–G03; denial/hash, group kế thừa, umask 0002/0022; lệnh kiểm thử | Đã xác nhận bằng chứng P/G; còn review mã helper chung/P-G, không dùng PASS của lượt tự chạy thay kết quả Vương |
| Phong | D01–D04; fixture tồn tại trước xóa, khôi phục D03, tên/hash sau denial, stat owner Bob giữa D04 | Đã xác nhận bằng chứng D và review bổ sung helper phần D ở 2eceba3; chưa phát hiện điểm chặn trong phạm vi đó |
| Khanh | Bảng tuần 1, CSV, OS/kernel/VM, log và snapshot đọc được để đưa báo cáo/slide | Chốt nguồn với reviewer; ghi đúng SHA/dirty-state và giới hạn đã nêu |
| Quyền | Phạm vi PR, main đã đồng bộ, bằng chứng và xác nhận reviewer | Chỉ tích hợp sau khi Việt hoàn tất review helper P/G, xử lý nhận xét và CI đạt theo CONTRIBUTING |

PR đã **Ready for review**; chưa đủ review để tích hợp vì Việt chưa kết luận mã helper P/G.
Không thiếu ca chạy trong lượt hoàn chỉnh; chưa kết luận tuần 1 toàn nhóm hoặc báo cáo/slide đã chốt.

## Kiểm tra gói bàn giao

- Kiểm thử helper và hồi quy sudo policy: 14 kiểm thử, không tạo user hoặc chạy scenario.
- Kiểm tra cú pháp Python/Bash trong phạm vi CI, liên kết nội bộ và phạm vi diff.
- Kiểm tra CSV/snapshot/hash nguồn; các SHA256SUMS được xác minh cho cả 3 run.
- Đồng bộ main lần này không sửa helper hoặc nguồn ghim đã chạy; guard mới của Việt
  chưa được chạy lại trong bộ 11 PASS. Không dùng kiểm thử helper thay cho kiểm thử VM của nguồn mới.
- Thuộc tính Git trong thư mục bằng chứng/snapshot chỉ tắt chuẩn hóa newline tại đó,
  để CRLF trong CSV/log giữ đúng byte đã ghi và không làm sai checksum/blob SHA khi checkout.

## Review đã nhận và việc còn lại — 22/10/2026

- [Việt xác nhận bằng chứng P/G](https://github.com/NeyuQ3306/btl-hdh-linux-permissions/pull/13#pullrequestreview-5614417983): không có điểm chặn trong 7 ca, chưa kết luận toàn bộ helper.
- [Phong xác nhận bằng chứng D](https://github.com/NeyuQ3306/btl-hdh-linux-permissions/pull/13#pullrequestreview-5603371937): khớp D01–D04, giữ giới hạn nguồn/dirty-state.
- [Phong review bổ sung mã helper phần D](https://github.com/NeyuQ3306/btl-hdh-linux-permissions/pull/13#pullrequestreview-5615338630): 14 kiểm thử helper đạt; không phát hiện điểm chặn trong phạm vi D. Ghi chú trạng thái draft đã được xử lý trong tài liệu bàn giao hiện tại.
- Việt cần đọc evidence.py, fixtures.py, peer_state.py, replay_handoffs.py và các kiểm thử liên quan P/G; nêu kết luận và phạm vi trên PR #13. Không có nhận xét helper P/G cần sửa được ghi nhận tại thời điểm bàn giao.
- Sau review, Vương xử lý lỗi nếu có; Quyền kiểm tra head/CI và tích hợp theo CONTRIBUTING. Ready không đồng nghĩa được duyệt merge.

## Đối chiếu main tích hợp

Đối chiếu tree với nền chung 2d91c39: main 4024f88 thay 26 tệp scenario/lý thuyết/log của Việt/Phong;
PR W1-W thay 139 tệp trong phạm vi tests/manual, results/raw/dai-vuong, results/summary/week-1.md
và docs/evidence-format.md. Không có đường dẫn thay đổi giao nhau; merge giữ nguyên blob hai bên.
Hai tệp tài liệu bàn giao sống được cập nhật sau merge; raw evidence, execution-source và handoffs/ giữ nguyên.
Manual private và shared-dir trên main khớp blob nguồn đã chạy. Group-share có bản sửa guard
ở e132601: khi report.txt đã tồn tại phải dừng trước lệnh ghi. Regression riêng của Việt/Quyền
được ghi ở [review #12](https://github.com/NeyuQ3306/btl-hdh-linux-permissions/pull/12#pullrequestreview-5614767037), không tính thành lần chạy lại 11 ca của Vương.

replay_handoffs.py vẫn dùng snapshot cũ để tái hiện lượt lịch sử, kể cả guard group-share cũ;
không dùng lệnh replay này để tuyên bố kiểm thử manual main 4024f88. Một lượt kiểm chứng main mới
cần dùng manual mới, kiểm tra fixture và ghi nguồn/SHA/dirty-state vào run riêng.

Kiểm tra bàn giao: test_helpers.py 9/9; test_peer_replay.py 5/5; Python AST/Bash syntax đạt;
checksum cả 3 run và SHA-256 của 29 snapshot nguồn đạt. Các kiểm tra này không thực thi scenario trên VM.
