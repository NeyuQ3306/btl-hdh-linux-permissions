# Bổ sung truy vết lượt setup clone r02 — 26/10/2026

Nguồn: hội thoại hướng dẫn trực tiếp giữa Quyền và trợ lý, ngay trước khi Quyền gửi output `setup-test.log` và commit b8a37a6. Đây là bản chép lại lệnh từ hội thoại được bổ sung sau lượt chạy, KHÔNG phải script đã được lưu/hash tại thời điểm thực thi và không phải transcript argv do máy tự ghi. Giữ nguyên 5 tệp và SHA256SUMS của lượt r02.

## Lệnh đã cung cấp trong hội thoại

Tại shell tài khoản minh-quyen, gốc repo, sau khi đặt RUN_DIR và ghi metadata, hướng dẫn gọi `sudo -v` rồi khối dưới. Quyền gửi output khớp các nhãn và manifest của khối này; không có bản ghi shell tự động chứng minh toàn bộ nội dung đã dán. Reviewer cần đánh giá giới hạn đó, không coi tài liệu này là một lượt kiểm thử mới.

```bash
sudo bash > "$RUN_DIR/setup-test.log" 2>&1 <<'ROOT'
set -euo pipefail
export PATH=/usr/sbin:/usr/bin:/sbin:/bin

run_check() {
  local rc=0 label="$1"
  shift
  "$@" || rc=$?
  printf '%s=%s\n' "$label" "$rc"
  return "$rc"
}

run_check verify_before_cleanup_exit bash scripts/verify.sh

backup=$(mktemp -d /root/hdperm-before-fresh-XXXXXX)
cp -a /srv/hdh-permissions-demo/.hdperm-manifest "$backup/manifest.txt"
mv /srv/hdh-permissions-demo "$backup/sandbox"
printf 'backup=%s\n' "$backup"

for account in hdperm_alice hdperm_bob hdperm_outside; do
  userdel "$account"
done

for group in hdperm_alice hdperm_bob hdperm_outside hdperm_team; do
  if getent group "$group" >/dev/null; then
    groupdel "$group"
  fi
done

test ! -e /srv/hdh-permissions-demo
test ! -L /srv/hdh-permissions-demo
echo "sandbox_absent_exit=0"

for database in passwd group; do
  for name in hdperm_alice hdperm_bob hdperm_outside hdperm_team; do
    rc=0
    getent "$database" "$name" || rc=$?
    printf 'absence_%s_%s_exit=%s\n' "$database" "$name" "$rc"
    test "$rc" -eq 2
  done
done

run_check setup_fresh_exit bash scripts/setup.sh
run_check verify_after_setup_exit bash scripts/verify.sh

cat /srv/hdh-permissions-demo/.hdperm-manifest
stat -c '%a %U:%G %n' \
  /srv/hdh-permissions-demo \
  /srv/hdh-permissions-demo/{private,project,shared}

echo "Fresh demo setup check completed"
ROOT
```

## Ý nghĩa và giới hạn

- Hai predicate vắng sandbox chạy dưới set -e trước nhãn 0; getent ghi rc ngay sau lệnh; run_check giữ rc của setup/verify qua biến rc. Setup không có --adopt-w1.
- stdout/stderr của sudo bash chuyển thẳng vào log; không bật xtrace, nên chính log không ghi argv. Đây là thiếu sót capture, không được bù bằng giả lập transcript.
- Prompt trong hội thoại là minh-quyen@minh-quyen-VirtualBox, thư mục ~/btl-hdh-cgroups-v2; khối chuẩn bị chạy qua sudo bash. Đây là ngữ cảnh người dùng cung cấp, không thay id/sudo context tại thời điểm chạy.
- Trước khi dọn clone, Quyền đã gửi findmnt với / trên /dev/sda2 ext4, không có mount trong sandbox. Không có findmnt/id được ghi trong cùng gói r02; không suy ra filesystem từ verify.
- Nếu reviewer cần chứng cứ máy ghi cùng lượt, cần một lượt bổ sung tập trung setup trên clone cô lập, ghi script gốc, xtrace, id và findmnt trước/sau; không chạy lại toàn bộ các ca đã xác nhận. Chưa coi bổ sung này là đáp ứng hoàn toàn yêu cầu review.
