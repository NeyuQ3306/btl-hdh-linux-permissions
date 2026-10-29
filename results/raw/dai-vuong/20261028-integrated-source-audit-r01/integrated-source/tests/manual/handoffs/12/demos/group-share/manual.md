# Demo group-share — Tuần 1

Người thực hiện: Văn Việt.
Phạm vi: G01–G03.

## 1. Điều kiện

- Môi trường đã được chuẩn bị theo scripts/common/week1-setup.md.
- project/ thuộc root:hdperm_team, mode 2770.
- Alice và Bob thuộc hdperm_team; Outside không thuộc nhóm.
- Kiểm chứng bằng sudo -u USER -- COMMAND.
- Không tự tạo/xóa user hoặc thay đổi thành viên nhóm.

## 2. Chuẩn bị fixture

Chỉ thực hiện khi report.txt chưa tồn tại; dừng nếu đã có tệp.

```bash
sudo bash <<'ROOT'
set -euo pipefail
file=/srv/hdh-permissions-demo/project/report.txt
[ ! -e "$file" ] && [ ! -L "$file" ] || {
  echo "report.txt da ton tai; dung de kiem tra"
  exit 1
}
install -o hdperm_alice -g hdperm_team -m 0660 /dev/null "$file"
ROOT

sudo -u hdperm_alice -- bash -c 'printf "Bao cao cua nhom\n" > /srv/hdh-permissions-demo/project/report.txt'
echo "fixture_write_exit=$?"
```

## 3. G01 — Bob đọc và sửa báo cáo

```bash
sudo -u hdperm_bob -- id
stat -c '%a %U %G %n' /srv/hdh-permissions-demo/project
sudo -u hdperm_bob -- stat -c '%a %U %G %n' /srv/hdh-permissions-demo/project/report.txt

sudo -u hdperm_bob -- cat /srv/hdh-permissions-demo/project/report.txt
echo "bob_read_exit=$?"
sudo -u hdperm_bob -- bash -c 'printf "Bob da cap nhat\n" >> /srv/hdh-permissions-demo/project/report.txt'
echo "bob_write_exit=$?"

sudo -u hdperm_bob -- cat /srv/hdh-permissions-demo/project/report.txt
sudo -u hdperm_bob -- stat -c '%a %U %G %n' /srv/hdh-permissions-demo/project/report.txt
```

Kỳ vọng: đọc/ghi exit 0; nội dung có dòng Bob thêm;
report.txt vẫn Alice:hdperm_team, mode 0660.

## 4. G02 — Outside bị chặn

```bash
sudo -u hdperm_outside -- id
stat -c '%a %U %G %n' /srv/hdh-permissions-demo/project
sudo -u hdperm_bob -- stat -c '%a %U %G %n' /srv/hdh-permissions-demo/project/report.txt
before_hash=$(sudo -u hdperm_bob -- sha256sum /srv/hdh-permissions-demo/project/report.txt)
printf 'before_hash=%s\n' "$before_hash"

sudo -u hdperm_outside -- bash -c 'cd /srv/hdh-permissions-demo/project'
echo "outside_cd_exit=$?"
sudo -u hdperm_outside -- cat /srv/hdh-permissions-demo/project/report.txt
echo "outside_read_exit=$?"

after_hash=$(sudo -u hdperm_bob -- sha256sum /srv/hdh-permissions-demo/project/report.txt)
printf 'after_hash=%s\n' "$after_hash"
test "$before_hash" = "$after_hash"
echo "content_unchanged_exit=$?"
stat -c '%a %U %G %n' /srv/hdh-permissions-demo/project
sudo -u hdperm_bob -- stat -c '%a %U %G %n' /srv/hdh-permissions-demo/project/report.txt
```

Kỳ vọng: cd và đọc bị Permission denied, exit khác 0.
Nội dung và quyền không đổi. Outside không có quyền x trên project/.

## 5. G03 — Tạo tệp với setgid và umask 0002

```bash
sudo -u hdperm_bob -- id
stat -c '%a %U %G %n' /srv/hdh-permissions-demo/project

sudo -u hdperm_bob -- bash -c '
  set -o noclobber
  umask 0002
  printf "umask="; umask
  printf "Tep moi cua Bob\n" > /srv/hdh-permissions-demo/project/bob-new.txt
'
echo "bob_create_exit=$?"

sudo -u hdperm_bob -- stat -c '%a %U %G %n' /srv/hdh-permissions-demo/project/bob-new.txt
sudo -u hdperm_bob -- cat /srv/hdh-permissions-demo/project/bob-new.txt
stat -c '%a %U %G %n' /srv/hdh-permissions-demo/project
```

Kỳ vọng: tạo exit 0; tệp thuộc hdperm_bob:hdperm_team,
mode 0664; thư mục vẫn 2770.
noclobber ngăn ghi đè nếu tệp thử nghiệm đã tồn tại.

## 6. Đối chiếu umask 0022

```bash
sudo -u hdperm_bob -- bash -c '
  set -o noclobber
  umask 0022
  printf "umask="; umask
  printf "Tep doi chieu\n" > /srv/hdh-permissions-demo/project/bob-umask0022.txt
'
echo "create_exit=$?"
sudo -u hdperm_bob -- stat -c '%a %U %G %n' /srv/hdh-permissions-demo/project/bob-umask0022.txt
```

Kỳ vọng: mode 0644, group vẫn hdperm_team.
Setgid giúp kế thừa nhóm; quyền ghi của nhóm phụ thuộc mode tạo và umask.

## 7. Bằng chứng thực nghiệm

Thư mục: results/raw/van-viet/20261021-202557-group-share-r01/
- metadata.txt: SHA phiên bản chạy.
- terminal.log: lệnh và kết quả thực tế.

Đã quan sát:
- G01: Bob đọc và ghi exit 0, nội dung được cập nhật.
- G02: Outside cd/đọc exit 1; hash nội dung không đổi.
- G03: Bob tạo exit 0, tệp 0664 thuộc hdperm_team.
- Đối chiếu: umask 0022 tạo tệp 0644, vẫn thuộc hdperm_team.

Chờ reviewer đối chiếu log; chưa thay thế xác nhận review của nhóm.
