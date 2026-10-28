# W2-V — Private và group-share

Chủ phần: Văn Việt. Reviewer theo CONTRIBUTING: Minh Quyền; bàn giao P/G cho Vương.
Trạng thái: đã chạy P01–P04 và G01–G03 trên Ubuntu VM ngày 26/10/2026;
chờ Minh Quyền review và nghiệm thu tích hợp toàn nhóm.

## Phụ thuộc và phạm vi

- Cần `scripts/common/environment.py` theo giao diện PR #21 đã cung cấp ngày 26/10.
  Không kèm hoặc sửa mã của Quyền/Phong trong gói W2-V này.
- Hai điểm vào: `bash demos/private/run.sh`, `bash demos/group-share/run.sh`.
  Cả hai dùng engine `demos/private/scenario.py`; cần giữ cả hai thư mục khi bàn giao.
- Chạy bằng tài khoản điều phối thường; không thêm sudo trước run.sh.
  Worker root chỉ validate/chuẩn bị/chụp trạng thái. Mọi phép thử chạy tiến trình
  `sudo -n -u hdperm_USER -- python3 ...` mới, ghi UID/GID/groups cùng syscall errno.
  Đây là Python adapter theo hợp đồng W2-Q; không cần sửa helper Bash actor.sh.
- Không tạo/xóa user/group; không gọi setup/reset bên trong scenario.

## Khóa và reset catalog — gửi Quyền/Vương xác nhận khi review

Worker lấy flock EX nonblocking trên descriptor `shared/`, đúng khóa phụ của reset
W2-Q và scenario D. Khóa được giữ trước validate/chuẩn bị đến hết phép thử, giúp
scenario độc lập không chạy chồng reset. Launcher vẫn giữ khóa gốc và gọi được P/G
vì worker không lấy lại khóa gốc. P/G/D chạy tuần tự; không chạy reset lồng nhau.
Không sửa mode hoặc dữ liệu shared. Khóa là phối hợp giữa công cụ, không chống admin.

Mỗi lần chạy chỉ nhận diện/chuẩn bị lại fixture thuộc thư mục scenario của mình.
Tất cả entry phải khớp `environment.specs()` trước khi xóa entry nào. Gặp tên/nội dung
lạ, symlink, hardlink hoặc mount khác thì từ chối, giữ dữ liệu; khôi phục mode thư mục
trong finally. Chỉ xóa tên fixture đã nhận diện; không xóa đệ quy.

Giữ nguyên catalog của Quyền, không thêm fixture/nội dung mới:

| Tệp | Trạng thái W2-V để lại sau lượt thành công |
|---|---|
| private/secret.txt | Alice:hdperm_team 0640; `Du lieu bi mat cua Alice` + LF |
| project/report.txt | Alice:hdperm_team 0660; `Bao cao cua nhom` + LF + `Bob da cap nhat` + LF |
| project/bob-new.txt | Bob:hdperm_team 0664; `Tep moi cua Bob` + LF |
| project/bob-umask0022.txt | Bob:hdperm_team 0644; `Tep doi chieu` + LF |

Private chuẩn bị secret rỗng 0600 với primary group Alice; Alice ghi nội dung P01.
P03 đổi group team và mode 0640. Project giữ root:team 2770; tệp mới dùng O_EXCL,
requested mode 0666 và umask thực, không chmod/chgrp để làm giả kết quả kế thừa.

## Expected và bằng chứng

| ID | Kiểm tra bắt buộc |
|---|---|
| P01 | Alice đọc/ghi 0600 thành công, đúng nội dung/quyền/owner/group |
| P02 | Bob đi qua private được; Alice đọc đối chứng; Bob read/write errno EACCES; tệp không đổi |
| P03 | Bob thuộc nhóm team đọc đúng nội dung 0640; tệp không đổi |
| P04 | Bob đọc đối chứng được, ghi EACCES; tệp không đổi |
| G01 | Bob đọc/thêm đúng dòng vào report 0660, owner/group/mode giữ nguyên |
| G02 | Bob đọc đối chứng; Outside list/cd/read đều EACCES, report không đổi |
| G03 | Bob primary group khác team; tạo mới với umask 0002/0022 được 0664/0644 và cùng kế thừa team |

Mỗi lượt tạo thư mục mới `results/raw/van-viet/<timestamp>-<scenario>-auto-r01/`:
metadata.txt (HEAD/dirty, OS/kernel/filesystem/virtualization và hash nguồn),
execution-source/, terminal.log (argv/identity/errno/exit), states.txt, result.csv,
notes.md và SHA256SUMS. Không thay hoặc sao chép PASS W1.
Đúng errno mới coi là denial: ENOENT, sudo lỗi và sai identity không đủ điều kiện PASS.
Ca lỗi dừng suite, ghi FAIL; ca chưa chạy vẫn NOT_RUN. Preflight lỗi không tạo PASS.

## Chạy và xác minh trên VM

Đọc mã W2-Q và kiểm tra snapshot VM theo hợp đồng nhóm trước setup/adopt/reset.
Không chạy lại setup tạo user trên VM W1. Dùng `--adopt-w1` khi cần nhận môi trường cũ.
Nếu reset báo dữ liệu lạ, giữ log và báo chủ phần; không xóa tay/bỏ guard.

```bash
python3 demos/private/test_scenario.py -v
# Trên VM, chạy đủ kiểm thử UID/GID trong thư mục tạm:
sudo python3 demos/private/test_scenario.py -v
# Khi W2-Q đã sẵn sàng trong cùng checkout:
bash demos/private/run.sh
bash demos/private/run.sh
bash demos/group-share/run.sh
bash demos/group-share/run.sh
# Launcher sẽ tự reset; scenario không tự gọi reset:
bash scripts/run_demo.sh private
bash scripts/run_demo.sh group-share
```

Sau khi Phong và Quyền bàn giao cùng bản: `bash scripts/run_demo.sh all`, Vương chạy
bộ nghiệm thu 11 ca. Chưa dùng thành công P/G để kết luận D hoặc tuần 2 toàn nhóm.
Lưu cả lượt lỗi, exit code và kết quả thật; chỉ commit log đã kiểm tra không chứa dữ liệu cá nhân.

## Kiểm tra khi soạn mã (không phải bằng chứng VM)

Engine/wrapper kiểm tra cú pháp; 8 kiểm tra capture/file guard đạt trong môi trường
soạn mã. 11 kiểm tra credential/permission được skip vì host không map UID/GID tạm.
Các kiểm tra đó cần chạy trên Ubuntu VM; không gọi skip hoặc kiểm tra giả lập là PASS P/G.

## Kết quả VM ngày 26/10/2026

Ubuntu 24.04.5 LTS, VirtualBox, tài khoản điều phối UID 1000.
Checkout thử nghiệm ở PR #21 HEAD `b8a37a65deb4aa7ad3d3fc7e09063dc850153bd6`,
cộng mã W2-V chưa commit (dirty status được giữ nguyên trong metadata).
Đây là SHA nền thử nghiệm, không phải SHA commit của mã W2-V.
Mã engine/wrapper trong execution-source khớp mã bàn giao.

Các đường dẫn dưới đây nằm trong `results/raw/van-viet/`:

| Lượt | Run ID | Kết quả |
|---|---|---|
| Private độc lập | 20261026-101444-056714-private-auto-r01 | P01–P04 PASS |
| Private chạy lại | 20261026-101649-209921-private-auto-r01 | P01–P04 PASS |
| Group-share độc lập | 20261026-101717-822826-group-share-auto-r01 | G01–G03 PASS |
| Group-share chạy lại | 20261026-101937-358993-group-share-auto-r01 | G01–G03 PASS |
| Private qua launcher | 20261026-102125-596043-private-auto-r01 | P01–P04 PASS |
| Group-share qua launcher | 20261026-102305-424668-group-share-auto-r01 | G01–G03 PASS |

Đã đối chiếu 21 dòng kết quả với sự kiện result trong terminal.log, worker_exit=0,
state trước/sau các ca từ chối, hash nội dung và nguồn thực thi; 54 checksum khớp.
Các lượt qua launcher được xác nhận thêm bằng ảnh terminal có launcher_*_exit=0;
log scenario lưu worker và ca P/G, không chứa toàn bộ đầu ra reset của launcher.

Ảnh terminal kiểm thử cô lập trên VM ghi `Ran 19 tests ... OK`, không skip,
bằng `sudo python3 demos/private/test_scenario.py -v`. Tệp tar này không có log riêng
của lệnh unit test; không coi ảnh đó là kết quả nghiệm thu 11 ca tích hợp của nhóm.

Chưa xác nhận `run_demo.sh all`, các ca D hoặc bộ nghiệm thu 11 ca của Vương.
PR phụ thuộc giao diện PR #21; Quyền cần review khóa/catalog và chạy lại tích hợp
trên bản đã ghép trước khi merge. Không chỉnh sửa log/checksum lịch sử sau chạy.
