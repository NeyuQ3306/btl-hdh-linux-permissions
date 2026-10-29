# Phạm vi chuẩn bị PR W2-W — 28/10/2026

Đã tạo nhánh `test/vuong-w2-automated-checks` trong checkout độc lập `/tmp/vuong-w2-automated-checks-elcxkr7e`. Base main trên GitHub trùng mốc nghiệm thu `9bf372426aa0d9455bad01308d2e48f2c3cdbca6`, compare identical. Workspace gốc giữ nguyên nhánh, HEAD và mọi thay đổi chưa commit; phần W2-W được chuẩn bị/stage ở checkout riêng, chưa commit, push hoặc mở PR. Checkout shallow một commit được dựng từ archive có commit/tree gốc đã xác minh; không phải worktree dùng chung Git metadata với repo gốc.

## Tệp đưa vào

`include-paths.txt` là danh sách chính xác theo từng tệp, loại cache làm việc trừ một target cache đã nằm trong manifest bằng chứng lịch sử được nêu dưới đây. `scope.json` ghi từng nhóm/số lượng/kích thước để review. Danh sách này dùng cho bước chuẩn bị có kiểm tra, không phải lệnh git add toàn workspace.

| Nhóm | Phạm vi và lý do |
|---|---|
| Kiểm thử Vương | tests/automated/ gồm matrix, runner/helper D/P/G, fresh_setup, integration, test, README/VALIDATION và handoff; snapshot nguồn/bằng chứng của tác giả khác chỉ nằm trong raw |
| Tổng hợp | results/summary/week-2.md |
| Byte preservation | results/raw/dai-vuong/.gitattributes đã có, giữ nguyên; các .gitattributes trong hồ sơ được chọn cũng giữ nguyên |
| Nguồn tích hợp | 20261028-integrated-source-audit-r01/ nguyên vẹn: manifest 376 tệp, snapshots API, source archive/cây export, kết luận |
| Chuẩn bị collector | 20261028-integrated-launcher-preparation-r01/ nguyên vẹn: collector/package-r01 lịch sử, validation, checksum; không thay byte bằng r02 |
| Nghiệm thu tích hợp | 20261028-integrated-launcher-verification-r01/ nguyên vẹn: capture-original, supplemented, bảng từng lượt, provenance, checksum, package-r02 |
| Fixture P/G và guard | 20261027-201043-789551-w2-automated-r01/, 20261027-pg-review-r01/, 20261027-pr21-followup-r01/, 20261028-pr21-final-review-r01/ nguyên vẹn; phục vụ provenance, test fixture và các link trong summary |
| Hồ sơ chuẩn bị nhánh | 20261028-w2-branch-preparation-r01/ mới: source/dirty-state, log 32+19 test không SKIP, chứng minh bảo toàn và đối chiếu base |
| Lịch sử runner/D | 20261025-234500-609732-w2-automated-r01/, 20261025-234500-844124-w2-automated-r01/, 20261025-234500-990270-w2-automated-r01/, 20261025-vm-preapprove-attempt-r03/, 20261027-200936-966502-w2-automated-r01/ nguyên vẹn; giữ no-input/missing-input/NOT_RUN, D cũ và các link VALIDATION |

Các thư mục ở bảng là con của `results/raw/dai-vuong/`. Giữ nguyên toàn thư mục đã chọn để SHA256SUMS không mất target; không chọn riêng các tệp PASS rồi bỏ lượt lỗi trong cùng hồ sơ. Bản capture gốc/dẫn xuất và package-r01/r02 là hai đối tượng riêng để truy vết. Duplicate source/archive là chủ ý trong hồ sơ đã checksum; không tối ưu bằng cách xóa/đổi byte lịch sử.

Ngoại lệ cache lịch sử: `20261027-pg-review-r01/SHA256SUMS` đã ghi `vm-source/scripts/common/__pycache__/environment.cpython-312.pyc`. File bị Git ignore nhưng là target của manifest cũ; allowlist giữ đúng byte đã hash, không xóa/viết lại manifest. Khi chuẩn bị nhánh, sao chép và stage riêng target này với xử lý ignore tường minh; không dùng git add -f đại trà hoặc đưa cache khác vào PR.

## Không đưa vào PR này

- Các diff có sẵn `results/summary/week-1.md`, `tests/manual/HANDOFF.md`; giữ nguyên trong workspace.
- `AGENTS.md` cục bộ, `tests/manual/w2-preapprove-vm/` và các raw review/attempt cũ ngoài allowlist. Không xóa chúng; mở phạm vi riêng nếu sau này có yêu cầu.
- Thay đổi mã tại scripts/, demos/, tài liệu kỹ thuật, báo cáo/slide hoặc tiến độ của các bạn khác. Cây source trong raw là snapshot bằng chứng nguyên byte, không phải sửa phần chủ tác giả ở cây chính.
- `.git/`, cache làm việc/`*.pyc` ngoài ngoại lệ bằng chứng lịch sử nêu trên, thư mục thực thi VM ngoài repo, video/VM disk hoặc credential. Gói source `.tar.gz` đã pin có Git metadata gốc bên trong để ghi đúng SHA; không giải nén `.git` đó vào checkout PR.

## Điều kiện trước mở PR

1. Chuẩn bị checkout/nhánh riêng, giữ mọi thay đổi chưa commit ở workspace gốc. Xác minh main mới nhất; nếu khác nguồn nghiệm thu, chỉ đọc delta và xác định ảnh hưởng, không tự gán PASS cho nguồn mới.
2. **Đã xử lý fixture:** integration/test_integration.py mặc định dùng input-evidence.tar.gz trong repo, cho phép W2_TEST_EVIDENCE nhưng bắt buộc pin SHA256. P/G và manifest cũng kiểm pin trước đọc, anchor lấy trong archive P/G đã pin. Không sửa archive, collector hay adapter thực thi.
3. **Đã đạt:** 32 helper/guard + 19 test tích hợp, 0 SKIP trong checkout này; integration chạy với mặc định repo, không cấp biến override. Hai test mới kiểm missing/mismatch và override vẫn giữ pin. Log, nguồn và dirty-state ở hồ sơ chuẩn bị nhánh; không chạy lại VM.
4. Đối chiếu diff với main, loại những tệp đã giống main khỏi phần commit thực tế; kiểm byte/blob và mode của raw khi stage, đặc biệt CRLF/ANSI. Giữ quy tắc raw -text/-eol; không dùng renormalize để sửa log.
5. Kiểm checksum mọi hồ sơ cũ được chọn, liên kết summary và đủ 11 dòng CSV; cập nhật allowlist gồm hồ sơ mới, draft PR và trạng thái fixture. Kết quả chi tiết tại hồ sơ chuẩn bị nhánh; các hồ sơ raw trước đó giữ nguyên byte và checksum.
6. Chỉ push/mở PR khi người dùng yêu cầu ở bước tiếp theo; khi mở PR nhờ Việt/Phong review, Quyền tích hợp. Chưa gửi thông báo cho Khanh hay reviewer trong lượt hiện tại.

## Kết quả rà bàn giao

Đã dùng subagent chỉ đọc để rà fixture pin, phạm vi stage và nguy cơ nested .gitattributes; không sửa mã hoặc chạy VM. Đã tiếp thu: chạy integration riêng vì discover không đệ quy vào integration/, kiểm hash fixture và staged raw blobs. validation.json trong handoff là hồ sơ bước tổng hợp trước (chỉ tài liệu), giữ nguyên dữ liệu giai đoạn đó; kết quả chuẩn bị nhánh/test/staging hiện tại nằm ở results/raw/dai-vuong/20261028-w2-branch-preparation-r01/. Peer review Việt/Phong vẫn chưa thực hiện.
