# Kiểm tra phần W2-W ngày 25/10/2026

Phạm vi chỉ tests/automated và log mới của Vương. Không sửa scenario/setup của các bạn,
không chạy lại D01–D04 trên VM, không thay account hoặc /srv.

- 7 kiểm tra helper đạt, không SKIP khi cấp W2_TEST_EVIDENCE: đọc log hợp lệ; từ chối
  errno sai dù nhãn PASS, owner Bob sai trước xóa, phục hồi Alice sai, checksum sửa,
  archive symlink và đường dẫn thoát. Các thay đổi chỉ trong bộ nhớ/cây tạm.
- Cú pháp Bash và whitespace đạt.
- Không đầu vào: đủ11 NOT_RUN, cả ba trường actual/exit_code/evidence_path trống, exit1.
- Tái sử dụng archive oc7Rstkk: 4 D PASS từ log VM cũ, 7 P/G NOT_RUN, exit1 đúng vì chưa đủ ca.
- Đường dẫn archive không tồn tại: đủ11 NOT_RUN, lý do environment/evidence, exit1.
- SHA256SUMS của cả ba đầu ra được kiểm tra, đều khớp.

Lượt tổng hợp có đầu vào đã đạt:
`results/raw/dai-vuong/20261025-234500-844124-w2-automated-r01/`.
Hai lượt no-input/missing-input tương ứng `20261025-234500-609732` và `20261025-234500-990270`.
Đây là kiểm tra runner/tái sử dụng log; không phải lượt VM mới hay kết luận hoàn tất W2-W.

Đường --execute shared-dir được chuẩn bị để gọi CLI nguyên trạng, chưa thực thi bằng runner này
do D đã nghiệm chứng và không cần chạy lại. P/G adapter chờ bàn giao schema, không tự đoán đầu vào.

## Bổ sung P/G ngày 27/10/2026 — phần 1 W2-W

- PR22 head `93c086542e4dbf161b3ce0374dabd395a41d7482`: tải bytes qua
  GitHub Contents API base64, kiểm Git blob, tính lại đủ **54/54 checksum**.
  Sáu CSV có đúng CRLF (private 5 dòng, group-share 4 dòng); delta từ b277c5f
  chỉ gồm 6 CSV và .gitattributes của Việt. Không sửa log/checksum nguồn.
- Subagent đã được Vương đồng ý trước khi gọi: 1 lượt review chỉ đọc về actor,
  errno, khóa và fixture. Không thấy lỗi chặn; matrix của Vương cập nhật theo
  CLI thực tế. W2-W không sao chép NOT_RUN có evidence_path của CSV chủ scenario.
- **27 kiểm tra helper đạt, 0 SKIP**, gồm 7 kiểm tra D giữ nguyên và 20 kiểm tra P/G.
  Log: `results/raw/dai-vuong/20261027-pg-review-r01/helper-tests.log`.
  Mutation nằm trong bộ nhớ/tar tạm, không sudo/scenario hoặc sửa /srv.
- Cú pháp Python/Bash và git diff --check đạt. Lượt chỉ đọc D
  `20261027-200936-966502-w2-automated-r01` giữ 4 D PASS và 7 P/G NOT_RUN,
  ba trường kết quả P/G trống, exit1 đúng; không chạy scenario.
- Vương chạy lệnh đã chuẩn bị trong Terminal VM, nhập sudo tại Terminal.
  Lượt `20261027-201043-789551-w2-automated-r01`: **7 P/G PASS mới**, CLI private
  và group-share exit0; 4 D PASS được đọc lại từ archive oc7Rstkk, không chạy lại D.
  Metadata complete=true, không có lỗi môi trường/bằng chứng. Chưa phải nghiệm thu
  nguồn tích hợp hoặc launcher all.
- Đọc lại trực tiếp archive mới bằng verifier hiện tại: đủ P01–P04/G01–G03,
  nguồn/hash/argv/identity/errno/exit/state/CSV thống nhất. Account/team/manifest,
  owner/group/mode/inode thư mục và các fixture shared đã thu trước/sau giống nhau.
  Tất cả manifest trong archive và SHA256SUMS ngoài của lượt chạy đều khớp.
- VM: Ubuntu24.04.4, kernel7.0.0-38-generic, VirtualBox/oracle, ext4; coordinator
  Vương UID1000. Team GID1001; Alice UID1001/GID1002; Bob UID1002/GID1003;
  Outside UID1003/GID1004. Nhóm supplementary và tên đối chiếu collector độc lập.
- Source overlay: P/G từ 93c0865 + dependency environment.py từ 05127aa;
  checkout chứa export ở `88d378f24c4ae7f331e9d8c852bfc4520c69a553`, có dirty-state
  được giữ nguyên. Không gọi SHA checkout là SHA tích hợp P/G.
- Sau lượt VM chỉ thêm bảo vệ .gitattributes cho đầu ra runner tương lai và cập nhật
  tài liệu; không đổi code actor/adapter/collector hoặc bằng chứng đã chạy.
  `executed-runner-reconstructed.py` là bản tái dựng minh bạch từ đúng delta
  .gitattributes; SHA256 khớp hash runner đã ghi trong metadata, không giả là tệp
  được thu trực tiếp lúc chạy. Không cần chạy lại VM cho thay đổi đóng gói này.

Kết luận: phần 1 đã hoàn tất trên nguồn export đã review. Không mở PR, không xử lý
approve #21, launcher/nguồn tích hợp chung hoặc bảng bàn giao tuần2 của các phần 2–4.

## Bàn giao tích hợp ngày 28/10/2026

- Lượt VM 21:30:26–21:31:08 (UTC+7) tại `9bf372426aa0d9455bad01308d2e48f2c3cdbca6`:
  private 4 PASS, group-share 3 PASS, all-r01 11 PASS, hai reset exit0/snapshot
  giống nhau, all-r02 11 PASS, verify đầu/cuối exit0. Tổng 29 kết quả của 11 mã
  ca duy nhất; không dùng bằng chứng export cũ thay kết quả tích hợp mới.
- Có 9 source check, 376 tệp hash/mode đúng, 15 snapshot, 1.143 tệp lịch sử
  trong phạm vi đo giữ hash. Đối chiếu actor/errno/state/CSV/checksum độc lập,
  không lấy exit0 launcher làm đủ. Chi tiết tại
  [week-2](../../results/summary/week-2.md).
- Collector r01 thiếu archive nguồn trong bản chụp PACKAGE-SHA256SUMS. Capture
  gốc và pending NOT_RUN giữ nguyên; capture dẫn xuất bổ sung đúng dependency,
  giữ 116 member gốc ngoài outer manifest, đã qua verifier không nới lỏng.
- Collector r02 có **17 test cô lập đạt, 0 SKIP**; gồm hai regression đóng
  gói/mismatch dependency. Log đã ghi tại
  `results/raw/dai-vuong/20261028-integrated-launcher-verification-r01/isolated-tests-r02.txt`.
  Việc tổng hợp bàn giao này chỉ đọc kết quả đã ghi, không chạy lại test/VM.
- Tại giai đoạn tổng hợp ban đầu, test tích hợp còn fixture tuyệt đối ở home
  Vương; phần chuẩn bị nhánh dưới đây đã xử lý giới hạn này. Không gán các
  test thiếu fixture/SKIP thành PASS.
- Những kết luận giai đoạn 25–27/10 ở phía trên giữ nguyên phạm vi lịch sử;
  VM thứ hai không thuộc kế hoạch hiện tại và chưa được ghi hoàn thành.

## Chuẩn bị nhánh W2-W ngày 28/10/2026

- Checkout độc lập từ main `9bf372426aa0d9455bad01308d2e48f2c3cdbca6`;
  đối chiếu GitHub identical với nguồn nghiệm thu, không có delta thực thi.
- Test tích hợp mặc định dùng archive D/P-G/manifest trong repo và kiểm
  SHA256 trước đọc. W2_TEST_EVIDENCE/W2_TEST_INTEGRATION_PG_EVIDENCE chỉ đổi
  vị trí; sai hash hoặc thiếu file là ERROR, không SKIP. Anchor P/G lấy ngay
  trong archive đã pin, không cần metadata ngoài archive.
- **32 helper/guard + 19 test tích hợp đạt, 0 SKIP** ở checkout chuẩn bị PR.
  Integration command không cấp biến fixture override. Helper command cấp
  fixture trong chính checkout; PYTHONDONTWRITEBYTECODE=1 để không ghi cache.
- Hai test mới xác nhận missing/mismatch bị từ chối và override vẫn giữ pin.
  Không sửa adapter/collector/source execution; không cần chạy lại VM.
- Lệnh, nguồn, dirty-state và hash mã test lúc chạy được giữ trong
  [hồ sơ chuẩn bị nhánh](../../results/raw/dai-vuong/20261028-w2-branch-preparation-r01/assessment.md).
