# Demo private — Tuần 1

Người thực hiện: Văn Việt.
Phạm vi: P01–P04; thao tác kiểm chứng bằng tài khoản thường qua sudo -u.

## 1. Điều kiện

- Môi trường đã được chuẩn bị theo scripts/common/week1-setup.md.
- Sandbox /srv/hdh-permissions-demo thuộc root:root, mode 0755.
- private/ thuộc root:root, mode 0755 để Bob đi qua được.
- Alice và Bob thuộc nhóm hdperm_team.
- Không chạy lại khối tạo user/group khi môi trường đã tồn tại.
- Nội dung secret.txt chỉ là dữ liệu giả phục vụ demo.

## 2. Chuẩn bị fixture

Chỉ thực hiện khi chưa có secret.txt; dừng nếu tệp đã tồn tại để tránh ghi đè.

```bash
sudo bash <<'ROOT'
set -euo pipefail
file=/srv/hdh-permissions-demo/private/secret.txt
[ ! -e "$file" ] && [ ! -L "$file" ] || {
  echo "secret.txt da ton tai; dung de kiem tra"
  exit 1
}
install -o hdperm_alice -g hdperm_alice -m 0600 /dev/null "$file"
ROOT
```

## 3. P01 — Alice đọc và ghi tệp 0600

```bash
sudo -u hdperm_alice -- id
stat -c '%a %U %G %n' /srv/hdh-permissions-demo/private/secret.txt
sudo -u hdperm_alice -- bash -c 'printf "Du lieu bi mat cua Alice\n" >> /srv/hdh-permissions-demo/private/secret.txt'
echo "write_exit=$?"
sudo -u hdperm_alice -- cat /srv/hdh-permissions-demo/private/secret.txt
echo "read_exit=$?"
stat -c '%a %U %G %n' /srv/hdh-permissions-demo/private/secret.txt
```

Kỳ vọng: ghi và đọc đều exit 0; mode vẫn 0600, owner là Alice.

## 4. P02 — Bob bị từ chối đọc và ghi tệp 0600

```bash
sudo -u hdperm_bob -- id
sudo -u hdperm_bob -- test -x /srv/hdh-permissions-demo/private
echo "parent_traverse_exit=$?"
stat -c '%a %U %G %n' /srv/hdh-permissions-demo/private/secret.txt
before_hash=$(sudo -u hdperm_alice -- sha256sum /srv/hdh-permissions-demo/private/secret.txt)
printf 'before_hash=%s\n' "$before_hash"

sudo -u hdperm_bob -- cat /srv/hdh-permissions-demo/private/secret.txt
echo "bob_read_exit=$?"
sudo -u hdperm_bob -- bash -c 'printf "Bob ghi them\n" >> /srv/hdh-permissions-demo/private/secret.txt'
echo "bob_write_exit=$?"

after_hash=$(sudo -u hdperm_alice -- sha256sum /srv/hdh-permissions-demo/private/secret.txt)
printf 'after_hash=%s\n' "$after_hash"
test "$before_hash" = "$after_hash"
echo "content_unchanged_exit=$?"
stat -c '%a %U %G %n' /srv/hdh-permissions-demo/private/secret.txt
```

Kỳ vọng: đi qua thư mục được; đọc và ghi bị Permission denied,
exit khác 0; so sánh hash exit 0; mode và chủ sở hữu không đổi.

## 5. P03 — Bob đọc tệp 0640 qua quyền nhóm

```bash
sudo chgrp hdperm_team /srv/hdh-permissions-demo/private/secret.txt
sudo chmod 0640 /srv/hdh-permissions-demo/private/secret.txt
sudo -u hdperm_bob -- id
stat -c '%a %U %G %n' /srv/hdh-permissions-demo/private/secret.txt
sudo -u hdperm_bob -- cat /srv/hdh-permissions-demo/private/secret.txt
echo "bob_read_exit=$?"
stat -c '%a %U %G %n' /srv/hdh-permissions-demo/private/secret.txt
```

Kỳ vọng: Alice:hdperm_team, mode 0640; Bob đọc được, exit 0.

## 6. P04 — Bob không ghi được tệp 0640

```bash
sudo -u hdperm_bob -- id
stat -c '%a %U %G %n' /srv/hdh-permissions-demo/private/secret.txt
before_hash=$(sudo -u hdperm_alice -- sha256sum /srv/hdh-permissions-demo/private/secret.txt)
printf 'before_hash=%s\n' "$before_hash"

sudo -u hdperm_bob -- bash -c 'printf "Bob ghi them\n" >> /srv/hdh-permissions-demo/private/secret.txt'
echo "bob_write_exit=$?"

after_hash=$(sudo -u hdperm_alice -- sha256sum /srv/hdh-permissions-demo/private/secret.txt)
printf 'after_hash=%s\n' "$after_hash"
test "$before_hash" = "$after_hash"
echo "content_unchanged_exit=$?"
stat -c '%a %U %G %n' /srv/hdh-permissions-demo/private/secret.txt
```

Kỳ vọng: ghi bị từ chối, exit khác 0; hash không đổi, mode vẫn 0640.

## 7. Bằng chứng thực nghiệm

Thư mục: results/raw/van-viet/20261021-200856-private-r01/
- metadata.txt: SHA phiên bản chạy.
- terminal.log: lệnh và kết quả thực tế.

Đã quan sát P01 đọc/ghi thành công; P02 đọc/ghi bị từ chối và
nội dung không đổi; P03 đọc thành công; P04 ghi bị từ chối và
nội dung không đổi. Kết quả cần được reviewer đối chiếu terminal.log.
Chưa thay thế xác nhận review của Minh Quyền hoặc Đại Vương.
