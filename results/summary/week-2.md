# Tuần 2 — Kiểm thử và bàn giao W2-W của Đại Vương

Cập nhật 29/10/2026; hạn bàn giao 30/10/2026. **Đã nghiệm thu kỹ thuật 11/11 ca trên nguồn thực thi `9bf3724`, launcher và reset lặp ngày 28/10.** [PR #24](https://github.com/NeyuQ3306/btl-hdh-linux-permissions/pull/24) đã được Việt/Phong approve và merge lúc 07:38:59 ngày 29/10 (UTC+7), main tại `3f7b877f2111ff1996b447b30c31ee6f05c67f4a`. [Đối chiếu sau merge](w2-postmerge-audit-20261029.md) xác nhận mã thực thi và bằng chứng giữ nguyên trong phạm vi kiểm; không phải lượt chạy VM trên SHA mới và chưa chốt toàn bộ tuần 2 của nhóm.

## Nguồn thực thi và môi trường

- SHA nguồn chung: `9bf372426aa0d9455bad01308d2e48f2c3cdbca6`; root tree `fd96a32b471fd51f1da2b9fb09c974f059c8b22f`. Đây là mốc main sau tích hợp PR #21 → #20 → #22, không phải cam kết main không đổi sau mốc kiểm tra.
- Đối chiếu Git blob và mode với nguồn được review: shared-dir #20 `d938e82` giống 9/9 tệp; scripts #21 `75e1edc` và mốc mã `05127aa` giống 12/12 tệp; private/group-share #22 `93c0865` giống 10/10 tệp. Head nhánh đổi do đồng bộ phụ thuộc, không có delta hành vi trong các thành phần đã đối chiếu. Xem [hồ sơ nguồn](../raw/dai-vuong/20261028-integrated-source-audit-r01/assessment.md).
- Checkout thực thi riêng: `/home/vuong/w2-integrated-rf1ingqr/source`, shallow checkout chứa đúng commit gốc. Ban đầu sạch; sau chạy chỉ thêm log Việt/Phong. 9 lần source check và kiểm tra nguồn lưu lại đều giữ đủ 376 hash/mode. Không overlay vào mã thực thi; collector nằm ngoài checkout.
- VM Vương: Ubuntu **24.04.4 LTS**, kernel `7.0.0-38-generic`, x86_64, VirtualBox (`oracle`), `/dev/sda2` ext4, `fs.protected_regular=2`. Không tự đổi sysctl.
- Coordinator `vuong` UID1000; actor trong tiến trình riêng: `hdperm_alice` UID1001/GID1002, nhóm 1001+1002; `hdperm_bob` UID1002/GID1003, nhóm 1001+1003; `hdperm_outside` UID1003/GID1004, nhóm 1004. Team GID1001; ba actor dùng shell nologin. Root dùng điều phối/chuẩn bị/thu snapshot, thao tác quyền chạy bằng actor thường.
- Thực thi VM mới lúc **21:30:26–21:31:08 ngày 28/10/2026 (UTC+7)**. Các lượt phân tích/tổng hợp sau đó chỉ đọc bằng chứng, không phải lượt chạy VM mới.

## Kết quả 11 ca trên cùng nguồn

Mỗi ca dưới đây PASS ở **cả all-r01 và all-r02**. Bảng CSV bàn giao lấy all-r02: [11 ca đã xác nhận](../raw/dai-vuong/20261028-integrated-launcher-verification-r01/result.csv); [đối chiếu all-r01](../raw/dai-vuong/20261028-integrated-launcher-verification-r01/all-r01-result.csv). Mã thoát actor rc1 khi bị từ chối là kết quả mong đợi, không phải lỗi scenario.

| Ca | Actor | Kết quả và căn cứ chính | Trạng thái | Raw all-r02 |
|---|---|---|---|---|
| P01 | hdperm_alice | Tệp rỗng 0600: đọc rỗng rồi ghi đúng nội dung; owner/group/mode/inode giữ đúng | PASS | P2 |
| P02 | hdperm_bob; Alice đối chứng | Traversal hợp lệ; Bob đọc/ghi bị EACCES13, rc1; Alice đọc được, tệp không đổi | PASS | P2 |
| P03 | hdperm_bob | Tệp Alice:team 0640; Bob đọc được qua nhóm, nội dung và metadata đúng | PASS | P2 |
| P04 | hdperm_bob | Đọc đối chứng được nhưng ghi bị EACCES13, rc1; tệp 0640 không đổi | PASS | P2 |
| G01 | hdperm_bob | Report Alice:team 0660 trong project2770; đọc/ghi nối thành công, nội dung đúng | PASS | G2 |
| G02 | hdperm_outside; Bob đối chứng | Outside list/enter/read đều EACCES13, rc1; Bob đọc được, report không đổi | PASS | G2 |
| G03 | hdperm_bob | Hai tệp mới cùng group team: umask0002 → 0664, umask0022 → 0644; owner Bob và snapshot giữa hai lần tạo đúng | PASS | G2 |
| D01 | hdperm_bob | Bỏ x ở traversal0760: đọc EACCES13; phục hồi0770: đọc được; readme0644 không đổi | PASS | D2 |
| D02 | hdperm_bob | Shared0770 chưa sticky: xóa tệp Alice0644 thành công; snapshot sau xác nhận tệp vắng | PASS | D2 |
| D03 | hdperm_bob | Shared1770: unlink/rename EPERM1; ghi0644 EACCES13, ghi0664 qua team được nhưng vẫn không xóa được; Alice phục hồi nguyên inode/owner/group/mode/nội dung | PASS | D2 |
| D04 | hdperm_bob | Trong shared1770, tạo/đổi tên/xóa tệp của Bob thành công; xác nhận owner trước xóa; Alice không đổi | PASS | D2 |

Raw nằm trong [capture dẫn xuất đã kiểm checksum](../raw/dai-vuong/20261028-integrated-launcher-verification-r01/capture-supplemented-r01.tar.gz), với các prefix:

- P2: `source/results/raw/van-viet/20261028-213103-228273-private-auto-r01/`.
- G2: `source/results/raw/van-viet/20261028-213105-737077-group-share-auto-r01/`.
- D2: `source/results/raw/the-phong/20261028-213107-897944-shared-dir-auto-r01/`.

Mỗi prefix có metadata, terminal.log, states.txt, result.csv và SHA256SUMS; P/G còn có execution-source. Đối chiếu cả identity/groups, argv, syscall errno/exit, chuỗi trạng thái, nội dung/hash/inode/owner/mode, CSV và checksum; không lấy riêng nhãn PASS hoặc exit0 của launcher làm căn cứ. Tiêu chí chi tiết ở [ma trận](../../tests/automated/MATRIX.md).

## Launcher, reset và bảo toàn

| Đường chạy mới ngày 28/10 | Kết quả |
|---|---|
| Verify đầu → launcher private | Verify exit0; 4 P PASS |
| Launcher group-share | 3 G PASS |
| Launcher all-r01 | 4 P + 3 G + 4 D: 11/11 PASS |
| Reset lần 1 → reset lần 2 | Cả hai exit0, hết fixture catalog, mode baseline đúng, snapshot sau hai lần giống nhau |
| Launcher all-r02 → verify cuối | 11/11 PASS; verify exit0 |

Đây là **29 kết quả thực thi của 11 mã ca**, trong 8 child run. Launcher tự reset trước mỗi lần gọi. Reset riêng hai lần rồi all-r02 chứng minh luồng chạy lại trên cùng nguồn; không yêu cầu inode fixture giống giữa hai lượt tạo mới.

15 snapshot cho account hashes, actor mapping, manifest, directory identity, inventory fixture và sentinel ngoài sandbox. Tài khoản/nhóm, manifest, directory identity và sentinel giữ nguyên trong phạm vi đo; **1.143 tệp lịch sử** ở source và history-root có hash trước/sau khớp. Không suy rộng thành mọi dữ liệu trên VM đều đã được kiểm tra. Chi tiết [nghiệm thu](../raw/dai-vuong/20261028-integrated-launcher-verification-r01/assessment.md), [số liệu](../raw/dai-vuong/20261028-integrated-launcher-verification-r01/verification-summary.json), [kết quả verifier](../raw/dai-vuong/20261028-integrated-launcher-verification-r01/verified-results.json).

## Bằng chứng mới và bằng chứng tái sử dụng

| Nguồn/bằng chứng | Phạm vi đã xác nhận | Cách sử dụng trong bàn giao |
|---|---|---|
| Capture VM 28/10 tại SHA tích hợp `9bf3724` | 11 ca, private/group-share/all, reset lặp và bảo toàn nêu trên | Bằng chứng thực thi mới cho kết quả chính của bảng này |
| [D và reset ngày 25/10](../raw/dai-vuong/20261025-vm-preapprove-attempt-r03/assessment.md), #20 `d938e82` + #21 `05127aa` | Hai CLI D liên tiếp và launcher shared-dir; D03/D04 đã sửa; adopt/helper được dẫn lại từ lượt trước | Giữ lịch sử, không gán lại SHA tích hợp hoặc gọi là lượt mới ngày 28/10 |
| [P/G ngày 27/10](../raw/dai-vuong/20261027-pg-review-r01/assessment.md), #22 `93c0865` + environment `05127aa` | 7 P/G PASS mới; lượt tổng hợp `20261027-201043-789551` kết hợp 4 D tái sử dụng | Không gọi checkout chứa export `88d378f` là nguồn tích hợp; không dùng kết quả tổng hợp cũ thay cho all mới |
| [Setup Quyền ngày 28/10](../raw/dai-vuong/20261028-pr21-final-review-r01/assessment.md), #21 `75e1edc` | 17/17 blob, 16/16 checksum; collector và 7 source snapshot khớp, setup/verify/state exit0 | Lượt của Quyền trên clone đã dọn demo, Ubuntu24.04.5; không phải Ubuntu mới cài hoặc lượt VM mới của Vương |
| [Helper/guard](../../tests/automated/VALIDATION.md), [collector setup](../raw/dai-vuong/20261027-pr21-followup-r01/assessment.md) | 27 helper D/P/G và 5 guard setup đã đạt ở giai đoạn trước | Giữ nguyên kết quả, không chạy lại chỉ để tổng hợp |

Collector tích hợp có **17 kiểm tra cô lập đạt, 0 SKIP** sau sửa đóng gói; [log](../raw/dai-vuong/20261028-integrated-launcher-verification-r01/isolated-tests-r02.txt). Đây là test adapter bằng fixture trong bộ nhớ/thư mục tạm; không cộng vào số ca VM và không gọi việc đọc lại log là thực thi mới.

## Lỗi collector đã xử lý

Thông báo đầu tiên `checksum target missing: integrated-main-9bf3724.tar.gz` phát sinh vì bản chụp collector bỏ `*.tar.gz` nhưng giữ PACKAGE-SHA256SUMS tham chiếu archive nguồn. Lỗi thuộc phần Vương; các lệnh VM thực tế đã hoàn tất. Không sửa mã setup/reset/launcher/scenario của chủ phần.

Giữ nguyên [capture gốc](../raw/dai-vuong/20261028-integrated-launcher-verification-r01/capture-original.tar.gz), SHA256 `7e74d7629ce027d73665530fa76030ec2987d084a532d7f739955f0fa2357de3`. Gói dẫn xuất bổ sung đúng archive đã pin (`46397680830b512df8918e6c6914a4a7bc14fe49ca9ddd53b8f7e180c568e517`), recovery-provenance và outer manifest mới; 116 member gốc khác outer manifest giữ nguyên byte. Xem [provenance](../raw/dai-vuong/20261028-integrated-launcher-verification-r01/recovery-provenance.json) và [bảo toàn](../raw/dai-vuong/20261028-integrated-launcher-verification-r01/preservation.json).

Verifier không bị nới lỏng. PASS được xuất thành bảng mới sau khi gói dẫn xuất qua kiểm tra độc lập; raw result.csv NOT_RUN của capture trước verification vẫn nguyên trạng. Collector r02 giữ đủ dependency và kiểm hash ngay sau sao chép, có hai regression cho lỗi thiếu archive/sai checksum; package-r01 giữ lịch sử. Không cần chạy lại lượt VM đã đạt để sửa lỗi đóng gói này.

## Giới hạn và trạng thái bàn giao

- Chỉ có nghiệm thu một VM đã nêu, **chưa có bằng chứng hoàn tất VM thứ hai**. Phạm vi W2-W lúc chuẩn bị PR bỏ VM thứ hai, nhưng kế hoạch chung trên main vẫn yêu cầu; cần thống nhất với Quyền/Khanh trước chốt tuần 2. Đối chiếu sau merge này không đổi kế hoạch hoặc thực hiện thêm VM.
- Snapshot-confirmed là xác nhận đầu vào của người chạy, không phải bằng chứng tự tạo/restore snapshot. Không có fresh setup/adopt hoặc mount/ancestor mới trên SHA tích hợp; các kết quả cũ giữ nguyên nguồn riêng.
- Chưa thực thi `run_all.sh --execute shared-dir` riêng; D trên SHA tích hợp được kiểm qua launcher và adapter tích hợp. Runner cũ chỉ hỗ trợ `--execute shared-dir|pg`; launcher dùng collector riêng, không có lệnh `--execute all`.
- Giới hạn fixture cục bộ đã xử lý trong checkout chuẩn bị PR: integration/test_integration.py dùng archive D/P-G và manifest trong repo, kiểm SHA256 trước đọc; cho phép biến môi trường đổi vị trí nhưng không đổi pin. Đã chạy **32 helper/guard + 19 test tích hợp, 0 SKIP**, tích hợp không dùng biến override hoặc archive ở home Vương. Xem [hồ sơ nhánh](../raw/dai-vuong/20261028-w2-branch-preparation-r01/assessment.md). Đây là kiểm tra cô lập mới tại checkout chuẩn bị PR, không phải lượt VM mới hoặc bằng chứng thực thi trên máy thứ hai.
- Không có lỗi hành vi còn mở trong phạm vi bằng chứng tích hợp đã kiểm. PR W2-W đã được review/merge; đối chiếu main `3f7b877` không có delta trong 31 blob/mode thuộc scripts/demos so với nguồn VM `9bf3724`. Kết quả VM và 51 test cô lập giữ nguyên ngày/nguồn cũ, không được gán thành lượt chạy trên main mới. Chưa xác nhận việc gửi bàn giao cho Khanh.
- Tổng duyệt, video dự phòng và nghiệm thu bản nộp cuối thuộc tuần 3; chưa có kết quả ở đây.

[Danh sách tệp và checklist PR](../../tests/automated/handoff/W2-W-FILES.md), [mô tả PR dự thảo](../../tests/automated/handoff/W2-W-PR.md) và hồ sơ chuẩn bị nhánh giữ trạng thái lịch sử lúc soạn. Trạng thái công bố: PR #24 có head cuối `59202f5ab7a5e14e5117ab5716f9601e0c2c0e2f`, đã merge tại `3f7b877`; xem hồ sơ đối chiếu sau merge để truy vết review/CI và kiểm toàn vẹn. Bước tiếp theo là chuẩn bị bàn giao số liệu đã xác nhận cho Khanh để cập nhật PR #23; chưa coi đã gửi hoặc đã duyệt tài liệu/slide của Khanh.
