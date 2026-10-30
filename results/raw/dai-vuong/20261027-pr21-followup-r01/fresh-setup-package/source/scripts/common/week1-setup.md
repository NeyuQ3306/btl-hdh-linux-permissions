# W1-Q — Chuẩn bị môi trường tuần 1
Chủ phần: Minh Quyền. Reviewer: Đại Vương. Hạn nghiệm thu: 23/10/2026.

## 1. Lấy đúng phiên bản
PR chuyển đề tài #8 chưa merge tại thời điểm soạn 19/10. Trong repo đã clone:
```bash
git status --short
# Nếu có thay đổi, commit hoặc cất riêng trước khi switch.
git fetch origin
git switch feat/quyen-w1-env
bash scripts/check.sh
```
Dùng Ubuntu 24.04 LTS trong VM, tài khoản quản trị hiện tại có sudo.
Tạo snapshot VM trước khi chuẩn bị. Không chạy trên máy dùng chung/production.
Giữ repo trong home của tài khoản quản trị; chỉ dữ liệu demo nằm trong /srv.
Các tài khoản demo không cần quyền đọc repo.

## 2. Ghi bằng chứng môi trường
Chạy ở gốc repo, bằng tài khoản quản trị thường:
```bash
RUN_DIR="results/raw/minh-quyen/$(date +%Y%m%d-%H%M%S)-environment-r01"
mkdir -p "$RUN_DIR"
{
  date -Is
  git rev-parse HEAD
  git status --short
  cat /etc/os-release
  uname -r
  findmnt -T /srv -o TARGET,SOURCE,FSTYPE,OPTIONS
  id
} > "$RUN_DIR/metadata.txt"
script -q -e "$RUN_DIR/terminal.log"
```
Lệnh cuối mở shell ghi nhật ký. Thực hiện bước 3–4 trong shell này,
rồi gõ `exit` để kết thúc ghi. Không nhập mật khẩu vào lệnh hoặc in /etc/shadow.
Giữ RUN_DIR ở shell gốc; không cần export cho shell ghi log.

## 3. Chuẩn bị thủ công một lần
Đọc toàn bộ khối trước khi dán. Khối này chỉ tạo account và thư mục nền,
chưa tạo secret.txt/report.txt hoặc chạy ca của Việt/Phong.
Dừng nếu trùng bất kỳ user/group/path nào; không tự nhận tài khoản có sẵn là của demo.
Nếu lỗi giữa chừng, giữ log và quay lại snapshot sạch; không chạy lại bằng cách bỏ guard.
Không xóa account hiện có để giải quyết va chạm.

```bash
sudo bash <<'ROOT'
set -euo pipefail
export PATH=/usr/sbin:/usr/bin:/sbin:/bin
umask 077
base=/srv/hdh-permissions-demo
for cmd in getent useradd groupadd usermod passwd stat findmnt install cut id chmod; do
  command -v "$cmd" >/dev/null || { echo "Thiếu $cmd"; exit 1; }
done
[ -d /srv ] && [ ! -L /srv ] || { echo "/srv không hợp lệ"; exit 1; }
[ "$(stat -c %u /srv)" = 0 ] || { echo "/srv phải thuộc root"; exit 1; }
parent_mode=$(stat -c %a /srv)
(( (8#$parent_mode & 0022) == 0 )) || { echo "/srv cho group/other ghi"; exit 1; }
(( (8#$parent_mode & 0001) != 0 )) || { echo "/srv thiếu quyền x cho other"; exit 1; }
case "$(findmnt -n -o FSTYPE -T /srv)" in
  ext4|xfs|btrfs) ;;
  *) echo "Cần đĩa Linux ext4/xfs/btrfs của VM"; exit 1 ;;
esac
[ ! -e "$base" ] && [ ! -L "$base" ] || { echo "Trùng sandbox"; exit 1; }
for name in hdperm_alice hdperm_bob hdperm_outside hdperm_team; do
  for database in passwd group; do
    if getent "$database" "$name" >/dev/null; then
      echo "Trùng $database: $name"; exit 1
    else
      rc=$?
      [ "$rc" = 2 ] || { echo "Không truy vấn được $database"; exit 1; }
    fi
  done
done
[ -x /usr/sbin/nologin ] || { echo "Thiếu nologin"; exit 1; }
# Các thay đổi bắt đầu từ đây, sau khi toàn bộ kiểm tra va chạm đạt.
install -d -o root -g root -m 0755 "$base"
printf '%s\n' 'hdh-permissions-demo:manual-v1' > "$base/.hdperm-manifest"
chmod 0600 "$base/.hdperm-manifest"
groupadd hdperm_team
printf 'group %s %s\n' hdperm_team "$(getent group hdperm_team | cut -d: -f3)" >> "$base/.hdperm-manifest"
for actor in hdperm_alice hdperm_bob hdperm_outside; do
  useradd --no-create-home --user-group --shell /usr/sbin/nologin "$actor"
  passwd --lock "$actor"
  printf 'user %s %s %s\n' "$actor" "$(id -u "$actor")" "$(id -g "$actor")" >> "$base/.hdperm-manifest"
done
usermod -a -G hdperm_team hdperm_alice
usermod -a -G hdperm_team hdperm_bob
install -d -o root -g root -m 0755 "$base/private"
install -d -o root -g hdperm_team -m 2770 "$base/project"
install -d -o root -g hdperm_team -m 0770 "$base/shared"
printf '%s\n' 'complete' >> "$base/.hdperm-manifest"
echo "Đã chuẩn bị nền; tiếp tục kiểm tra bước 4."
ROOT
```

Manifest mode 0600 thuộc root lưu UID/GID thực tế, không chứa mật khẩu.
Đây là định dạng manual-v1; setup/reset tuần 2 phải xử lý chuyển đổi rõ ràng,
không mặc nhiên nhận mọi thư mục có cùng tên marker.
Không cấp sudo hoặc tạo mật khẩu đăng nhập cho ba account.

## 4. Kiểm tra trước khi bàn giao
```bash
sudo bash scripts/common/verify-week1-env.sh
echo "verify_exit=$?"
sudo -u hdperm_alice -- id
sudo -u hdperm_bob -- id
sudo -u hdperm_outside -- id
sudo -l -U hdperm_alice
sudo -l -U hdperm_bob
sudo -l -U hdperm_outside
```
Verifier trả 0 khi cấu hình nền đúng, 1 khi sai, 2 khi thiếu công cụ/quyền.
Đối chiếu ba lệnh sudo -l: account không được phép chạy lệnh bằng sudo.
Nếu chính sách sudo của VM cấp quyền ngoài dự kiến, dừng bàn giao và nhờ Vương kiểm tra;
verifier không tự phân tích toàn bộ chính sách sudoers.
Shell nologin không cản `sudo -u USER -- id`; không dùng `su - USER`.

Verifier không tạo dữ liệu, không thay quyền và không chứng minh P/G/D đã PASS.
Chỉ chạy kiểm tra nền trước scenario: shared phải 0770, sau demo sticky có thể 1770.
Không sửa mode để che lỗi; ghi trạng thái và trao đổi chủ scenario.

Sau khi gõ exit kết thúc shell ghi log, ở shell gốc:
```bash
sudo bash scripts/common/verify-week1-env.sh > "$RUN_DIR/states.txt" 2>&1
verify_rc=$?
printf 'environment_verify_exit=%s\n' "$verify_rc" > "$RUN_DIR/result.txt"
```
Đọc log trước khi commit; chỉ stage thư mục run này. Kết quả này là kiểm tra môi trường,
không điền PASS cho các ca P/G/D trong ma trận của Vương.

## 5. Bàn giao đúng người
| Người nhận | Quyền cung cấp | Cần người nhận trả lại |
|---|---|---|
| Việt | private/ 0755; project/ 2770; Alice/Bob trong team; interface v1 | Lệnh tạo fixture secret.txt/report.txt và manual P01–P04/G01–G03 |
| Phong | shared/ 0770; account và đường dẫn chung | Fixture riêng, lệnh traversal/sticky D01–D04; không đổi quyền /srv |
| Vương | SHA, metadata.txt, terminal.log, states.txt, result.txt | Xác nhận user/group, sudo policy, sandbox; ghi lỗi cụ thể |
| Khanh | Ubuntu/kernel/filesystem thật từ metadata và interface | Điền môi trường báo cáo sau khi Vương xác nhận |

Mẫu bàn giao: W1-Q → SHA/PR → đường dẫn run → exit code và kết quả quan sát
→ người nhận → vấn đề còn thiếu. Không ghi “đã xác nhận” thay người khác.

## 6. Điều kiện hoàn thành W1-Q
- [ ] VM Ubuntu 24.04 chạy thật, có metadata và log.
- [ ] Ba user khóa mật khẩu, không có sudo; nhóm đúng.
- [ ] Sandbox/root marker và các thư mục nền đúng; verifier exit 0.
- [ ] Việt/Phong xác nhận dùng được account/path, Vương review.
- [ ] PR được review theo CONTRIBUTING; chưa coi tuần 1 cả nhóm hoàn thành.
