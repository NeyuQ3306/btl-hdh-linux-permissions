# Chuẩn bị nhánh W2-W — 28/10/2026

**Sẵn sàng review phần thay đổi local.** Nhánh `test/vuong-w2-automated-checks` đã tạo tại checkout độc lập `/tmp/vuong-w2-automated-checks-elcxkr7e`. Chưa commit, push hoặc mở PR. Không thực thi setup/reset/launcher/scenario hoặc chạy VM lại.

## Base và checkout

GitHub main vẫn `9bf372426aa0d9455bad01308d2e48f2c3cdbca6`, tree `fd96a32b471fd51f1da2b9fb09c974f059c8b22f`; compare với nguồn nghiệm thu identical, ahead/behind đều 0, không có file delta. Snapshot và compare ở github-base-check.json. Vì chỉ sửa cấu hình test/tài liệu, không có lý do chạy lại VM.

Công cụ tạo worktree được thử với đúng SHA main nhưng trả `Failed to validate the worktree starting ref`; repo gốc chưa có object nguồn này và HTTPS fetch trước đó không có đăng nhập. Để giữ nguyên repo gốc, dùng source archive đã pin SHA256 `46397680830b512df8918e6c6914a4a7bc14fe49ca9ddd53b8f7e180c568e517`, giải nén vào thư mục riêng rồi xác minh HEAD và trạng thái sạch trước tạo nhánh. Archive giữ commit/tree gốc, checkout shallow một commit; không giả lập commit mới hoặc tải main qua SHA workspace cũ. Remote origin được cấu hình đúng repo GitHub, chưa fetch/push từ checkout mới.

Đã chuyển đúng 650 tệp trong allowlist bước trước, giữ bytes và mode lúc sao chép; transfer-manifest.json ghi từng tệp. Sau đó chỉ sửa test fixture/tài liệu của Vương và thêm hồ sơ chuẩn bị nhánh này. Các diff sẵn có week-1.md/HANDOFF.md/AGENTS.md và raw ngoài allowlist không được chuyển; bản main vốn đã có các tệp lịch sử không bị xóa. Danh sách cuối ở tests/automated/handoff/include-paths.txt; scope.json phân biệt phạm vi chuyển với các file thực sự khác base.

## Sửa fixture và kiểm tra

integration/test_integration.py dùng D fixture trong repo, thay đường dẫn home cố định:

- D: `20261027-201043-789551-w2-automated-r01/input-evidence.tar.gz`, SHA256 `64b7d4c58b3d66892c9401977e2826ee384931d393fc11c6656488c398d37747`.
- P/G tích hợp: `executed-pg-evidence.tar.gz` cùng thư mục, SHA256 `28f10371528f60b7af2344e88ef0b1da40957a173da154956c4e69bc894a2533`; anchor lấy từ PG-EXECUTION.json bên trong archive đã pin.
- Manifest nguồn: `20261028-integrated-source-audit-r01/export-manifest.json`, SHA256 `06fe524a7c6644dab0f497660423201fa7285ddc05fd1114cbdd27a35b082284`.

W2_TEST_EVIDENCE và W2_TEST_INTEGRATION_PG_EVIDENCE có thể đổi vị trí D/P-G nhưng hash phải giữ đúng; thiếu file hoặc sai hash báo ERROR trước parse, không SKIP. Không đổi các archive, manifest, adapter, collector hoặc mã thực thi của Quyền/Việt/Phong. README chuyển ví dụ sang fixture repo, tài liệu bàn giao/PR draft cập nhật giới hạn đã xử lý.

Kết quả ở chính checkout chuẩn bị PR:

- **32 helper/guard đạt, 0 SKIP**: `python3 -m unittest discover -s tests/automated -p 'test_*.py' -v`, cấp W2_TEST_EVIDENCE và W2_TEST_PG_EVIDENCE trỏ vào archive repo đã kiểm hash. Gồm 27 helper D/P-G và 5 guard setup, chạy lại vì cần xác nhận đầy đủ đầu vào sau chuyển phạm vi sang checkout mới.
- **19 test tích hợp đạt, 0 SKIP**: `python3 tests/automated/integration/test_integration.py -v`, gỡ các biến fixture override để xác nhận mặc định repo. Gồm 17 test hợp đồng cũ và 2 test mới cho missing/mismatch/override giữ pin.
- Cả hai đặt PYTHONDONTWRITEBYTECODE=1; mutation chỉ trong RAM/thư mục tạm, không sudo hoặc tác động /srv. Không gọi 51 test này là 51 ca VM hoặc lượt nghiệm thu VM mới.

Lệnh, cwd, thời gian, HEAD, dirty-state và hash mã test lúc chạy ở test-execution.json; output đầy đủ trong helper-tests.log và integration-tests.log. Test chạy khi HEAD vẫn là base và phần kiểm thử đang dirty; không gán base SHA là commit chứa mã kiểm thử đã commit.

## Bằng chứng và staging

Giữ nguyên mọi tệp dưới 12 thư mục raw lịch sử được chuyển. Kiểm toàn bộ root SHA256SUMS, bytes/mode đối chiếu transfer-manifest và staged blob; không sửa log/snapshot/CSV/checksum để thay nội dung. Target cache lịch sử `20261027-pg-review-r01/vm-source/scripts/common/__pycache__/environment.cpython-312.pyc` được giữ đúng byte vì manifest cũ tham chiếu, xử lý ignore tường minh riêng.

Stage theo allowlist, kiểm index blob/mode so với bytes nguồn cho mọi raw path, gồm các snapshot có .gitattributes lồng nhau; không renormalize, không git add toàn workspace. Các tệp đã giống main không tạo diff. Staging không tạo commit và không thay SHA nguồn thực thi đã nghiệm thu. Kết quả chi tiết nằm trong validation.json và staged-paths.txt.

Workspace gốc `/home/vuong/btl-hdh-cgroups-v2` giữ nguyên HEAD/nhánh/status và mọi tệp tracked/untracked được ghi trước thao tác; bao gồm target cache lịch sử bị ignore. original-workspace-before.json và original-workspace-preservation.json ghi phạm vi kiểm. Git metadata của checkout riêng độc lập, không dùng worktree metadata repo gốc.

## Việc còn lại và câu lệnh tiếp theo

Đây là checkout chuẩn bị để review, chưa phải human peer approval hoặc main đã tích hợp W2-W. Checkout nằm ở /tmp; dùng bản backup prepared checkout được bàn giao nếu phiên/thư mục tạm bị dọn. Cần recheck main nếu thay đổi trước push, review diff staged và commit/push/mở PR theo yêu cầu tiếp theo; không cần chạy lại VM cho thay đổi fixture thuần test.

Hãy review diff staged ở /tmp/vuong-w2-automated-checks-elcxkr7e trên nhánh test/vuong-w2-automated-checks, dựa trên results/raw/dai-vuong/20261028-w2-branch-preparation-r01/assessment.md và tests/automated/handoff/W2-W-PR.md. Xác minh main chưa có delta ảnh hưởng, đúng phạm vi W2-W và raw blobs/checksum nguyên byte. Nếu không có lỗi chặn, commit local rồi push nhánh và mở PR vào main bằng mô tả đã chuẩn bị, nhờ Việt/Phong review theo tài khoản đã xác minh; không merge. Bảo toàn workspace gốc, không chạy lại VM nếu không có thay đổi ảnh hưởng; có thể giao review độc lập phù hợp cho subagent. Cuối báo cáo viết câu lệnh cho bước tiếp theo theo kết quả thực tế.
