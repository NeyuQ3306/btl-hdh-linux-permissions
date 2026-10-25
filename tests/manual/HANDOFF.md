# Bàn giao W1-W — Đại Vương

## Xác nhận nguồn tích hợp W1-W — 25/10/2026

**Đã đối chiếu nguồn main cuối `af9a505d2c0c9ae5b6f3486034de9c5584ff881d`.
Không phát hiện thay đổi hành vi cần chạy lại VM; không phát sinh kết quả scenario mới.**
Đây là kết luận phần W1-W để Việt/Phong review và Quyền nhận bàn giao, chưa chốt tuần 1 cả nhóm.

- GitHub xác nhận #15 merge `18cb3d8`, #10 merge `c856d39`, #17 merge `af9a505`.
  Ba commit sau nguồn guard `dccdee4` không sửa demos/, scripts/ hoặc docs/interface.md;
  thay tài liệu và bổ sung gói bằng chứng/helper của #17.
- Private blob `ce47b013e3b68bf9ddb866b050790b85a2bce8bd` và shared-dir blob
  `78adf34b76e79b09c83eaf7d56cf53f5650ffe21` khớp nguồn lượt 11 ca ngày 21/10.
- Group-share blob `5c2c07d5497a44a200248e226e2beb10a7b38e45` khớp nguyên manual
  của lượt guard ngày 24/10. So với nguồn 11 ca, chỉ chuyển hai lệnh ghi/in exit
  vào heredoc root đã có guard; các bước G01–G03 giữ nguyên. Thay đổi này đã có
  bằng chứng 4 ca guard, không cần chạy lại chỉ vì merge tài liệu.
- Setup/verifier khớp nguồn W1-Q `2d91c39`; interface chỉ đổi câu tiến độ cuối,
  hợp đồng user/group/path/mode/manifest giữ nguyên. Bốn helper lịch sử khớp
  execution-source của lượt 11 ca; verify_main_report.py khớp runner của lượt 4 ca.
- 14 kiểm thử helper, 26 Bash block manual, cú pháp Bash/Python và 6 bộ checksum
  lịch sử đều đạt. Đây là kiểm tra nguồn/helper, không phải kết quả thực nghiệm VM mới.
- 11 PASS vẫn thuộc nguồn W1-Q `2d91c39`, Việt `4a56506`, Phong `79c3309`,
  HEAD local `4d91643` dirty. 4 PASS guard vẫn thuộc main `dccdee4`, HEAD local
  `2eceba3` dirty. Không gộp thành 15 ca hoặc ghi 11 PASS trên main cuối.

[Bằng chứng đối chiếu, giới hạn và lời xác nhận gửi Quyền](../../results/raw/dai-vuong/20261025-main-integration-audit-r01/README.md).
Quyền cập nhật README/tài liệu tiến độ và biên bản thuộc phần mình sau review;
Khanh dùng kết quả kèm đúng nguồn. Các trạng thái chờ merge bên dưới là lịch sử.

## Nội dung bàn giao trước xác nhận nguồn ngày 25/10/2026

## Cập nhật 24/10/2026 — main mới và review #15

**Guard report.txt: 4 PASS / 0 FAIL / 0 NOT_RUN. Tài liệu #15 đã approve. Tuần 1 chưa chốt.**

[Review #15](https://github.com/NeyuQ3306/btl-hdh-linux-permissions/pull/15#pullrequestreview-5636478823)
tại head `3e4c4382254bbbc66a962af5f1918f91beb9d182`, base/main
`dccdee4278d360dcb2d866e557d87e09c409b77d`: đã đọc đủ 5 tệp, đối chiếu trạng thái
#14/#10 và nguồn bằng chứng; workflow Syntax check success. Không phát hiện lỗi chặn
duyệt tài liệu; không merge. Review được gửi trước lượt VM thành công bên dưới.

Run VM: [20261024-094838-main-report-r01](../../results/raw/dai-vuong/20261024-094838-main-report-r01/).
Người dùng chạy trên Terminal VM; Codex chuẩn bị helper và đối chiếu log/snapshot.
Ubuntu 24.04.4, kernel 7.0.0-38-generic, ext4 `/dev/sda2`.

| Nguồn | SHA / trạng thái |
|---|---|
| Main qua GitHub connector | `dccdee4278d360dcb2d866e557d87e09c409b77d` |
| Blob manual group-share đã thực thi | `5c2c07d5497a44a200248e226e2beb10a7b38e45` |
| HEAD local khi chạy | `2eceba337e647582fbccd973890711f36cd43978`, **dirty** |
| Private/shared-dir | Nguyên blob so với snapshot lịch sử đã chạy; không chạy lại P/G/D trong lượt này |

Git fetch HTTPS thiếu credentials nên lấy nguồn qua connector, ghim SHA và kiểm tra
Git blob hash. Helper trích nguyên khối chuẩn bị fixture của manual main, không dùng
replay_handoffs.py cũ. Root chuẩn bị; lệnh ghi chạy qua `sudo -u hdperm_alice`.
Mount namespace riêng bind project rỗng vào đúng đường dẫn demo, root:hdperm_team 2770.
Không đổi nội dung manual, không đổi account/group hoặc fixture gốc.

| Ca | Expected / actual | Kết luận |
|---|---|---|
| REPORT_EXISTING | Tệp sẵn Bob:Bob 0640; exit 1, giữ nguyên byte/hash/owner/group/mode/inode/mtime/ctime | PASS |
| REPORT_NEW | Tệp vắng; exit 0; đúng `Bao cao cua nhom` + LF, Alice:hdperm_team 0660 | PASS |
| REPORT_REPEAT | Chạy lại với tệp vừa tạo; exit 1, toàn bộ trạng thái không đổi | PASS |
| REPORT_SYMLINK | Symlink treo; exit 1, link/inode không đổi, không tạo đích | PASS |

Sau unmount, report.txt gốc vẫn inode `812115`, Alice:hdperm_team 0660, 33 byte,
SHA-256 `2d18f69000b85c7822ac2381fca4041a54e03072ab558c822d1ff0e4f61d1c5b`.
Snapshot đối chiếu cả nội dung/hash/quyền/inode/mtime/ctime; loại atime vì đọc có thể đổi nó.

- [Log](../../results/raw/dai-vuong/20261024-094838-main-report-r01/terminal.log),
  [snapshot/result](../../results/raw/dai-vuong/20261024-094838-main-report-r01/worker-result.json),
  [CSV](../../results/raw/dai-vuong/20261024-094838-main-report-r01/result.csv),
  [metadata](../../results/raw/dai-vuong/20261024-094838-main-report-r01/metadata.txt); checksum đã đối chiếu.
- [Nguồn/review/kết luận](../../results/raw/dai-vuong/20261024-review-pr15/conclusion.md).
- Lượt [09:47:33](../../results/raw/dai-vuong/20261024-094733-main-report-r01/) dừng trước
  ca đầu vì findmnt tra tệp chưa có: **4 NOT_RUN**, lỗi helper W1-W đã sửa, tệp gốc
  nguyên trạng. Giữ nguyên log/script/checksum lượt lỗi.

Kết luận mới xác nhận guard main dccdee4 trong VM với mount namespace riêng,
cùng đối chiếu blob private/shared-dir không đổi. Không gọi 4 ca này là chạy lại
11 ca hoặc nghiệm thu main cuối sau các PR chưa tích hợp. 11 PASS lịch sử vẫn giữ nguồn cũ.
#13 đã được Việt/Phong review và merge 1893f8a; trạng thái chờ review bên dưới là lịch sử.

| Người | Việc tiếp theo |
|---|---|
| Việt / Phong | Review bằng chứng/helper mới của Vương theo CONTRIBUTING; Việt còn review P/G #10 |
| Quyền | Nhận approval #15, kiểm tra CI/review và tích hợp khi đủ điều kiện; nhận kiểm chứng mới để cập nhật tài liệu thuộc phần Quyền; tích hợp #10 sau đủ review |
| Khanh | Xử lý góp ý P/G #10 nếu có; đồng bộ main, dẫn đúng nguồn bằng chứng |
| Vương | Đối chiếu main cuối sau tích hợp #10/#15/gói này; chạy lại phần bị ảnh hưởng nếu hành vi/giao diện đổi; kết luận đúng phạm vi trước khi Quyền chốt tuần |

Không cần chạy lại setup tạo user hoặc xóa report.txt gốc. Không merge/xác nhận thay thành viên.
Tài liệu sống thuộc Quyền do Quyền cập nhật; phần này chỉ sửa tệp W1-W.

## Lịch sử bàn giao 21–22/10 — trạng thái tại thời điểm đó

Phần dưới giữ nguyên từ main để truy vết; trạng thái hiện tại được ghi ở trên.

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
