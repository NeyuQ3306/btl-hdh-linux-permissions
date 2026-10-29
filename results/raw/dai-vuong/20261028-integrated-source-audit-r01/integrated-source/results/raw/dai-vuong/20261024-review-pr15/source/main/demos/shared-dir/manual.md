# Shared directory: manual D01–D04

Người thực hiện: Thế Phong.
Reviewer: Đại Vương.

## 1. Mục tiêu

- D01: chứng minh cần quyền x của thư mục để truy cập tệp đã biết tên.
- D02: Bob xóa được tệp Alice khi thư mục cho phép w+x và chưa bật sticky.
- D03: sticky bit chặn Bob xóa/đổi tên tệp Alice.
- D04: Bob vẫn tạo/đổi tên/xóa được tệp của mình khi sticky bật.

## 2. Điều kiện chuẩn bị

Theo docs/interface.md và scripts/common/week1-setup.md:

- Ubuntu VM, dữ liệu trên hệ thống tệp Linux.
- Sandbox: /srv/hdh-permissions-demo, root:root, mode 0755.
- shared: root:hdperm_team, mode 0770 trước demo.
- hdperm_alice và hdperm_bob thuộc hdperm_team.
- hdperm_outside không thuộc hdperm_team.
- Tài khoản demo khóa mật khẩu, shell nologin, không có sudo.

Chạy verifier trước scenario; cần exit code 0:

```bash
sudo bash scripts/common/verify-week1-env.sh
echo "verify_exit=$?"
```

Sau D03/D04, shared có mode 1770 nên verifier nền có thể báo khác
mode mong đợi. Không dùng kết quả đó để kết luận sticky bị lỗi.

Chỉ dùng sandbox thật, không phải symlink. Không chạy các lệnh tạo
fixture trên dữ liệu chưa rõ nguồn gốc. Trước lượt chạy mới, kiểm tra
các tên traversal/readme.txt, alice.txt, alice-renamed.txt, bob.txt,
bob-renamed.txt để tránh ghi đè dữ liệu có sẵn.

## 3. Ghi bằng chứng

Chạy tại gốc repo:

```bash
RUN_ID="$(date +%Y%m%d-%H%M%S)-shared-dir-r01"
RUN_DIR="$PWD/results/raw/the-phong/$RUN_ID"
mkdir -p "$RUN_DIR"
export RUN_DIR
```

Lưu môi trường và phiên bản:

```bash
{
  date -Is
  git rev-parse HEAD
  git status --short
  cat /etc/os-release
  uname -a
  findmnt -T /srv/hdh-permissions-demo
  id
} > "$RUN_DIR/metadata.txt" 2>&1
```

Bật ghi Terminal:

```bash
script -q -f -c 'bash --noprofile --norc' "$RUN_DIR/terminal.log"
set -x
sudo -u hdperm_alice -- id
sudo -u hdperm_bob -- id
sudo -u hdperm_outside -- id
```

Không bật set -e: thao tác bị từ chối là kết quả mong đợi của một số ca.
Chạy các bước tiếp theo trong shell đang ghi log.

## 4. D01 — Quyền đi qua thư mục

Tạo fixture trước khi bỏ quyền x:

```bash
sudo install -d -o root -g hdperm_team -m 0770 /srv/hdh-permissions-demo/shared/traversal
sudo -u hdperm_alice -- bash -c 'umask 022; printf "D01: readable file\n" > /srv/hdh-permissions-demo/shared/traversal/readme.txt'
sudo chmod 0644 /srv/hdh-permissions-demo/shared/traversal/readme.txt
sudo stat -c '%A %a %U:%G %n' /srv/hdh-permissions-demo/shared/traversal/readme.txt
```

Tệp phải tồn tại, mode 644, chủ là Alice. Nếu không đúng, dừng sửa fixture.

```bash
sudo chmod 0760 /srv/hdh-permissions-demo/shared/traversal
sudo -u hdperm_bob -- cat /srv/hdh-permissions-demo/shared/traversal/readme.txt
rc=$?
printf 'D01 without x: exit_code=%s\n' "$rc"
```

Expected: Permission denied, exit code khác 0.

```bash
sudo chmod 0770 /srv/hdh-permissions-demo/shared/traversal
sudo -u hdperm_bob -- cat /srv/hdh-permissions-demo/shared/traversal/readme.txt
rc=$?
printf 'D01 with x: exit_code=%s\n' "$rc"
```

Expected: đọc được "D01: readable file", exit code 0.
Quyền tệp vẫn là 644; chỉ quyền x của thư mục thay đổi.

## 5. D02 — Xóa tệp người khác khi chưa có sticky

```bash
sudo chmod 0770 /srv/hdh-permissions-demo/shared
sudo -u hdperm_alice -- bash -c 'umask 022; printf "Alice fixture v1\n" > /srv/hdh-permissions-demo/shared/alice.txt'
sudo chmod 0644 /srv/hdh-permissions-demo/shared/alice.txt
sudo stat -c '%A %a %U:%G %n' /srv/hdh-permissions-demo/shared /srv/hdh-permissions-demo/shared/alice.txt
```

Xác nhận shared mode 770, tệp mode 644 thuộc Alice trước khi xóa.

```bash
sudo -u hdperm_bob -- rm -f -- /srv/hdh-permissions-demo/shared/alice.txt
rc=$?
printf 'D02 rm: exit_code=%s\n' "$rc"
sudo test ! -e /srv/hdh-permissions-demo/shared/alice.txt
rc=$?
printf 'D02 file absent: exit_code=%s\n' "$rc"
```

Expected: cả hai exit code là 0.
rm -f bỏ câu hỏi xác nhận, không vượt kiểm soát quyền Linux.

## 6. D03 — Sticky bảo vệ tệp Alice

Tạo lại tệp vì D02 đã xóa:

```bash
sudo -u hdperm_alice -- bash -c 'umask 022; printf "Alice fixture v1\n" > /srv/hdh-permissions-demo/shared/alice.txt'
sudo chmod 0644 /srv/hdh-permissions-demo/shared/alice.txt
sudo chmod 1770 /srv/hdh-permissions-demo/shared
sudo stat -c '%A %a %U:%G %n' /srv/hdh-permissions-demo/shared /srv/hdh-permissions-demo/shared/alice.txt
sudo sha256sum /srv/hdh-permissions-demo/shared/alice.txt | tee "$RUN_DIR/D03-before.sha256"
```

Xác nhận alice-renamed.txt chưa tồn tại rồi thử:

```bash
sudo -u hdperm_bob -- rm -f -- /srv/hdh-permissions-demo/shared/alice.txt
rc=$?
printf 'D03 rm: exit_code=%s\n' "$rc"
sudo -u hdperm_bob -- mv -n -- /srv/hdh-permissions-demo/shared/alice.txt /srv/hdh-permissions-demo/shared/alice-renamed.txt
rc=$?
printf 'D03 mv: exit_code=%s\n' "$rc"
```

Expected: rm và mv đều bị từ chối, exit code khác 0.

```bash
sudo test -f /srv/hdh-permissions-demo/shared/alice.txt
echo "D03 original exists: exit_code=$?"
sudo test ! -e /srv/hdh-permissions-demo/shared/alice-renamed.txt
echo "D03 renamed absent: exit_code=$?"
sudo sha256sum -c "$RUN_DIR/D03-before.sha256"
echo "D03 content unchanged: exit_code=$?"
```

Expected: ba kiểm tra trả 0, SHA-256 hiện OK.

## 7. D04 — Bob thao tác với tệp của mình

Giữ shared mode 1770; bob.txt và bob-renamed.txt phải chưa tồn tại.

```bash
sudo -u hdperm_bob -- bash -c 'umask 022; printf "Bob own file\n" > /srv/hdh-permissions-demo/shared/bob.txt'
echo "D04 create: exit_code=$?"
sudo stat -c '%A %a %U:%G %n' /srv/hdh-permissions-demo/shared/bob.txt
sudo -u hdperm_bob -- mv -n -- /srv/hdh-permissions-demo/shared/bob.txt /srv/hdh-permissions-demo/shared/bob-renamed.txt
echo "D04 rename: exit_code=$?"
sudo stat -c '%A %a %U:%G %n' /srv/hdh-permissions-demo/shared/bob-renamed.txt
sudo -u hdperm_bob -- rm -- /srv/hdh-permissions-demo/shared/bob-renamed.txt
echo "D04 delete: exit_code=$?"
```

Expected: tạo/đổi tên/xóa đều trả 0; stat xác nhận chủ tệp là Bob.

```bash
sudo test ! -e /srv/hdh-permissions-demo/shared/bob.txt
echo "D04 old name absent: exit_code=$?"
sudo test ! -e /srv/hdh-permissions-demo/shared/bob-renamed.txt
echo "D04 new name absent: exit_code=$?"
sudo sha256sum -c "$RUN_DIR/D03-before.sha256"
echo "D04 Alice content preserved: exit_code=$?"
```

Expected: ba kiểm tra trả 0.

## 8. Kết thúc

Lưu trạng thái cuối:

```bash
sudo find /srv/hdh-permissions-demo/shared -maxdepth 2 -exec stat -c '%A %a %U:%G %n' {} \; | tee "$RUN_DIR/states.txt"
set +x
exit
```

Sau khi trở về shell gốc, kiểm tra log:

```bash
grep -aE '^D0[1-4] .*exit_code=' "$RUN_DIR/terminal.log"
```

Điền result.csv theo docs/evidence-format.md từ kết quả thực tế.
Ghi lỗi và các lần chạy lại vào notes.md; giữ nguyên log gốc.
Không kết luận PASS chỉ dựa vào exit code của rm; phải kiểm tra trạng thái tệp.

## 9. Bằng chứng đã chạy

Đường dẫn: results/raw/the-phong/20261021-130044-shared-dir-r01/

- environment-check.txt và environment-exit.txt: kiểm tra nền đạt.
- metadata.txt: phiên bản và môi trường.
- terminal.log: lệnh, kết quả và các lần chạy lại.
- states.txt: trạng thái cuối.
- D03-before.sha256: đối chiếu nội dung tệp Alice.
- result.csv: kết quả các lần chạy hoàn chỉnh.
- notes.md: lỗi thao tác và cách khắc phục.

D01–D04 đạt khi Phong tự kiểm tra trên VM.
Chờ Vương chạy lại và review; chưa coi là reviewer đã xác nhận.
