# Chuẩn bị kiểm chứng launcher tích hợp W2-W — 28/10/2026

**READY_TO_RUN; VM integration NOT_RUN.** Gói chạy và verifier đã chuẩn bị, chưa có lượt launcher/reset/scenario nào được thực thi trong phiên này. Không có PASS tích hợp mới.

## Nguồn và phần đã làm

- Nguồn cố định: `9bf372426aa0d9455bad01308d2e48f2c3cdbca6`, root tree `fd96a32b471fd51f1da2b9fb09c974f059c8b22f`.
- Đã kiểm lại SHA256SUMS của toàn bộ hồ sơ bước 1 (411 tệp), source archive SHA256 `46397680830b512df8918e6c6914a4a7bc14fe49ca9ddd53b8f7e180c568e517`. Unit test giải nén source archive vào vùng tạm và kiểm HEAD/tree, 376 hash/mode, checkout sạch; thay byte launcher bị từ chối.
- Mã mới chỉ thuộc `tests/automated/integration/`: run.py, capture.py, verify.py, test_integration.py, README.md. Các adapter D/P/G gốc được tái sử dụng nguyên byte. Không thay run_all cũ hay mã Quyền/Việt/Phong.
- Collector ở ngoài checkout main. Gói mang nguyên source archive có .git gốc và manifest 376 tệp; không có overlay mã thực thi. Gói collector và hash từng tệp ghi trong `validation.json`, `package/PACKAGE-SHA256SUMS`; raw capture sau này giữ collector-source và checksum.
- 1 subagent được người dùng đồng ý: review độc lập hợp đồng rồi rà collector, chỉ đọc, không sửa/chạy VM. Đã tiếp thu lỗi sắp child theo tên folder khác múi giờ: dùng recorded_at ISO với offset; siết verifier dirty-state, coordinator, VM và filesystem. Không gửi nội dung lên GitHub.

## Kiểm tra và giới hạn truy cập

- 15 kiểm tra adapter cô lập đạt, không SKIP; log `isolated-tests.txt`. Bao gồm golden envelope tổng hợp tạm qua đóng tar và Archive thật, 11 ca x 2 dùng raw child lịch sử để kiểm hợp đồng; mutation thiếu child, sai SHA, sai actor, thay account/log cũ, reset còn fixture, sai sudo invocation, tái dùng child, đổi tree/mode, nguồn bị sửa, tar traversal/symlink và timestamp khác múi giờ đều bị từ chối.
- Các fixture tổng hợp chỉ ở RAM/thư mục tạm, không lưu thành bằng chứng VM. Chỉnh metadata trong fixture test không chỉnh bất kỳ log gốc nào. Đây là kiểm tra verifier mới, không phải chạy lại toàn bộ regression D/P/G.
- Python AST parse, bash -n và chạy package/run.sh --help đạt. Không gọi luồng thực thi từ --help.
- Trong sandbox: UID map `1000 0 1`, sudo bị no-new-privileges. Ngoài sandbox: tài khoản vuong UID1000, UID map `0 0 4294967295`, thuộc nhóm sudo, nhưng `sudo -n true` exit1: `sudo: a password is required`. Vì không có sudo tương tác và phiên này chưa xác minh snapshot VM, đã dừng trước setup/reset/launcher/scenario. Không yêu cầu gửi mật khẩu qua chat.

## Luồng gói VM

Verify ban đầu → launcher private → launcher group-share → launcher all lần 1 → reset lần 1 → reset lần 2 → launcher all lần 2 → verify cuối.

Launcher tự reset mỗi lượt. Hai all chứng minh khả năng chạy lại trên cùng nguồn; không chạy riêng thêm D hoặc fresh setup/adopt/mount/ancestor cũ. Snapshot có account hashes (không chứa nội dung shadow), named actor, manifest, full fixture inventory và sentinel; bảo toàn các log đã hash ở nguồn và history-root. Kiểm reset idempotent bằng snapshot sau hai reset. Source SHA/blob/mode phải giữ, chỉ cho dirty do log mới. Đối chiếu độc lập đủ 4P/3G/4D của mỗi all; exit launcher một mình không đủ.

Trạng thái hiện tại của launcher private/group-share/all, reset lặp và 11 ca tích hợp đều **NOT_RUN**. Bằng chứng D/P/G và guard cũ được giữ nguyên nguồn và kết quả, không chuyển sang SHA tích hợp. Những mục này chờ raw capture thật; chưa thể chốt W2-W.

## Lệnh chạy cho Vương

Tạo snapshot VM trước, mở Terminal VM bằng tài khoản vuong thường có sudo và chạy:

```bash
bash /home/vuong/btl-hdh-cgroups-v2/results/raw/dai-vuong/20261028-integrated-launcher-preparation-r01/package/run.sh \
  --snapshot-confirmed \
  --history-root /home/vuong/btl-hdh-cgroups-v2/results/raw
```

Nhập mật khẩu sudo tại Terminal. Gói tự kiểm checksum rồi giải nén vào thư mục mới `~/w2-integrated-*`, không đổi workspace gốc. Nếu sandbox không qua verify, giữ lỗi và dừng; không tự sửa fixture hoặc chạy adopt. Nếu chạy ở VM khác, chuyển `w2-integrated-vm-package-r01.tar.gz`, giải nén vào thư mục riêng và chạy `bash .../run.sh --snapshot-confirmed --history-root ...` với đúng đường dẫn raw logs hiện có trên VM đó.

Gửi file có đường dẫn được in sau dòng `Raw capture:` (`~/w2-integrated-*/capture.tar.gz`), kể cả khi lỗi. Raw `result.csv` giữ NOT_RUN vì chờ nghiệm thu; chỉ khi toàn bộ verification đạt mới có verified-result.csv/verified-results.json ngoài archive. Raw archive chứa đầy đủ đầu vào để kiểm chứng lại độc lập; không cần tin bảng verified có sẵn. Trường hợp dừng trước xác thực sudo có thể chưa có archive, khi đó gửi output lỗi Terminal.

Không push, mở PR hay tạo week-2 PASS trong bước chuẩn bị. Workspace gốc và toàn bộ bằng chứng cũ được kiểm hash/mode lại trong `workspace-preservation.json`; chỉ thêm thư mục integration mới và hồ sơ này. Chưa coi bước 2 hoàn tất cho tới khi đọc raw log VM.

## Câu lệnh tiếp theo sau khi chạy VM

Hãy tiếp tục bước 2 W2-W: tìm raw capture.tar.gz mới trong /home/vuong/w2-integrated-*/ hoặc đọc gói log VM tôi gửi, đối chiếu với /home/vuong/btl-hdh-cgroups-v2/results/raw/dai-vuong/20261028-integrated-launcher-preparation-r01/assessment.md và nguồn 9bf372426aa0d9455bad01308d2e48f2c3cdbca6. Kiểm checksum/collector/source SHA và dirty-state, launcher private/group-share, hai lượt all đủ 11 ca, reset lặp, coordinator/actor/errno/state/CSV và bảo toàn log cũ; xác minh độc lập, không chỉ tin bảng verified. Giữ log lỗi, chưa có bằng chứng giữ NOT_RUN; nếu có lỗi, ghi cách tái hiện và trả đúng chủ phần, không tự sửa mã của họ. Nếu đủ bằng chứng, ghi kết luận nghiệm thu tích hợp để chuẩn bị results/summary/week-2.md; chưa push hoặc mở PR. Nếu cần subagent, hỏi tôi trước, nêu nhiệm vụ và số lượng, chỉ gọi khi tôi đồng ý. Cuối báo cáo viết sẵn câu lệnh cho bước kế tiếp theo kết quả thực tế.
