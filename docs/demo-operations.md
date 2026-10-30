# W3-Q — Chuẩn bị máy và thao tác demo

Nguồn chức năng nền: `547879598149187f46c1a93efda366c059311418`. Chạy trên Ubuntu VM demo đã quản lý; coordinator là user thường có sudo.
Các bước dưới là hướng dẫn cần chạy thật, chưa có log nghiệm thu W3.

## 1. Chuẩn bị checkout riêng
Trong repo hiện tại:
```bash
git fetch origin
git worktree add --detach "$HOME/hdh-demo-w3" 547879598149187f46c1a93efda366c059311418
cd "$HOME/hdh-demo-w3"
git rev-parse HEAD
git status --short
bash scripts/check.sh
```
Nếu đường dẫn worktree đã tồn tại, dùng checkout đó và đối chiếu SHA; không xóa/ghi đè để bỏ qua lỗi.
Kết quả cần đúng SHA nền, working tree sạch trước lượt kiểm. Sau khi ghi log có thể xuất hiện thư mục evidence chưa track; ghi đúng trạng thái thực tế.

Tắt VM bình thường rồi tạo snapshot trong VirtualBox tên `W3-baseline-5478795`; ghi thời điểm và tên VM thực tế vào biên bản. Snapshot giữ ngoài Git.
Mỗi máy có thể có tên VM khác nhau; không tự ghi đã tạo/restore khi chỉ mới dự định.

## 2. Kiểm tra nền và ghi log
Mở Terminal tại checkout riêng, xác thực trước khi ghi:
```bash
sudo -v
RUN_DIR="results/raw/minh-quyen/$(date +%Y%m%d-%H%M%S)-w3-readiness-r01"
mkdir -p "$RUN_DIR"
{
  date -Is
  git rev-parse HEAD
  git status --short
  id
  cat /etc/os-release
  uname -r
  findmnt -T /srv
} > "$RUN_DIR/metadata.txt"
script -q -e "$RUN_DIR/terminal.log"
```
Shell ghi log mở ra. Dùng môi trường demo có sẵn:
```bash
sudo bash scripts/setup.sh --adopt-w1
printf 'adopt_exit=%s\n' "$?"
sudo bash scripts/verify.sh
printf 'verify_exit=%s\n' "$?"
```
Dừng khi khác 0 hoặc thiếu đầu ra mong đợi; không chạy tiếp để che lỗi.
Adopt chỉ kiểm tra/nhận môi trường hợp lệ, không sửa cấu hình. Setup mới chỉ dùng trên VM thực sự chưa có sandbox/account; không dùng cho buổi diễn tập trên VM đang quản lý.
Nếu shared đang ở trạng thái sau scenario hợp lệ thì verify có thể nhận; không tự chmod dữ liệu lạ để ép qua guard.

## 3. Diễn tập thao tác
Coordinator chạy launcher không có sudo ở đầu:
```bash
bash scripts/run_demo.sh private
printf 'private_launcher_exit=%s\n' "$?"
bash scripts/run_demo.sh group-share
printf 'group_launcher_exit=%s\n' "$?"
bash scripts/run_demo.sh shared-dir
printf 'shared_launcher_exit=%s\n' "$?"
```
Launcher reset trước mỗi lượt, scenario tạo fixture và log riêng. Dừng nếu một lượt lỗi.
Buổi trình bày có thể chọn chạy riêng để giải thích từng tình huống. Khi kiểm thử luồng gộp, dùng riêng lệnh:
```bash
bash scripts/run_demo.sh all
printf 'all_launcher_exit=%s\n' "$?"
```
Không bắt buộc chạy cả ba lượt riêng và all trong mỗi buổi trình bày nếu quá thời lượng. Chốt một luồng sau tổng duyệt.
Chỉ đọc bằng chứng theo đường dẫn thật script in ra; kết quả P/G thường tự ghi dưới van-viet và D dưới the-phong, ghi đúng người thao tác trong metadata/biên bản.
`tests/automated/run_all.sh` là runner kiểm chứng/đọc lại bằng chứng hoặc thực thi `--execute pg|shared-dir` với đầu vào ghim; không có `--execute all`. Collector tích hợp có giao diện riêng do Vương bàn giao, không thay lệnh launcher.

Kết thúc:
```bash
sudo bash scripts/reset.sh
printf 'reset_exit=%s\n' "$?"
sudo bash scripts/verify.sh
printf 'verify_after_reset_exit=%s\n' "$?"
exit
```
`exit` đóng shell ghi log. Ở shell gốc:
```bash
(
  cd "$RUN_DIR" &&
  sha256sum metadata.txt terminal.log > SHA256SUMS &&
  sha256sum -c SHA256SUMS
)
```
Giữ raw log nguyên byte. Chưa commit khi phiên script còn mở. Khi bàn giao ghi thời lượng, các exit thực tế, đường dẫn scenario run và vấn đề còn lại; không tự gán PASS từ verify môi trường.

## 4. Nếu có lỗi trước hoặc trong demo
Giữ log và báo đúng chủ phần/Vương. Không hạ sysctl, bỏ sticky, chmod 777 hoặc xóa account/dữ liệu lạ để qua guard.
Reset chỉ chạy khi inventory hợp lệ và không có scenario đang chạy. Khi guard từ chối, dừng và đối chiếu lỗi; không dùng rm -rf trong sandbox.
Nếu cần phục hồi snapshot dự phòng, lưu log mới ra ngoài VM trước khi restore; ghi rõ nguồn snapshot và đây là lượt mới. Không coi restore là bước đã kiểm chứng khi chưa thử.
Video dự phòng và bản PDF slide cần mở được offline; kiểm chúng trong tổng duyệt, giữ ngoài repo nếu lớn.

## 5. Biên bản ba lượt
| Lượt | Ngày/người thao tác | SHA/dirty-state | Thời lượng | Scenario/run-dir | Reset/verify | Lỗi và xử lý |
|---|---|---|---|---|---|---|
| 1 | Chưa chạy | | | | | |
| 2 | Chưa chạy | | | | | |
| 3 | Chưa chạy | | | | | |

Vương tổng hợp kết quả tại results/summary/final.md sau khi chạy thật. Hạn 06/11; không yêu cầu VM thứ hai.
