sudo bash <<'ROOT'
set -euo pipefail
file=/srv/hdh-permissions-demo/project/report.txt
[ ! -e "$file" ] && [ ! -L "$file" ] || {
  echo "report.txt da ton tai; dung de kiem tra"
  exit 1
}
install -o hdperm_alice -g hdperm_team -m 0660 /dev/null "$file"
sudo -u hdperm_alice -- bash -c 'printf "Bao cao cua nhom\n" > /srv/hdh-permissions-demo/project/report.txt'
echo "fixture_write_exit=$?"
ROOT
