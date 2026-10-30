# W2-Q — Giao diện đóng gói và thứ tự bàn giao tuần 2

Ngày 25/10/2026; hạn helper Quyền 26/10, scenario Việt/Phong 27/10, kiểm thử 29/10, chốt 30/10.
Trạng thái hiện tại: có bằng chứng VM theo cập nhật 26/10 bên dưới, chờ reviewer Đại Vương kết luận. Các mục kiểm tra ngày 25/10 là lịch sử.

## Cập nhật bàn giao ngày 26/10/2026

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
Main chưa tích hợp run.sh: Phong có PR #20 đã Ready/approve; Việt có PR #22 chờ xử lý review. Tích hợp sau đủ điều kiện.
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
