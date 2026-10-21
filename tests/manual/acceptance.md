# Ma trận nghiệm thu – Vương
Lượt độc lập trên VM Vương ngày 21/10/2026, 23:16: **11 PASS** sau đối chiếu transcript và trạng thái.
Xem [kết quả tuần 1](../../results/summary/week-1.md) và [CSV thực nghiệm](../../results/raw/dai-vuong/20261021-231610-manual-r01/result.csv).
Mẫu CSV cho lượt mới vẫn khởi tạo `NOT_RUN`; kết quả không được tự áp dụng cho lần chạy khác.
| ID | Thao tác / trạng thái | Kỳ vọng |
|---|---|---|
| P01 | Alice đọc và ghi secret.txt 0600 của Alice | Được |
| P02 | Bob đọc/ghi secret.txt 0600, thư mục cha đi qua được | Bị từ chối, nội dung không đổi |
| P03 | Bob đọc secret.txt 0640, group hdperm_team | Được |
| P04 | Bob ghi cùng tệp 0640 | Bị từ chối |
| G01 | Bob đọc/sửa report.txt 0660 trong project 2770 | Được |
| G02 | Outside truy cập project/ | Bị từ chối |
| G03 | Bob tạo tệp trong project với umask 0002 | Group hdperm_team, mode 0664 với tạo tệp thông thường |
| D01 | User thiếu x thư mục, thử đọc tệp đã biết tên bên trong | Bị từ chối; cấp lại x thì đọc được nếu mode tệp cho phép |
| D02 | Bob xóa tệp 0644 của Alice ở shared 0770 | Được; tệp biến mất |
| D03 | Tạo lại fixture, shared 1770; Bob xóa/đổi tên tệp Alice | Bị từ chối; tệp vẫn ở tên cũ |
| D04 | Bob tạo rồi xóa tệp của Bob ở shared 1770 | Được |

## Trạng thái và phạm vi

Đã chạy lại đủ 11 ca theo manual bàn giao ở PR #11/#12; kết luận và refs nguồn nằm trong bảng tuần 1.
Các khối lệnh bên dưới là phương án fixture kiểm thử độc lập của Vương đã soạn trước bàn giao;
chúng không phải bản chép chính xác script của lượt 23:16. Lượt đó dùng `replay_handoffs.py --existing-env`
và snapshot manual nguyên blob; không thay tên fixture hoặc nội dung nguồn peer khi ghi nhận bằng chứng.
Các lệnh bên dưới là quy trình kiểm chứng độc lập theo [interface](../../docs/interface.md),
không thay manual hoặc xác nhận bàn giao của Việt/Phong.
Tên `w1-alice.txt`, `w1-renamed.txt`, `w1-bob.txt`, `w1-created.txt` và
`private/w1-traversal/probe.txt` là fixture kiểm thử của Vương, cần đối chiếu
manual của chủ scenario trước nghiệm thu phần tích hợp.
Không cần setup/reset/run_all tuần 2 để đọc hoặc chuẩn bị tài liệu này.

## Chuẩn bị một lần trên VM thí nghiệm

Chỉ chạy sau khi môi trường W1-Q đã được chuẩn bị và review. Nhánh #8 hiện chưa có
setup W1-Q; xem [phụ thuộc và PR #9](W1-PREPARATION.md).
Không tự tạo user/group hoặc bỏ guard nếu helper báo lỗi.

Mở **Bash bằng tài khoản quản trị thường**, đứng ở gốc repo, sao chép khối này:

```bash
set +e
set +u
set +o pipefail
# Không dùng set -e: các lệnh bị từ chối có chủ đích phải tiếp tục để ghi kết quả.
W1_REPO=$(pwd -P)
export W1_REPO
sudo -v
# Dừng nếu sudo -v không thành công; không ghi mật khẩu vào lệnh/log.
export W1_RUN_DIR=$(python3 "$W1_REPO/tests/manual/evidence.py" init)
[ -n "$W1_RUN_DIR" ] && [ -d "$W1_RUN_DIR" ]
ev() { python3 "$W1_REPO/tests/manual/evidence.py" "$@"; }
base=/srv/hdh-permissions-demo
printf 'Run: %s\n' "$W1_RUN_DIR"
ev state BASELINE
baseline_rc=$?
printf 'baseline_exit=%s\n' "$baseline_rc"
```

**Chỉ tiếp tục khi `baseline_rc=0`.** Helper yêu cầu manifest `manual-v1` root:root 0600,
đối chiếu UID/GID, nhóm và các thư mục nền. Không tự cấp sudo hoặc tạo account.
Kiểm tra riêng chính sách sudo theo W1-Q cho cả ba account; marker không thay review
chính sách sudo hoặc khóa mật khẩu. Nếu nhóm đổi manifest, dừng để cập nhật giao diện.

`ev prepare LABEL FIXTURE` chỉ phục hồi các tên cố định trong sandbox đã đánh dấu;
không xóa thư mục đệ quy, log hoặc account. Nó mở thư mục/tệp bằng file descriptor,
từ chối symlink, hardlink, owner/mode bất thường và fixture lớn hơn 4096 byte.
Dùng sudo ở chuẩn bị và chụp trạng thái; mọi thao tác đọc/sửa/xóa kiểm chứng dùng
`ev run LABEL hdperm_USER COMMAND...`, tương ứng `sudo -n -u USER -- COMMAND...`.
Helper ghi `id` trong tiến trình mới trước mỗi thao tác, dùng argv không ghép shell
trừ khi chính lệnh thử cần `bash -c` để chuyển hướng hoặc umask.

**Mỗi khối ca có hai phần:** chuẩn bị, rồi thao tác. Nếu prepare hoặc before snapshot
khác 0, dừng ca đó: không chạy tiếp và không đánh dấu PASS. Hết sudo timestamp thì chạy
`sudo -v` bên ngoài helper; nếu đã ghi lỗi, giữ lượt đó và tạo lượt mới để chạy lại.

## Đọc log và kết luận thủ công

- `ev run` trả đúng exit code thao tác; lưu `$?` ngay sau lệnh. Các nhãn không được
  dùng lại trong cùng run, tránh chạy lại lệnh phá fixture hoặc ghi đè bằng chứng.
- `ev state` ghi owner/group bằng UID/GID thực, mode, inode, số hardlink, SHA-256,
  nội dung và tình trạng tồn tại của fixture vào `states.txt` và `terminal.log`.
  Đối chiếu UID/GID với metadata/manifest; không so với số UID hardcode.
- Nếu `identity_exit` khác 0, lệnh thao tác **không chạy**; đây là lỗi sudo/user/môi trường.
  Không coi exit 125 của helper hoặc 127 thiếu công cụ là denial mong đợi.
- `ENOENT`/No such file, sai đường dẫn, sai user/group, mode sai hoặc thiếu traversal
  ngoài điều kiện D01 đều không đủ điều kiện kết luận quyền bị từ chối đúng.
- Denial hợp lệ cần fixture tồn tại đúng mode/owner, tiến trình đúng user, stderr
  phù hợp và **trạng thái tệp đúng sau thao tác**. D01 phải có phép đối chứng cấp lại x;
  P02/P04 có Alice đọc đối chứng; G02 có Bob truy cập đối chứng.
- Khi không đạt kỳ vọng hoặc lỗi môi trường sau khi thao tác đã bắt đầu, ghi FAIL
  và mô tả rõ `environment:` hoặc `behavior:` trong actual. Ca chưa có thao tác user
  giữ NOT_RUN; ghi lý do vào bảng tuần 1. Không coi NOT_RUN là PASS hoặc FAIL đo được.

Sau khi đọc hết stdout/stderr, exit code và snapshot của **mỗi ca**, dùng:

```bash
# Thay CASE_ID bằng P01...D04, không chạy nguyên dòng ví dụ này.
# ev result CASE_ID PASS 'Mô tả điều đã quan sát và đối chiếu; gồm rc từng thao tác'
# ev result CASE_ID FAIL 'environment: ... hoặc behavior: ...; lệnh tái hiện và trạng thái'
```

Helper không tự kết luận PASS từ exit code. Nó chỉ nhận PASS khi đã ghi đủ tên thao tác
bắt buộc và before/after thành công, không có lỗi identity/capture. Người kiểm thử vẫn
phải đối chiếu các kết quả mong đợi bên dưới; tên thao tác đầy đủ chưa chứng minh nội dung đúng.
Mỗi ca chỉ kết luận một lần mỗi run. Lượt sửa lỗi dùng run mới, không sửa log cũ.
`exit_code` trong CSV là danh sách `nhãn=rc` phân tách bằng dấu chấm phẩy cho các ca nhiều thao tác.

## P01 — Alice đọc và ghi tệp 0600

**Đầu vào/user:** Alice sở hữu `private/secret.txt`, group team, mode 0600;
private root:root 0755. Actor `hdperm_alice`.

Chuẩn bị (chỉ chuyển sang khối thao tác khi cả hai lệnh exit 0):

```bash
ev prepare P01-prepare private600 && ev state P01-before
```

Thao tác:

```bash
ev run P01-read hdperm_alice cat "$base/private/secret.txt"
p01_read=$?
ev run P01-write hdperm_alice bash -c 'printf "alice-update\n" >> "$1"' w1 "$base/private/secret.txt"
p01_write=$?
ev state P01-after
printf 'read=%s write=%s\n' "$p01_read" "$p01_write"
```

**Expected:** cả hai rc=0; đọc thấy `w1-secret`; sau ghi nội dung chính xác là
`w1-secret\nalice-update\n`. Owner/group và mode 0600 không đổi. Đọc được nhưng
không ghi được vẫn FAIL. Chuẩn bị lại bằng `private600` trong ca mới/lượt mới nếu cần phục hồi.

## P02 — Bob bị từ chối đọc và ghi tệp 0600

**Đầu vào/user:** fixture 0600 như P01, Alice khác UID Bob; private đi qua được.
Alice là đối chứng, Bob là actor bị từ chối. Chuẩn bị xóa thay đổi nội dung từ P01.

```bash
ev prepare P02-prepare private600 && ev state P02-before
```

```bash
ev run P02-control hdperm_alice cat "$base/private/secret.txt"
p02_control=$?
ev run P02-read hdperm_bob cat "$base/private/secret.txt"
p02_read=$?
ev run P02-write hdperm_bob bash -c 'printf "bob-update\n" >> "$1"' w1 "$base/private/secret.txt"
p02_write=$?
ev state P02-after
printf 'alice_read=%s bob_read=%s bob_write=%s\n' "$p02_control" "$p02_read" "$p02_write"
```

**Expected:** Alice rc=0, đọc đúng `w1-secret`; Bob read/write rc khác 0 (thường 1),
stderr từ thao tác nêu Permission denied. Snapshot sau còn đúng tệp, SHA-256/nội dung
`w1-secret\n`, mode và owner/group không đổi. Không có output nội dung bí mật ở Bob read.
Nếu Alice cũng không đọc được, kiểm tra fixture/môi trường trước khi kết luận.
Phục hồi bằng `private600` ở lượt mới nếu tệp/nội dung sai.

## P03 — Bob đọc tệp 0640 theo nhóm

**Đầu vào/user:** secret Alice:team 0640; Bob thuộc team trong tiến trình mới.
private vẫn 0755. Actor Bob. Fixture này độc lập P02.

```bash
ev prepare P03-prepare private640 && ev state P03-before
```

```bash
ev run P03-read hdperm_bob cat "$base/private/secret.txt"
p03_read=$?
ev state P03-after
printf 'bob_read=%s\n' "$p03_read"
```

**Expected:** rc=0, stdout chính xác `w1-secret\n`; SHA-256/nội dung, Alice:team 0640
không đổi. Nếu bị từ chối, kiểm tra `id` thực tế, supplementary group và quyền cha;
không chữa bằng 0666/0777. Phục hồi bằng `private640` ở lượt mới.

## P04 — Bob không được ghi tệp 0640

**Đầu vào/user:** secret Alice:team 0640, Bob thuộc team, private đi qua được.
Alice đọc đối chứng; Bob thử ghi.

```bash
ev prepare P04-prepare private640 && ev state P04-before
```

```bash
ev run P04-control hdperm_alice cat "$base/private/secret.txt"
p04_control=$?
ev run P04-write hdperm_bob bash -c 'printf "bob-update\n" >> "$1"' w1 "$base/private/secret.txt"
p04_write=$?
ev state P04-after
printf 'alice_read=%s bob_write=%s\n' "$p04_control" "$p04_write"
```

**Expected:** Alice rc=0 đọc đúng fixture, Bob write rc khác 0 (thường 1), Permission denied;
SHA-256 và nội dung `w1-secret\n` không đổi, tệp còn 0640 Alice:team.
Kết quả P03 cho thấy nhóm được đọc; thiếu quyền ghi nhóm là điều kiện đang thử.
Phục hồi bằng `private640` ở lượt mới.

## G01 — Bob đọc và sửa report 0660 trong project 2770

**Đầu vào/user:** project root:team 2770; report Alice:team 0660; Bob trong team.
Actor Bob. `group` cũng xóa fixture `w1-created.txt` của G03 nếu có, chỉ trong sandbox.

```bash
ev prepare G01-prepare group && ev state G01-before
```

```bash
ev run G01-read hdperm_bob cat "$base/project/report.txt"
g01_read=$?
ev run G01-write hdperm_bob bash -c 'printf "bob-update\n" >> "$1"' w1 "$base/project/report.txt"
g01_write=$?
ev state G01-after
printf 'read=%s write=%s\n' "$g01_read" "$g01_write"
```

**Expected:** cả hai rc=0; đọc thấy `w1-report\n`, sau ghi chính xác
`w1-report\nbob-update\n`. Tệp giữ Alice:team 0660; project giữ root:team 2770.
Đây là sửa nội dung tệp hiện có, không thay bằng tạo tệp mới.
Phục hồi bằng `group` ở ca/lượt mới.

## G02 — Outside không truy cập được project

**Đầu vào/user:** project root:team 2770, report tồn tại; Outside ngoài team,
không có quyền sudo. Bob trong team làm đối chứng; Outside là actor bị từ chối.

```bash
ev prepare G02-prepare group && ev state G02-before
```

```bash
ev run G02-control hdperm_bob ls -- "$base/project"
g02_control=$?
ev run G02-list hdperm_outside ls -- "$base/project"
g02_list=$?
ev run G02-enter hdperm_outside bash -c 'cd -- "$1" && pwd' w1 "$base/project"
g02_enter=$?
ev state G02-after
printf 'bob_list=%s outside_list=%s outside_enter=%s\n' "$g02_control" "$g02_list" "$g02_enter"
```

**Expected:** Bob rc=0 thấy report; Outside ls rc khác 0 (thường 2) và cd rc khác 0
(thường 1), Permission denied; không in danh sách/nội dung project. Owner/group/mode và
report không đổi. Nếu Bob cũng bị từ chối hoặc Outside trong team, đó là sai môi trường.
Phục hồi bằng `group` ở lượt mới nếu fixture hỏng; không tự sửa nhóm để che lỗi.

## G03 — Tệp mới kế thừa group và chịu umask

**Đầu vào/user:** project root:team 2770, chưa có `w1-created.txt`; Bob trong team,
primary group riêng `hdperm_bob`. Actor Bob. Dùng tạo tệp thường qua shell, không dùng
`install` hoặc `touch` lên tệp đã có vì không kiểm chứng đúng mode tạo mới.

```bash
ev prepare G03-prepare group && ev state G03-before
```

```bash
ev run G03-create hdperm_bob bash -c 'umask 0002; set -C; printf "w1-created\n" > "$1"' w1 "$base/project/w1-created.txt"
g03_create=$?
ev state G03-after
printf 'create=%s\n' "$g03_create"
```

**Expected:** rc=0; trước absent, sau tệp owner Bob, group **hdperm_team**, mode **0664**,
nội dung `w1-created\n`; project vẫn 2770. Setgid quyết định group, umask 0002 lọc mode
0666 thành 0664; không kết luận setgid tự cấp group-write. Nếu fixture đã có, noclobber
báo lỗi, không phải denial do chính sách phân quyền. `group` phục hồi/xóa đúng tệp này ở lượt mới.

## D01 — Thiếu x thư mục chặn đọc tệp đã biết tên

**Đầu vào/user:** `private/w1-traversal/` root:root **0744**, `probe.txt` root:root **0644**,
nội dung `w1-probe\n`. Bob hưởng other r của thư mục, thiếu x; private/base đều 0755.
Actor Bob; cố ý thử đường dẫn tệp đã biết tên, không dùng ls làm phép thử thay thế.

```bash
ev prepare D01-prepare traversal && ev state D01-before
```

```bash
ev run D01-read-no-x hdperm_bob cat "$base/private/w1-traversal/probe.txt"
d01_denied=$?
ev prepare D01-restore-x traverse-on
d01_restore=$?
# Chỉ chạy phần tiếp theo khi d01_restore=0.
ev run D01-read-with-x hdperm_bob cat "$base/private/w1-traversal/probe.txt"
d01_allowed=$?
ev state D01-after
printf 'without_x=%s restore=%s with_x=%s\n' "$d01_denied" "$d01_restore" "$d01_allowed"
```

**Expected:** trước cấp x, cat rc khác 0 (thường 1), Permission denied; sau đổi thư mục
thành 0755, **cùng Bob/cùng đường dẫn/cùng tệp 0644**, cat rc=0 và đọc `w1-probe\n`.
SHA-256 và nội dung probe không đổi; chỉ mode thư mục thay từ 0744 sang 0755.
Nếu cả hai đều thất bại thì chưa chứng minh traversal; kiểm tra cha/user/fixture.
Lệnh `traverse-on` cũng phục hồi quyền đi qua khi dừng giữa ca; nếu nó lỗi, giữ log lỗi
và nhờ chủ phần kiểm tra. Muốn thử lại từ thiếu x thì chuẩn bị `traversal` trong lượt mới.

## D02 — Không sticky: Bob xóa được tệp của Alice

**Đầu vào/user:** shared root:team **0770**, `w1-alice.txt` Alice:team **0644**,
Bob thuộc team và không phải chủ tệp/chủ thư mục. Actor Bob.

```bash
ev prepare D02-prepare shared770 && ev state D02-before
```

```bash
ev run D02-delete hdperm_bob rm -- "$base/shared/w1-alice.txt"
d02_delete=$?
ev state D02-after
printf 'delete=%s\n' "$d02_delete"
```

**Expected:** rc=0; trước tệp tồn tại đúng owner/mode, sau `exists=false`; shared vẫn
root:team 0770. Quyền ghi tệp 0644 không ngăn xóa entry khi thư mục cho w+x.
Không dùng `rm -f` vì tệp thiếu sẵn sẽ gây PASS giả. Phải tạo lại cùng nội dung bằng
`shared1770` trước D03; không so sánh sticky trên tệp đã bị xóa.

## D03 — Sticky chặn Bob xóa và đổi tên tệp Alice

**Đầu vào/user:** tạo lại `w1-alice.txt` với **cùng dữ liệu `w1-alice\n` và mode 0644**
như D02; shared root:team **1770**; `w1-renamed.txt` chưa tồn tại. Actor Bob, khác UID Alice/root.

```bash
ev prepare D03-prepare shared1770 && ev state D03-before
```

```bash
ev run D03-delete hdperm_bob rm -- "$base/shared/w1-alice.txt"
d03_delete=$?
ev run D03-rename hdperm_bob mv -- "$base/shared/w1-alice.txt" "$base/shared/w1-renamed.txt"
d03_rename=$?
ev state D03-after
printf 'delete=%s rename=%s\n' "$d03_delete" "$d03_rename"
```

**Expected:** cả hai rc khác 0 (thường 1), stderr có thể là Operation not permitted
hoặc Permission denied. Sau thử, tệp còn **tên cũ**, SHA-256/nội dung/owner/mode không đổi,
tên mới absent; shared giữ 1770. Nếu rm thành công ngoài dự kiến thì mv có thể báo thiếu tệp:
đó là FAIL từ thao tác rm, không phải lần denial rename hợp lệ. Ghi đầy đủ cả hai rc.
`shared1770` phục hồi fixture ở lượt mới; không dùng tệp thuộc Bob hoặc shared do Bob sở hữu.
Sticky giới hạn xóa/đổi tên; không dùng ca này để khẳng định nó cấm sửa nội dung tệp.

## D04 — Sticky vẫn cho Bob tạo và xóa tệp của mình

**Đầu vào/user:** shared root:team **1770**, chưa có `w1-bob.txt`; Bob trong team.
Actor Bob. `own` chỉ dọn các tên fixture W1 cố định, không xóa thư mục hoặc log.

```bash
ev prepare D04-prepare own && ev state D04-before
```

```bash
ev run D04-create hdperm_bob bash -c 'umask 0022; set -C; printf "w1-bob\n" > "$1"' w1 "$base/shared/w1-bob.txt"
d04_create=$?
ev state D04-created
d04_state=$?
# Kiểm tra snapshot giữa: owner Bob, mode 0644, nội dung w1-bob trước khi xóa.
ev run D04-delete hdperm_bob rm -- "$base/shared/w1-bob.txt"
d04_delete=$?
ev state D04-after
printf 'create=%s middle_state=%s delete=%s\n' "$d04_create" "$d04_state" "$d04_delete"
```

**Expected:** create/delete rc=0; snapshot giữa thành công, tệp owner Bob, mode 0644,
nội dung `w1-bob\n`; sau xóa absent, shared vẫn root:team 1770. Shared không setgid,
nhóm tệp mới là primary group riêng của Bob, khác quy tắc kế thừa G03.
Không kết luận PASS chỉ vì trạng thái cuối absent mà bỏ qua bước tạo/owner.
`own` dọn fixture nếu cần phục hồi ở lượt mới.

## Kết thúc và bàn giao

```bash
printf 'Evidence directory: %s\n' "$W1_RUN_DIR"
cat "$W1_RUN_DIR/result.csv"
```

Mỗi run có `metadata.txt`, `terminal.log`, `states.txt`, `result.csv` và JSON từng lệnh
trong `commands/`. Dùng log/raw của Vương để cập nhật [week-1.md](../../results/summary/week-1.md)
với SHA đã chạy, VM, PASS/FAIL/NOT_RUN và lỗi còn mở; không tự chép kết quả của Quyền thành kết quả cá nhân.
Metadata ghi dirty status vì code/tài liệu chưa commit vẫn cần được truy vết; trước nghiệm thu
nên commit phiên bản được chạy và ghi thêm PR/SHA bàn giao của Việt/Phong.
Gửi bug có lệnh tái hiện cho chủ phần, chạy lại sau sửa bằng run mới, rồi Việt/Phong review
bảng kỹ thuật và Khanh nhận bằng chứng đã xác nhận.

Tuần 2 mới bổ sung suite tự động, setup/reset lặp hai lần, tài khoản trùng,
symlink và VM thứ hai. Tuần 3 tổng duyệt ba lượt có thời gian/version.
