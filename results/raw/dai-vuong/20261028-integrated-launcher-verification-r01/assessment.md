# Nghiệm thu launcher tích hợp W2-W — 28/10/2026

**ACCEPTED.** Lượt VM Vương lúc 21:30:26–21:31:08 ngày 28/10/2026 (UTC+7) đủ bằng chứng cho launcher private/group-share, hai lượt launcher all đủ 11 ca và reset lặp trên nguồn `9bf372426aa0d9455bad01308d2e48f2c3cdbca6`. Phân tích này chỉ đọc bằng chứng; không chạy lại VM.

## Lỗi NOT ACCEPTED ban đầu và cách khắc phục

Lỗi `checksum target missing: integrated-main-9bf3724.tar.gz` do collector Vương: `snapshot_collector` cũ sao chép package nhưng loại `*.tar.gz`, trong khi giữ `PACKAGE-SHA256SUMS` tham chiếu archive nguồn. `Archive` kiểm mọi nested manifest và dừng trước bước đối chiếu scenario. Đây là lỗi đóng gói collector, không phải lỗi của setup/reset/launcher/scenario.

Gói gốc `/home/vuong/w2-integrated-rf1ingqr/capture.tar.gz` được giữ nguyên, SHA256 `7e74d7629ce027d73665530fa76030ec2987d084a532d7f739955f0fa2357de3`. Bản nguyên byte nằm tại `capture-original.tar.gz` trong hồ sơ này. Đã xác minh outer manifest gốc, mọi tệp collector hiện hữu và các bằng chứng thực thi.

Tạo gói dẫn xuất mới `capture-supplemented-r01.tar.gz`: thêm đúng `collector-source/integrated-main-9bf3724.tar.gz` từ nguồn đã chốt, SHA256 `46397680830b512df8918e6c6914a4a7bc14fe49ca9ddd53b8f7e180c568e517`; thêm recovery-provenance và tạo outer manifest mới. Giữ nguyên bytes của 116 member gốc ngoài outer manifest. Không sửa log/CSV/metadata/snapshot/manifest con lịch sử, không sửa raw result.csv NOT_RUN, không giả lập lượt chạy mới. Chi tiết tại `recovery-provenance.json`, `original-root-manifest.txt`, `preservation.json`.

Verifier gốc không bị nới lỏng: chạy trên gói dẫn xuất đã đủ dependency và chấp nhận toàn bộ bằng chứng. Archive nguồn bổ sung chỉ sửa thiếu sót capture; nguồn chạy đã có snapshot/hash, Git HEAD/tree và dirty-state trong log VM từ đầu.

## Kết quả đã xác minh độc lập

| Đường thực thi | Kết quả |
|---|---|
| Launcher private | 4/4 P PASS |
| Launcher group-share | 3/3 G PASS |
| Launcher all-r01 | 4 P + 3 G + 4 D = 11/11 PASS mới |
| Reset lần 1 → lần 2 | Hai exit0, inventory/mode đúng baseline, snapshot sau hai lần giống nhau |
| Launcher all-r02 sau reset lặp | 11/11 PASS mới |
| Verify môi trường đầu/cuối | exit0; không xem riêng verify là scenario PASS |

Tổng 29 kết quả ca trong 8 child run, tương ứng 11 mã ca duy nhất. Không tính 29 mã ca độc lập. Các launcher/reset/verify được ghi đúng argv/cwd/start/end/stdout/stderr/exit, mọi step exit0; chỉ lấy thư mục mới phát sinh cho mỗi lệnh và không dùng lại child giữa các lượt.

Danh tính: coordinator vuong UID1000, actor thường đúng UID/GID/supplementary groups từ anchor; các thao tác denial đối chiếu errno/exit, không chỉ chuỗi lỗi. Đối chiếu nguồn snapshot, syscall/event/state trước–giữa–sau, owner/content/hash/inode/mode, CSV và checksum bằng adapter D/P/G đã pin. D vẫn có protected_regular=2, khôi phục Alice sau D03 và owner Bob trước delete trong D04.

Môi trường: Ubuntu 24.04, VirtualBox (`oracle`), `/dev/sda2` ext4. 9 source check có HEAD/root tree đúng, hash/mode 376 tệp không đổi; dirty-state chỉ có log mới. Đã đọc lại nguồn giữ ở `/home/vuong/w2-integrated-rf1ingqr/source` sau lượt chạy: 376/376 hash/mode vẫn đúng. Collector nằm ngoài checkout, không có overlay vào nguồn thực thi.

15 snapshot độc lập root chỉ đọc cho account hashes, actor mapping, manifest, directory identity, full sandbox inventory và sentinel ngoài sandbox. Account databases, manifest, mapping/nhóm actor, directory identity và sentinel giữ nguyên trong phạm vi đo. 1.143 tệp lịch sử ở source và history-root đã hash trước/sau không đổi. Không suy rộng thành kiểm tra mọi dữ liệu trên VM.

`verified-results.json` ghi kết quả độc lập từng bước; `result.csv` là 11 ca nguồn chung từ all-r02, với đường dẫn bằng chứng trong gói dẫn xuất. `all-r01-result.csv`, `private-result.csv`, `group-share-result.csv` giữ đối chiếu riêng. Các bảng này được tạo mới sau nghiệm thu; raw CSV gốc giữ nguyên cả trạng thái pending NOT_RUN của capture trước verifier.

Các kết quả D/P/G và guard đã đạt trước đây tiếp tục là bằng chứng lịch sử tại nguồn riêng. Chỉ các child VM trong lượt 28/10 trên đây được gọi là PASS tích hợp mới. Không chạy lại fresh setup/adopt, mount/ancestor hay VM thứ hai.

## Sửa collector và kiểm tra

Chỉ sửa `tests/automated/integration/run.py`, `test_integration.py`, README của phần Vương: snapshot giữ archive nguồn, kiểm dependency theo PACKAGE-SHA256SUMS ngay sau sao chép. Không thay `verify.py`, adapter D/P/G hoặc mã tác giả khác.

17 kiểm tra cô lập đạt (15 kiểm tra trước và 2 regression cho thiếu archive/mismatch dependency), không SKIP; log `isolated-tests-r02.txt`. Regression dương đóng tar và dùng Archive thật xác nhận nested manifest đầy đủ; regression âm từ chối dependency sai hash. Đây là test collector, không phải chạy VM mới. Bản sửa được đóng gói riêng `package-r02/` và `w2-integrated-vm-package-r02.tar.gz`; bash -n, AST parse và checksum/--help đạt. Không sửa package-r01 hay hồ sơ chuẩn bị cũ. **Không cần chạy package-r02 để nghiệm thu lại lượt vừa rồi.**

## Bước tiếp theo

Kiểm chứng nguồn tích hợp và runner/launcher chung đã đủ bằng chứng. Tiếp tục bàn giao W2-W: hoàn thiện `results/summary/week-2.md`, phân biệt nguồn/bằng chứng mới và lịch sử, ghi lỗi collector đã xử lý cùng giới hạn. Sau đó chuẩn bị đúng phạm vi nhánh `test/vuong-w2-automated-checks`, peer review Việt/Phong và Quyền tích hợp theo bước bàn giao. Chưa push hoặc mở PR trong lượt xử lý này.

## Câu lệnh cho bước tiếp theo

Hãy thực hiện bước bàn giao W2-W: hoàn thiện results/summary/week-2.md trong repo /home/vuong/btl-hdh-cgroups-v2, dựa trên /home/vuong/Documents/hdh_vuong_week2.md và results/raw/dai-vuong/20261028-integrated-launcher-verification-r01/assessment.md. Dùng nguồn tích hợp 9bf372426aa0d9455bad01308d2e48f2c3cdbca6, ghi đủ 11 ca đã nghiệm thu, launcher private/group-share, hai lượt all, reset lặp, nguồn bằng chứng mới/tái sử dụng, môi trường, lỗi collector và giới hạn đã xác nhận. Bảo toàn mọi log/manifest/checksum cũ, không chạy lại VM khi không có thay đổi ảnh hưởng. Chuẩn bị danh sách tệp và nội dung PR W2-W để review, chỉ trong phần Vương; chưa push hoặc mở PR. Nếu cần subagent, hỏi tôi trước và nêu nhiệm vụ/số lượng. Cuối báo cáo viết sẵn câu lệnh cho bước tiếp theo phù hợp kết quả thực tế.
