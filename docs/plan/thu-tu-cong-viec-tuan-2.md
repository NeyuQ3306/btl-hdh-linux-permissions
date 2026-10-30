# W2-Q — Giao diện đóng gói và thứ tự bàn giao tuần 2

## Chốt tuần 2 — 30/10/2026

**ĐÃ CHỐT tuần 2 theo yêu cầu trực tiếp của trưởng nhóm Minh Quyền**, sau khi #23 được tích hợp tại `6ee91cf1569e4c248f9b18e2e9d0982b02e6552b`.
Môi trường, ba scenario, runner/bằng chứng và tài liệu W2 đã vào main qua #20/#21/#22/#23/#24/#25/#26/#27.
Đối chiếu nguồn cuối giữ nguyên 31/31 blob/mode scripts/demos so với nguồn VM `9bf3724`; đây là đối chiếu nguồn, không phải lượt VM mới.
Kết quả VM Vương ngày 28/10: 4 private + 3 group-share + 11 all-r01 + 11 all-r02 = 29 kết quả của 11 mã ca; reset hai lượt baseline giống nhau, verify đầu/cuối đạt.
Phạm vi một VM; tiêu chí VM thứ hai đã bỏ theo quyết định #27, không ghi thành đã kiểm chứng hai máy.
Tài liệu/slide: Việt approve P/G tại 1c7dd04, Phong approve D/chung tại 2d2089d. Review slide dựa trên PNG; chưa xác minh độc lập PDF/ZIP đồng nhất với ảnh. Hoàn thiện bản xuất, tổng duyệt và gói nộp thuộc tuần 3.
Xem [biên bản chốt](bien-ban-chot-tuan-2-20261030.md).
Các trạng thái “chưa chốt/chờ merge” dưới đây là lịch sử theo thời điểm, được thay thế bởi cập nhật này.


## Quyết định phạm vi tuần 2 — 29/10/2026

Trưởng nhóm Minh Quyền thống nhất bỏ tiêu chí VM thứ hai để tập trung hoàn thiện và chốt bài. Vương/Khanh không còn nhiệm vụ chạy VM thứ hai như điều kiện nghiệm thu tuần 2.
Giữ kết luận kiểm thử trên một VM Vương và bằng chứng fresh setup trên clone Quyền theo nguồn/phạm vi riêng; chưa xác nhận tái lập trên môi trường độc lập thứ hai. Bỏ tiêu chí không tạo thêm kết quả PASS hoặc biến lượt chưa chạy thành đã đạt.
Vẫn yêu cầu đủ 11 ca, launcher/reset lặp, review kỹ thuật, đối chiếu nguồn cuối và tài liệu khớp bằng chứng. #24/#25 đã merge; còn review/tích hợp #26 (đối chiếu sau merge) và #23 (tài liệu Khanh) trước quyết định chốt.
Các mốc cũ nhắc VM thứ hai bên dưới là lịch sử kế hoạch đã được thay thế bởi quyết định này.


Ngày 25/10/2026; hạn helper Quyền 26/10, scenario Việt/Phong 27/10, kiểm thử 29/10, chốt 30/10.
Trạng thái hiện tại xem cập nhật 28/10 dưới đây. Các trạng thái chờ ngày 25–26/10 được giữ để truy vết và đã được thay thế.

## Trạng thái và việc tiếp theo — 28/10/2026

Nguồn main tích hợp: `9bf372426aa0d9455bad01308d2e48f2c3cdbca6`. Chưa chốt tuần 2.

| Người | Đã hoàn thành / nguồn | Việc tiếp theo |
|---|---|---|
| Quyền | #21 Vương approve tại 75e1edc, merge 5bdb03e; tích hợp #20/#22 sau review và CI | Tích hợp #24/#23 khi đủ review; đối chiếu main cuối và lập biên bản sau nghiệm thu |
| Việt | #22 approve 93c0865; sáu CSV phục hồi đúng checksum; merge 9bf3724 | Review helper chung/P-G của #24 và tài liệu P/G #23 |
| Phong | #20 Vương approve d938e82, merge 7a668f3; approve #24 phạm vi D/collector tại c99c800 | Review lại delta D và slide #23 tại 8ea2f63 |
| Vương | #24 tại c99c800: runner, ma trận, bảng tuần 2 và bằng chứng VM tích hợp; Phong đã approve | Xử lý review Việt, bàn giao; đối chiếu main sau merge, chỉ tái kiểm phần bị ảnh hưởng |
| Khanh | #23 tại 8ea2f63: sửa báo cáo, Q&A, demo-script và cập nhật slide | Cập nhật theo kết quả #24, sửa mô tả adopt, xin Việt/Phong review lại; hoàn thiện tài liệu theo phạm vi một VM |

Bằng chứng fresh setup Quyền mới:
`results/raw/minh-quyen/20261028-131444-498692-fresh-setup-r01/`.
Vương approve tại review 5679137059: 17 Git blob/16 checksum khớp, source snapshot/provenance, argv và danh tính/filesystem cùng lượt; setup/verify/state exit 0.
Đây là clone đã dọn riêng môi trường demo; không dùng làm chứng nhận VM thứ hai độc lập.

Kết quả Vương bàn giao ở [#24](https://github.com/NeyuQ3306/btl-hdh-linux-permissions/pull/24):
private 4 PASS, group-share 3 PASS, all-r01 và all-r02 mỗi lượt 11 PASS.
Tổng 29 kết quả của 11 mã ca; hai reset exit 0, baseline giống nhau, verify đầu/cuối exit 0.
Nguồn thực thi là main 9bf3724; chưa coi commit đóng gói c99c800 là nguồn scenario mới đã chạy.
Phong đã approve phần D/collector; còn Việt review P/G. Người cập nhật tài liệu chưa tái nghiệm thu toàn bộ gói mới.
Gói capture gốc và dẫn xuất có recovery-provenance như mô tả #24; giữ giới hạn từng bằng chứng.

Thứ tự hiện tại:
1. Việt hoàn tất review #24; Vương xử lý lỗi nếu có.
2. Quyền đồng bộ main, kiểm tra delta/CI và tích hợp #24 khi đủ review; Vương đối chiếu nguồn cuối.
3. Khanh cập nhật báo cáo/slide theo kết quả đã xác nhận; Việt/Phong review #23 cả Markdown và slide.
4. Vương/Khanh hoàn thiện bàn giao số liệu và tài liệu trên phạm vi một VM; bỏ bước nghiệm thu VM thứ hai theo quyết định 29/10.
5. Quyền cập nhật biên bản chốt khi đủ bằng chứng và xác nhận; hạn tuần 2 là 30/10.
Tuần 3 tổng duyệt ít nhất ba lượt, giới hạn mỗi lượt 10 phút; 9 phút là mục tiêu chưa đo.

#24 chưa đủ review để merge; #23 còn Request changes cũ và chưa có kết luận lại trên head mới.
Không tự duyệt tài liệu Quyền; cập nhật này cần Đại Vương review theo CONTRIBUTING.

## Lịch sử bàn giao ngày 26/10/2026

W2-Q đã có bằng chứng VM, chờ Đại Vương kết luận review; chưa nghiệm thu toàn bộ tuần 2.

- Code môi trường: 05127aa. Hai P2 mount/ancestor đã được Vương tái kiểm; hai test mount thật đạt theo review 5643924467.
- Theo review Vương 5644065090 và 5644136265: adopt/verify/helper thật, reset hai lượt và launcher shared-dir đạt trên VM; account hashes, sentinel và 279 tệp lịch sử được bảo toàn trong phạm vi theo dõi. Nguồn kết hợp W2-Q 05127aa với shared-dir d938e82; không phải lượt launcher all.
- Bằng chứng Quyền: results/raw/minh-quyen/20261026-003640-w2-fresh-demo-clone-r02/. Nguồn chạy 05127aa, commit đóng gói b8a37a6; setup tạo mới và verify exit 0, bốn checksum khớp. Đây là Full Clone đã dọn account/group/sandbox demo, không phải Ubuntu cài mới hoặc nghiệm thu VM thứ hai độc lập.
- PR #20 của Phong đã Ready và Vương approve tại d938e82. PR #22 của Việt tại b277c5f đã bàn giao P/G; review Quyền phát hiện sáu result.csv trên GitHub bị đổi CRLF thành LF, không khớp checksum. Chờ Việt khôi phục byte gốc và bảo vệ khỏi chuẩn hóa newline; chưa duyệt PR #22.
- Còn: Vương kết luận #21; Việt sửa gói bằng chứng #22; Quyền tích hợp sau review; Vương bàn giao run_all.sh và xác nhận 11 ca/launcher all/reset trên nguồn chung; Vương cùng Khanh nghiệm thu VM thứ hai. Khanh cập nhật báo cáo, slide, kịch bản 9 phút và Q&A.

Các kết quả lịch sử bên dưới giữ nguyên nguồn/phạm vi; không gán PASS cho bản tích hợp chưa chạy.

## 1. Chạy trên VM Ubuntu

Từ gốc repo, dùng tài khoản điều phối có sudo. Giữ snapshot VM trước lượt nghiệm thu.

```bash
# VM mới, chưa có sandbox/account: tạo bằng khối W1 đã review.
sudo bash scripts/setup.sh
# VM W1 hiện có hoặc lượt setup thứ hai: nhận rõ môi trường đã quản lý.
sudo bash scripts/setup.sh --adopt-w1
sudo bash scripts/verify.sh
sudo bash scripts/reset.sh
sudo bash scripts/reset.sh
# Chỉ sau khi run.sh tương ứng được bàn giao trong cùng checkout:
bash scripts/run_demo.sh private
bash scripts/run_demo.sh group-share
bash scripts/run_demo.sh shared-dir
bash scripts/run_demo.sh all
```

Launcher kiểm tra đủ run.sh trước khi reset; thiếu scenario thì dừng, không báo chạy thành công.
Cập nhật 28/10: main đã có đủ ba run.sh qua #20/#22. Các lượt all mới được bàn giao tại #24; xem phạm vi review ở đầu tài liệu.
Không dùng manual nguyên khối ngay sau một lượt scenario chưa reset vì fixture có guard tồn tại.
Setup không tự reset dữ liệu có sẵn. Nếu tạo mới lỗi giữa chừng, giữ log và phục hồi snapshot; không xóa account để chạy tiếp.

## 2. Hợp đồng chung v1 của W2-Q

- Giữ nguyên account/group/path và manifest `.hdperm-manifest` manual-v1, root:root 0600, một hardlink. Không đổi marker, không tự nhận account trùng tên.
- Setup môi trường tồn tại yêu cầu --adopt-w1; validate UID/GID, nologin, khóa mật khẩu, nhóm và sudo policy. Không tự sửa account đang sai cấu hình.
- Reset kiểm tra toàn bộ inventory trước khi xóa fixture; chỉ chấp nhận đúng tên/nội dung/owner/group/mode trong `specs()`. Symlink, hardlink, mount khác thiết bị, dữ liệu lạ hoặc nội dung chưa thống nhất đều bị từ chối. Khôi phục mode thư mục nếu từ chối; giữ tệp gốc.
- Reset đưa private 0755, project 2770, shared 0770, traversal (nếu có) 0770; xóa các fixture đã nhận diện để scenario tự tạo theo expected. Không tạo secret/report sẵn, không xóa traversal. Không xóa log, account hoặc nhóm.
- Khi scenario thêm fixture/nội dung mới, báo Quyền mở rộng catalog trước; không bỏ guard để chạy tiếp. Catalog hiện hỗ trợ đúng nội dung manual W1 và draft D của Phong #20.
- Setup mới dùng khóa flock trên /srv. Reset/verify/launcher dùng flock trên descriptor gốc sandbox; reset lấy thêm flock shared để không chạy chồng draft Phong #20. Khóa nonblocking: đang bận thì dừng.
- Launcher giữ khóa gốc toàn bộ lượt, reset một lần, gọi run.sh dưới tài khoản điều phối ban đầu; chính scenario chuẩn bị bằng sudo và phép thử chạy user thường. Chạy scenario tuần tự; không tự gọi reset.sh từ run.sh vì sẽ tranh khóa đang giữ. Scenario độc lập phải phối hợp khóa với Quyền trước nghiệm thu.
- Helper Bash: `source "$REPO/scripts/common/actor.sh"`, `hdperm_actor hdperm_bob COMMAND [ARG...]` (ví dụ `hdperm_actor hdperm_bob cat /srv/hdh-permissions-demo/project/report.txt`). Không có dấu -- bắt buộc giữa actor và lệnh; đối số sau actor là argv của lệnh. Chỉ nhận ba tên hdperm_; id ghi stderr, stdout giữ output thao tác; bảo toàn exit code denial. Caller gọi sudo -v trước khi ghi log; tránh set -e làm dừng khi denial đúng dự kiến.
- Python adapter của Phong có thể giữ sudo -n -u và JSON errno hiện tại; cùng quy tắc fresh identity. Không bắt scenario đổi sang shell nếu mất errno/state. Đây là bàn giao để Phong/Vương xác nhận, chưa ghi nhận đã được các bạn đồng ý.
- Log do scenario/test runner tạo theo evidence-format.md; setup/reset in kết quả và lỗi để người kiểm thử ghi transcript, không tự tạo PASS P/G/D. Base lock không bảo vệ trước quản trị viên can thiệp hoặc tiến trình cố ý sửa dữ liệu; demo tuần tự trong VM.

## 3. Thứ tự công việc cả nhóm

| Bước | Người | Công việc / đầu ra | Điều kiện chuyển bước |
|---|---|---|---|
| 1 — ngay, 25–26/10 | Quyền | PR W2-Q: setup/reset/verify/launcher, helper, giao diện và catalog | Vương đọc code; Việt/Phong phản hồi fixture/helper |
| 2 — song song từ bản PR | Vương | Review W2-Q và draft #20; chốt expected/CSV/khóa; chuẩn bị run_all.sh | Ghi lỗi tái hiện; không approve VM khi chưa chạy |
| 2 — song song | Việt | run.sh private/group-share; dùng helper/định danh mới, báo thêm fixture cho reset | PR P/G cho Quyền review; chưa dùng PASS W1 làm W2 |
| 2 — song song | Phong | Sửa NOT_RUN evidence_path trong #20; phối hợp adapter/khóa, cập nhật nhánh | Vương review D; log CLI hai lượt trên VM |
| 2 — không chờ code xong | Khanh | Báo cáo và 6–7 slide nháp theo W1; chuẩn bị chỗ ảnh W2 | Chỉ đưa ảnh/kết quả W2 sau Vương xác nhận |
| 3 — 26–28/10 | Quyền + Vương | Chạy setup mới, nhận W1, reset hai lượt; thử symlink/hardlink/trùng account/dữ liệu lạ, giữ log theo SHA | Sửa lỗi, chạy lại ca bị ảnh hưởng; Vương xác nhận W2-Q |
| 4 — 27–29/10 | Vương + Việt/Phong | Đủ 11 ca tự động, denial đúng nguyên nhân, trạng thái và log; run_all.sh | P/G và D review đúng người; tích hợp từng PR đủ điều kiện |
| 5 — 28–29/10 | Vương + Khanh | VM thứ hai làm từ README, reset và chạy lặp; Khanh ghi vướng | Log gắn SHA nguồn; người khác tái lập được |
| 6 — 29–30/10 | Quyền | Tích hợp, kiểm tra bản chung; cập nhật tiến độ/biên bản W2 | Vương xác nhận nguồn cuối, không còn bug chặn |
| 7 — trước chốt 30/10 | Khanh + Việt/Phong | Cập nhật kịch bản 9 phút, Q&A, báo cáo/slide theo nguồn đã xác nhận | Review kỹ thuật, tài liệu khớp code/log |

Không chờ tuần tự toàn bộ: Việt/Phong/Vương có thể phát triển từ nhánh W2-Q để phản hồi giao diện; chỉ nghiệm thu trên nguồn commit cụ thể. Không push main hoặc tự duyệt phần của mình.

## 4. Lịch sử kiểm tra trước các lượt VM ngày 25–26/10

Cục bộ: 7 kiểm thử isolated reset/guard/khóa đạt; Bash syntax và Python AST/CLI help được kiểm tra. Kiểm thử dùng thư mục tạm và UID của host, không gọi /srv, useradd, sudo hoặc scenario VM.
Chưa chạy setup mới/adopt/actor thật/launcher đủ ba scenario trên Ubuntu VM; chưa xác nhận hai lượt nghiệm thu W2-Q. Không công bố phần W2-Q hoàn tất nghiệm thu trước Vương review và log VM.

Lưu bằng chứng VM dưới results/raw/minh-quyen/<timestamp>-w2-environment-r01/, gồm metadata SHA/dirty-state/OS/id, terminal.log, state trước/sau, exit code và checksum. Giữ lượt lỗi; không ghi đè log W1.


## Cập nhật sau review Vương — 25/10/2026

Hai P2 tại 26f47f0 đã sửa trong code, chờ Vương review lại:
- regular file và thư mục scenario/traversal phải cùng device và mount ID với descriptor cha. Chặn cả bind mount cùng thiết bị trước vòng unlink; không tự unmount hoặc xóa dữ liệu để chạy tiếp. Không đọc được mount ID thì dừng.
- Root và mọi ancestor phải root-owned, không group/other-writable và có other-x. Validate còn dùng tiến trình sudo -n -u từng actor để kiểm tra test -x trên sandbox/private, không tự chmod ancestor khi sai.

12 kiểm thử isolated reset/guard/ancestor đạt. Hai test mount thật trong test_mount_reset.py bị SKIP theo lớp vì host không tạo được user/mount namespace (0 test mount thực thi); không coi SKIP là PASS. Vương tái lập trên Ubuntu hỗ trợ namespace:

```bash
python3 scripts/common/test_environment.py
python3 scripts/common/test_mount_reset.py
```

Test isolated cần UID 0; nếu chạy bằng coordinator không có root sẽ SKIP. Có thể dùng user namespace root nếu VM hỗ trợ. Test mount chỉ dùng cây tạm trong namespace riêng, không đổi /srv/account.

Bằng chứng VM Quyền đã có: results/raw/minh-quyen/20261025-190409-w2-environment-r01/, nguồn 39a0253; commit đóng gói 26f47f0. Transcript ghi adopt W1, verify trước/sau và reset hai lượt exit 0, mode cuối 0755/2770/0770; 4 checksum khớp. Giữ lỗi paste đầu phiên và raw bytes. Không có snapshot trước–sau đủ để chứng minh độc lập bảo toàn toàn bộ log/account/dữ liệu.
Bằng chứng đó thuộc code trước bản sửa P2, không gán lại cho code mới. Cần kiểm tra lại adopt/verify/reset sau sửa, mount/ancestor guard trên VM và Vương review. Vẫn thiếu setup VM sạch, actor/helper thật, launcher với scenario thật, nghiệm thu VM thứ hai. Các mô tả thiếu VM ở mục 4 trên là lịch sử trước run này.
