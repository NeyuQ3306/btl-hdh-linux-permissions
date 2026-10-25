# W2-Q — Giao diện đóng gói và thứ tự bàn giao tuần 2

Ngày 25/10/2026; hạn helper Quyền 26/10, scenario Việt/Phong 27/10, kiểm thử 29/10, chốt 30/10.
Trạng thái: bản triển khai để review; chưa nghiệm thu setup/reset/launcher trên VM. Reviewer W2-Q: Đại Vương.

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
Hiện main chưa có run.sh của Việt/Phong; Phong có draft #20, không tự merge hoặc sửa phần Phong.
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

## 4. Kiểm tra đã làm và còn thiếu

Cục bộ: 7 kiểm thử isolated reset/guard/khóa đạt; Bash syntax và Python AST/CLI help được kiểm tra. Kiểm thử dùng thư mục tạm và UID của host, không gọi /srv, useradd, sudo hoặc scenario VM.
Chưa chạy setup mới/adopt/actor thật/launcher đủ ba scenario trên Ubuntu VM; chưa xác nhận hai lượt nghiệm thu W2-Q. Không công bố phần W2-Q hoàn tất nghiệm thu trước Vương review và log VM.

Lưu bằng chứng VM dưới results/raw/minh-quyen/<timestamp>-w2-environment-r01/, gồm metadata SHA/dirty-state/OS/id, terminal.log, state trước/sau, exit code và checksum. Giữ lượt lỗi; không ghi đè log W1.

