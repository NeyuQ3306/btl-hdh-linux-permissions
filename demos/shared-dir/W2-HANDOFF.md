# W2-P — Thế Phong: bàn giao shared-dir tự động

Đầu ra: `bash demos/shared-dir/run.sh`. Script Bash gọi `scenario.py` (Python standard library).
Reviewer: Đại Vương. Khanh nhận phần tình huống và giải thích bên dưới.
Ngày chuẩn bị: 25/10/2026. Hạn phần Phong: 27/10; nghiệm thu tuần 2: 30/10.

## Trạng thái bàn giao đợt 1

Đã triển khai code; lượt trước có 8 kiểm thử guard/evidence đạt và 1 SKIP do host chỉ map UID/GID 0.
Theo review VM của Vương ngày 25/10 tại #20 (review 5644064914), nguồn #20 ff2b3dd + #21 05127aa:
D01/D02 đạt; các đối chứng D03 đạt nhưng khôi phục Alice lỗi EACCES, D03 FAIL và D04 NOT_RUN.
Bản sửa khôi phục trong lượt hiện tại đã qua 5 test mới + 2 test evidence liên quan, chờ Vương chạy lại VM.
Không dùng kết quả nguồn cũ làm PASS của bản sửa hoặc lấy PASS tuần 1 làm PASS tuần 2.

Nền: main `2d7e2c712c849834433c4558e4457a0f80a7b96a` đã chốt tuần 1.
W2-Q hiện có PR #21, nguồn bàn giao đã đọc: `05127aa05a11112d49a1611579036af27d4831b6`.
Phong đã phản hồi hợp đồng shared-dir/catalog/khóa trên PR #21; Vương còn cần review bản sửa và nghiệm thu VM.
PR #20 chưa gộp code W2-Q chưa được nghiệm thu. Khi thử tích hợp, dùng checkout kết hợp đúng hai SHA và ghi rõ nguồn.
Không tự sửa `scripts/`, `docs/interface.md`, tests của Vương hoặc tài liệu của Khanh.

| Công việc | Tiến độ |
|---|---|
| Luồng D01–D04 và đối chiếu errno/trạng thái | D01/D02 có VM đạt ở ff2b3dd; D03 đã sửa phục hồi, D04 chờ chạy |
| Tạo lại Alice giữa D02 và D03 | Đã viết |
| Minh họa sticky khác quyền ghi nội dung | Đã viết trong D03 |
| Guard manifest/actor/link/dữ liệu lạ | Đã viết; kiểm tra guard cục bộ đạt |
| Log metadata, command, snapshot, CSV, checksum | Đã viết, chờ chạy luồng trên VM |
| Bàn giao ca D và giải thích cho Vương/Khanh | Có tài liệu này; chờ phản hồi |
| Giao diện helper/reset W2-Q | Đã phản hồi #21; giữ Python adapter theo hợp đồng, chờ tích hợp/nghiệm thu |
| Chạy hai lượt/reset/launcher và Vương nghiệm thu VM | Chưa hoàn tất; chạy tiếp sau xác nhận bản sửa D03 |

## Hợp đồng cần Quyền/Vương chốt

- Theo #21: giữ manifest manual-v1 và cho phép `Scenario.actor()` dùng Python adapter
  `sudo -n -u hdperm_bob -- python3 ...` để bảo toàn JSON errno; không bắt buộc đổi sang Bash.
  Phong xác nhận phương án này trong review #21, không gọi đó là nghiệm thu sudo/actor thật.
- Theo #21, reset chung không được xóa log. Scenario chỉ khôi phục fixture thuộc shared-dir;
  không tạo/xóa tài khoản, không thay nhóm, không đụng private/project.
- Vương: xác nhận CSV giữ đúng header evidence-format; các ca NOT_RUN giữ actual/exit_code/evidence_path trống; exit_code ghi các tiểu thao tác,
  errno được giữ thêm để phân biệt EACCES/EPERM/ENOENT.
- Kết thúc thành công: shared 1770, traversal 0770, readme 0644 thuộc Alice,
  Alice 0644 với nội dung gốc; các tên rename và Bob không còn. Khóa flock giải phóng khi worker thoát.
  Lượt tiếp theo chỉ phục hồi fixture đã nhận diện; không cần chạy lại setup tài khoản.
- #21 lấy khóa gốc toàn launcher và khóa shared khi reset. Scenario không gọi reset.sh lồng;
  Python adapter tiếp tục lấy khóa shared. Kiểm tra reset catalog hai lượt và khóa nonblocking
  đã được thực hiện cục bộ khi review #21 (identity ánh xạ 0, không phải VM).
- Sau khi W2-Q được review và tích hợp, cập nhật nhánh và chạy lại phần bị ảnh hưởng trước nghiệm thu.

## Cách chạy trên VM của Phong/Vương

Chỉ chạy khi reviewer đồng ý thử bản nháp theo môi trường W1-Q đã có.
Chạy ở tài khoản điều phối thông thường; không thêm sudo ở đầu lệnh:

```bash
bash demos/shared-dir/run.sh --help
bash -n demos/shared-dir/run.sh
python3 -m py_compile demos/shared-dir/scenario.py demos/shared-dir/test_scenario.py
bash demos/shared-dir/run.sh
echo "shared_dir_exit=$?"
```

Script hỏi mật khẩu sudo trước khi ghi log. Root chỉ chuẩn bị/xác minh và chụp trạng thái;
mọi phép thử đọc/ghi/tạo/xóa/đổi tên chạy trong tiến trình Bob mới, ghi UID/GID/groups.
Alice sở hữu fixture do root chuẩn bị; không gán thao tác quản trị này là phép thử của Alice.
Các denial chỉ đạt khi errno đúng và trạng thái/nội dung đúng.
Return 0 chỉ khi đủ D01–D04 đạt; lỗi thực thi trả 1, lỗi gọi CLI/khởi chạy có thể trả 2.

Chạy tiếp lần hai để kiểm tra phục hồi, giữ hai đường dẫn log riêng:

```bash
bash demos/shared-dir/run.sh
echo "shared_dir_repeat_exit=$?"
```

Không chạy reset thủ công giữa hai lượt khi kiểm tra khả năng chạy lặp của scenario.
Mỗi lượt tạo `results/raw/the-phong/<timestamp>-shared-dir-auto-r01/` độc nhất gồm
metadata.txt, terminal.log, states.txt, result.csv, notes.md và SHA256SUMS.
Nếu Vương chạy, giữ nguyên nguồn log do script tạo, nêu rõ người chạy trong bàn giao;
việc tích hợp log vào `results/raw/dai-vuong/` do Vương quyết định theo quy tắc nhóm.
Metadata có SHA/dirty status, hash code, OS/kernel/filesystem/virtualization, coordinator;
actor và mode/hash trước/giữa/sau nằm trong transcript/snapshot.
Không công bố nghiệm thu nếu nguồn dirty chưa giải thích hoặc ca còn NOT_RUN.

Sau một lỗi preflight, CSV giữ NOT_RUN. Lỗi trong một ca ghi FAIL rồi dừng;
các ca chưa tới giữ NOT_RUN. Log gốc không bị ghi đè.

Nếu script từ chối dữ liệu lạ: giữ nguyên dữ liệu, gửi terminal.log cho Vương/Quyền;
không `rm -rf`, `chmod -R 777` hoặc chạy lại setup để che lỗi.
Marker manual-v1 được giữ ở cả PR #20 và #21; xác minh nguyên văn, regular-file và O_NONBLOCK.
FIFO/marker sai kiểu bị từ chối nhanh, không chờ writer và không chạm fixture.

## Expected/actual để Vương nghiệm thu

| Ca | Trước thử | Hành động Bob | Kỳ vọng và bằng chứng bắt buộc |
|---|---|---|---|
| D01 | readme 0644 Alice; traversal 0760 | Đọc, sau đó cấp traversal 0770 và đọc lại | EACCES (13) rồi 0; nội dung đúng; quyền tệp không thay đổi |
| D02 | shared 0770; Alice 0644 và nội dung gốc | Xóa Alice | errno 0 và tên tệp biến mất |
| D03 | Tạo lại Alice, shared 1770, tên rename chưa có | Xóa, đổi tên, thử ghi 0644; sau đó group team + 0664 thử ghi và xóa tiếp | Xóa/rename EPERM (1), ghi 0644 EACCES (13), hash/inode không đổi; ghi 0664 thành công, xóa vẫn EPERM; snapshot chứng minh sticky vẫn bật; phục hồi Alice 0644/nội dung gốc |
| D04 | shared 1770, Bob chưa có tệp | Tạo/đổi tên/xóa tệp Bob | Các bước errno 0; owner là Bob tại snapshot sau tạo và trước xóa; hai tên Bob biến mất; Alice nguyên vẹn |

D03 có các tiểu kiểm tra quyền ghi; CSV vẫn giữ bốn case ID D01–D04.
Group của Alice đổi sang hdperm_team trong tiểu kiểm tra 0664 để Bob thực sự có quyền group-write;
cuối D03 trả về primary group của Alice. Sticky không quyết định quyền ghi nội dung.

## Guard và giới hạn

Root mở descriptor từng thành phần đường dẫn với O_NOFOLLOW, kiểm tra ancestor root-owned
không group/other writable; marker root:root 0600, regular, một hardlink và khớp UID/GID.
Actor phải khác root, có UID riêng, nologin, password locked, không nhóm đặc quyền;
`sudo -l -U` phải trả đúng thông báo không được cấp sudo. Chỉ ext4/xfs/btrfs.
Shared phải root:team 0770/1770; cùng filesystem với sandbox; traversal không được symlink.
Khóa flock trên shared tránh hai lượt scenario này chạy chồng nhau.
Reset khóa tạm shared về 0700 và kiểm tra toàn bộ inventory trước khi xóa/ghi fixture;
chỉ chấp nhận tên/nội dung/owner/mode đã biết, không symlink/hardlink/kiểu tệp lạ.
Không đi theo liên kết khi mở tệp; dữ liệu ngoài shared-dir không nằm trong lệnh thay đổi.

Không thay thế công cụ bảo vệ trước quản trị viên độc hại, mount can thiệp hoặc tác vụ khác
cố tình sửa fixture trong lúc demo. Nhóm chạy demo tuần tự; reset chung cần phối hợp khóa
với Quyền. Đây là dependency tích hợp cần chốt, không tự tuyên bố đã an toàn đồng thời với mọi reset khác.

## Kiểm tra cục bộ tái lập

```bash
python3 demos/shared-dir/test_scenario.py
```

Cần root cho kiểm thử tạm bằng UID số; không tạo user/group, không sửa /srv hoặc account hệ thống.
Bộ test hiện có 14 tests. Trên Ubuntu VM có UID mapping phù hợp, bao gồm kiểm tra bao gồm hai lượt D01–D04 với syscall thật
trong thư mục tạm và UID/GID số riêng. Đây là kiểm tra cô lập, vẫn cần chạy CLI thật dưới
hdperm_bob để nghiệm thu môi trường/manifest/sudo và log đầy đủ.
Lượt đầy đủ trước sửa protected_regular trên host Codex single-ID: 8 đạt, 1 SKIP; không gọi SKIP là PASS của quyền Linux.

Các test guard gồm dữ liệu lạ, sai owner ở tên quen thuộc, symlink/hardlink ra ngoài,
traversal symlink; đối chiếu ENOENT để không nhầm tệp thiếu thành sticky denial.
Thêm regression FIFO marker trả lỗi nhanh và CSV preflight/partial failure: ca chưa chạy phải để
actual/exit_code/evidence_path trống; ca đã thực thi có terminal.log. Coordinator được stub subprocess
trong các test CSV, không phải bằng chứng VM.
Kết quả bản chuẩn bị đầu nằm tại `validation.txt`; bản sửa nằm tại `validation-review-fixes.txt`.
Đây là kiểm tra cục bộ, không phải bằng chứng nghiệm thu VM.
Bản sửa protected_regular có validation-protected-regular.txt: chỉ chạy 5 PutTests mới +
2 EvidenceTests liên quan (7 đạt), không chạy lại bộ cũ không đổi.

## Phần giải thích để Khanh đưa vào slide

1. D01: biết tên tệp và có quyền đọc tệp vẫn cần x trên thư mục cha.
2. D02: xóa là gỡ tên khỏi thư mục; w+x ở thư mục cho Bob xóa tệp Alice 0644.
3. D03: sticky xét chủ tệp/chủ thư mục/đặc quyền; Bob không sở hữu Alice nên bị chặn.
   Khi tệp cho group ghi, Bob sửa nội dung được dù vẫn không xóa được: hai kiểm soát khác nhau.
4. D04: Bob sở hữu tệp của mình nên vẫn tạo/đổi tên/xóa khi có w+x ở thư mục.
5. Root/chủ thư mục là ngoại lệ; 1770 hiển thị T vì others thiếu x, sticky vẫn bật.

Đợt bàn giao tiếp theo: Vương review lại hai lỗi đã sửa và hợp đồng #21 → tích hợp nguồn W2-Q đã review → commit nguồn
→ chạy CLI hai lượt trên VM → gửi log cho Vương review → Khanh dùng bằng chứng đã xác nhận.

## Sửa theo review Vương ngày 25/10

- Manifest mở O_NOFOLLOW | O_NONBLOCK trước khi kiểm tra regular/owner/mode/nlink;
  test FIFO không có writer kết thúc trong timeout 2 giây và giữ sentinel.
- Evidence NOT_RUN khởi tạo đường dẫn trống; chỉ result của ca thực thi mới gắn terminal.log.
  Test preflight lỗi và D01 FAIL/ba ca chưa chạy kiểm tra đủ ba trường trống.
- Không sửa raw evidence/validation lần đầu. Chờ Vương review lại; không tự đóng Request changes.

## Sửa theo bằng chứng VM mới — protected_regular

Vương xác nhận trên VM Ubuntu/ext4/VirtualBox: D01/D02 đạt, D03 ghi được nội dung với
0664 và vẫn cấm unlink; lỗi EACCES xảy ra lúc put() mở lại alice.txt để khôi phục.
Nguồn kiểm chứng: #20 ff2b3dd kết hợp #21 05127aa, theo review 5644064914.
D04, lượt hai, reset và launcher trong gói đó chưa chạy. Không sửa hoặc gán lại raw log cũ.

Nguyên nhân: put() dùng O_CREAT để mở tệp Alice đã có trong shared1770 thuộc root,
không tương thích fs.protected_regular=2. Bản sửa:
- Tệp đã có: mở O_WRONLY | O_NOFOLLOW | O_NONBLOCK, không O_CREAT/O_TRUNC.
- Tệp chưa có: mở O_CREAT | O_EXCL; tệp xuất hiện giữa hai bước sẽ bị từ chối, không ghi đè.
- Kiểm tra descriptor là regular/nlink=1, inode/path còn khớp, owner/group/mode đúng
  trước khi truncate/write. Khôi phục owner/group/mode và dữ liệu như cũ; không bỏ sticky.
- Metadata mỗi lượt ghi fs.protected_regular từ /proc/sys/fs/protected_regular;
  không ghi sysctl, không đổi cấu hình bảo vệ hoặc xóa fixture thủ công.

7 kiểm tra có mục tiêu đạt: mô phỏng chặn O_CREAT trên tệp đã có; tạo EXCL; race tạo tên;
sai owner; symlink/hardlink; CSV preflight lỗi và ca FAIL/ca chưa chạy. Test mô phỏng lỗi
cho kết quả EACCES ở nguồn cũ ff2b3dd và đạt ở bản sửa. Host cục bộ đọc sysctl là 0,
không giả đó là kiểm chứng kernel protected_regular=2; không thay sysctl để chạy test.

Nhờ Vương giữ các kết quả không đổi và kiểm tra lại luồng bị ảnh hưởng D03/D04;
sau đó chạy lặp, reset/launcher còn thiếu trên checkout kết hợp đúng hai nguồn.
Kiểm tra metadata của lượt mới có fs.protected_regular=2 thực tế trên VM;
đối chiếu D03-after: Alice nội dung gốc, 0644, UID/GID Alice, shared1770, rồi D04.
Không tự resolve review/approve/merge trước khi người kiểm thử xác nhận.
