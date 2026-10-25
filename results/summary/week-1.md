# W1-W — Kết quả kiểm chứng tuần 1 của Đại Vương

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

[Bằng chứng đối chiếu, giới hạn và lời xác nhận gửi Quyền](../raw/dai-vuong/20261025-main-integration-audit-r01/README.md).
Quyền cập nhật README/tài liệu tiến độ và biên bản thuộc phần mình sau review;
Khanh dùng kết quả kèm đúng nguồn. Các trạng thái chờ merge bên dưới là lịch sử.

## Nội dung bàn giao trước xác nhận nguồn ngày 25/10/2026

**11 PASS lịch sử ngày 21/10; 4 PASS guard report.txt trên nguồn main mới ngày 24/10.**
Hai lượt có phạm vi và nguồn riêng; tuần 1 chưa chốt.

## Kiểm chứng phần thay đổi trên main ngày 24/10/2026

Nguồn main `dccdee4278d360dcb2d866e557d87e09c409b77d`, manual group-share blob
`5c2c07d5497a44a200248e226e2beb10a7b38e45`. Nguồn tải qua GitHub connector,
đối chiếu blob hash; HEAD local lúc chạy `2eceba3` **dirty**, không phải main mới.
Run VM [20261024-094838-main-report-r01](../raw/dai-vuong/20261024-094838-main-report-r01/)
dùng nguyên khối chuẩn bị report.txt trong mount namespace riêng, tại đúng đường dẫn
demo và project 2770 root:hdperm_team; ghi nội dung dưới Alice qua sudo -u.

| Kiểm tra | Actual | Kết luận |
|---|---|---|
| Tệp có sẵn | exit 1; nguyên byte/hash, owner/group/mode, inode, mtime/ctime | PASS |
| Tệp mới | exit 0; `Bao cao cua nhom` + LF, Alice:hdperm_team 0660, 17 byte | PASS |
| Chạy lặp | exit 1; tệp vừa tạo giữ nguyên toàn bộ trạng thái | PASS |
| Symlink treo | exit 1; link/inode không đổi, không tạo đích | PASS |

**4 PASS / 0 FAIL / 0 NOT_RUN**, worker exit 0. Tệp gốc ngoài namespace không đổi,
inode 812115, SHA-256 `2d18f69000b85c7822ac2381fca4041a54e03072ab558c822d1ff0e4f61d1c5b`.
Đã đối chiếu [terminal.log](../raw/dai-vuong/20261024-094838-main-report-r01/terminal.log),
[snapshot/result](../raw/dai-vuong/20261024-094838-main-report-r01/worker-result.json),
[metadata](../raw/dai-vuong/20261024-094838-main-report-r01/metadata.txt) và SHA256SUMS.
Lượt [09:47:33](../raw/dai-vuong/20261024-094733-main-report-r01/) lỗi helper findmnt
trước ca đầu được giữ riêng: 4 NOT_RUN, tệp gốc nguyên trạng; không gán lỗi cho manual.

Private/shared-dir trên main khớp nguyên blob nguồn lịch sử. Không chạy lại P01–P04,
G01–G03 hoặc D01–D04 trong lượt guard; không gộp thành 15 ca nghiệm thu hoặc 11 PASS mới.
[Review tài liệu #15 đã approve](https://github.com/NeyuQ3306/btl-hdh-linux-permissions/pull/15#pullrequestreview-5636478823)
tại `3e4c438`; không merge. Xem [HANDOFF hiện tại](../../tests/manual/HANDOFF.md)
và [kết luận/nguồn](../raw/dai-vuong/20261024-review-pr15/conclusion.md).

## Lượt hoàn chỉnh lịch sử ngày 21/10/2026

Phần dưới giữ từ bảng main trước kiểm chứng mới; các việc chờ review #13 là lịch sử.

**Đã hoàn tất bước 3: 11 PASS, 0 FAIL, 0 NOT_RUN trong lượt chạy hoàn chỉnh.**
Ngày chạy: 21/10/2026, bắt đầu 23:16:10 (UTC+07:00).
Kết luận dựa trên transcript và 41 snapshot thật của VM Vương; không sao chép PASS
của Việt/Phong hoặc kết quả cgroups. Chưa thay thế review/bàn giao PR của nhóm.

## Bằng chứng chính

Run: `results/raw/dai-vuong/20261021-231610-manual-r01/`.

- [metadata.txt](../raw/dai-vuong/20261021-231610-manual-r01/metadata.txt): HEAD, dirty status, OS/kernel/filesystem, user/group và hash nguồn.
- [terminal.log](../raw/dai-vuong/20261021-231610-manual-r01/terminal.log): lệnh dưới đúng user, output, exit code, kiểm tra owner/mode/hash.
- [states.txt](../raw/dai-vuong/20261021-231610-manual-r01/states.txt) và [snapshots/](../raw/dai-vuong/20261021-231610-manual-r01/snapshots/): trạng thái trước/sau từng ca.
- [result.csv](../raw/dai-vuong/20261021-231610-manual-r01/result.csv): kết luận 11 ca sau đối chiếu; [review.json](../raw/dai-vuong/20261021-231610-manual-r01/review.json) ghi chi tiết kiểm chứng.
- [result.initial.csv](../raw/dai-vuong/20261021-231610-manual-r01/result.initial.csv): bản NOT_RUN khởi tạo được giữ riêng trước khi điền kết quả thật.
- [replay.sh](../raw/dai-vuong/20261021-231610-manual-r01/replay.sh): chính script đã chạy; [replay-exit.txt](../raw/dai-vuong/20261021-231610-manual-r01/replay-exit.txt): exit 0.
- [execution-source/](../raw/dai-vuong/20261021-231610-manual-r01/execution-source/): bản sao nguồn local khớp hash lúc chạy,
  được lưu trước khi tài liệu sống được cập nhật. `SHA256SUMS` kiểm tra tính toàn vẹn của run.

## Môi trường và phiên bản thực sự được chạy

Ubuntu 24.04.4 LTS, kernel 7.0.0-38-generic, VirtualBox (`oracle`), ext4 `/dev/sda2`.
User điều phối: vuong. Phép thử đọc/ghi/tạo/xóa/đổi tên chạy dưới user demo qua `sudo -u`;
root chỉ chuẩn bị, verifier và thu trạng thái.
Verifier nền exit 0; manifest và UID/GID khớp, account khóa mật khẩu/nologin.
Alice/Bob trong hdperm_team, Outside ngoài nhóm; cả ba có thông báo chính sách không được dùng sudo.

| Nguồn | Phiên bản được ghi trong metadata |
|---|---|
| W1-Q đã tích hợp trên GitHub main | `2d91c396c0ab66223d7beb37845cacc458e89130` |
| Manual/log D của Phong, PR #11 | `79c33095b4e608f51cbd40ff6cab3d97b1606d2d` |
| Manual/log P/G của Việt, PR #12 | `4a56506272227d3475416d0d8248981f411f9657` |
| HEAD local lúc chạy | `4d916432bc58f948e1053be40fbcf0246cee3ebd`, working tree **dirty** |
| SHA-256 script thực thi `replay.sh` | `3893958f9a9bb7d7b6703f5479afb4b0f393d8e398258cd23019ecd79265116b` |

Tại thời điểm chạy, local chưa merge main mới: bản chạy trích các Bash block từ snapshot nguyên blob của các refs trên,
đã đối chiếu blob SHA/SHA-256, không giả định HEAD local chứa thay đổi của Việt/Phong.
Không gọi HEAD local là commit sạch đã nghiệm thu. Hash và bản sao nguồn phản ánh chính xác
các sửa chưa commit; commit đóng gói sau này cũng không được ghi ngược thành SHA đã chạy.
[Manifest nguồn bàn giao](../raw/dai-vuong/20261021-231610-manual-r01/handoff-sources.json) ghi đầy đủ blob/path để truy vết.

## Kết quả từng ca

| Case | Quan sát thực tế | Exit code chính | Kết luận |
|---|---|---|---|
| P01 | Alice đọc/ghi thành công; 0600 giữ nguyên; nội dung secret được ghi đúng. | `read=0;write=0` | **PASS** |
| P02 | Bob đi qua private được nhưng đọc/ghi 0600 bị từ chối; hash/nội dung/owner/mode không đổi. | `traverse=0;read=1;write=1;unchanged=0` | **PASS** |
| P03 | Bob đọc đúng nội dung secret 0640 Alice:hdperm_team; nhóm tiến trình đúng. | `read=0` | **PASS** |
| P04 | Bob ghi 0640 bị từ chối; hash/nội dung/owner/mode không đổi. | `write=1;unchanged=0` | **PASS** |
| G01 | Bob đọc và thêm dòng báo cáo thành công; report 0660 Alice:team, project 2770. | `read=0;write=0` | **PASS** |
| G02 | Outside ngoài team bị từ chối cd/đọc project; report và quyền không đổi. | `cd=1;read=1;unchanged=0` | **PASS** |
| G03 | Tệp mới của Bob: group team, mode 0664 với umask 0002; đối chiếu 0022 tạo 0644 cùng group. | `create0002=0;create0022=0` | **PASS** |
| D01 | Cùng Bob/tệp 0644/nội dung: traversal 0760 bị chặn, 0770 đọc được; hash tệp giữ nguyên. | `without_x=1;with_x=0` | **PASS** |
| D02 | Shared 0770: Bob xóa tệp Alice 0644 có tồn tại trước; snapshot sau xác nhận absent. | `rm=0;absent=0` | **PASS** |
| D03 | Fixture Alice được tạo lại cùng nội dung; shared 1770 chặn Bob xóa/đổi tên; tên cũ/hash giữ nguyên. | `rm=1;mv=1;exists=0;renamed_absent=0;hash=0` | **PASS** |
| D04 | Bob tạo/đổi tên/xóa tệp của mình trong shared 1770; stat xác nhận Bob sở hữu; Alice không đổi. | `create=0;rename=0;delete=0;old_absent=0;new_absent=0;alice_hash=0` | **PASS** |

Đối chiếu kỳ vọng với [ma trận nghiệm thu](../../tests/manual/acceptance.md).
Denial đúng kỳ vọng ở P02/P04/G02/D01/D03 là PASS vì đúng actor, fixture và trạng thái sau thao tác.
Các kiểm tra bổ sung gồm umask 0022 ở G03 và đổi tên tệp của Bob ở D04, không tính thành ca thứ 12.
D04 có `stat` trong transcript chứng minh Bob sở hữu tệp trước/sau đổi tên;
JSON snapshot của block được chụp sau xóa, nên không diễn giải nó như snapshot giữa lúc tệp còn tồn tại.

## Lịch sử lượt chạy và lỗi đã giữ

| Lượt | Kết quả/phạm vi |
|---|---|
| [19/10 preflight](../raw/dai-vuong/20261019-204030-preflight-r01/README.md) | Chỉ đọc điều kiện môi trường; thiếu account/sandbox và sudo cần mật khẩu. 11 NOT_RUN, không phải kết quả scenario. |
| [21/10 23:11](../raw/dai-vuong/20261021-231133-manual-r01/reviewer-notes.md) | W1-Q tạo môi trường thành công, verifier 0. Replay dừng trước P01 do giả định sai rc của sudo policy. 11 NOT_RUN. |
| [21/10 23:16](../raw/dai-vuong/20261021-231610-manual-r01/README.md) | Dùng lại nền đã xác minh, không tạo lại account; chạy đủ P/G/D, replay exit 0, review đủ 11 PASS. |

Lỗi 23:11 thuộc helper W1-W: `sudo -l -U` in denial nhưng VM này trả 0.
Đã sửa theo đầy đủ thông báo đúng account, vẫn từ chối thông báo cấp quyền/lỗi/mơ hồ;
kiểm thử hồi quy đạt trước lượt chạy mới. Không xóa hoặc sửa transcript/script/metadata của lượt lỗi.
Không phát hiện lỗi chức năng chặn 11 ca trong lượt hoàn chỉnh; không coi các lỗi cú pháp/thao tác
ở log bàn giao của thành viên khác là lỗi thực nghiệm của Vương.

## Bàn giao tiếp theo

- W1-W đã có ma trận, helper, log độc lập và bảng kết quả. Việt đã xác nhận bằng chứng P/G;
  Phong đã xác nhận bằng chứng D và review mã helper phần D. Việt còn cần review helper chung/P-G.
- Khanh có thể dùng bảng kết quả và bằng chứng của lượt 23:16, kèm đúng refs/dirty-state nêu trên.
- Commit đóng gói bằng chứng 2eceba3 dựa trên main 2d91c39; nhánh bàn giao đã tích hợp
  main 4024f88 bằng b8ac579, giữ nguyên raw evidence/snapshot và helper đã review.
  PR #13 đã ready, còn review helper P/G trước tích hợp; xem [HANDOFF.md](../../tests/manual/HANDOFF.md)
  để biết các review và phạm vi kiểm tra. Việc đồng bộ không tạo thêm kết quả VM.
- Manual group-share trên main có sửa guard e132601 sau nguồn Việt 4a56506 của lượt chạy.
  replay_handoffs.py giữ snapshot cũ để truy vết; không dùng nó làm bằng chứng chạy nguồn main mới.
  Chưa tuyên bố bộ 11 ca đã được chạy lại trên main sau tích hợp.
- Trạng thái cuối: secret 0640, project 2770, shared 1770; fixture được giữ nguyên sau demo.
  Verifier **nền** yêu cầu shared 0770, nên không dùng nó sau demo sticky để suy ra ca bị lỗi.
  Lượt chạy mới cần phục hồi fixture theo giao diện, không chạy lại setup tạo user hoặc bỏ guard va chạm.
