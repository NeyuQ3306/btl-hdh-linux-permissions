# W3 — xử lý MANUAL ACTION REQUIRED

Vương, 02/11/2026. Tài liệu bổ sung cho patch
`launcher-fix-5478795.patch` (artifact review lịch sử, không kèm trong candidate), SHA256
`ccb5407aa09aee1cfabb4401578fc31128db8ea4a629042b14937c60c140cf61`.
Đây là quy trình dự kiến để chủ VM kiểm trên candidate; chưa thực thi hoặc nghiệm thu.
Patch review gốc được giữ nguyên; hướng dẫn này đi cùng mã candidate khi tích hợp. [Checklist VM](VM-CHECKLIST.md) ghi các ca cần kiểm.

## 1. Dừng chuỗi và nhận diện đúng lượt

Không chạy launcher/reset/setup/collector mới, không restore, xóa sandbox hoặc
xóa tệp để “gỡ khóa”. Giữ Terminal lỗi và mở Terminal quản trị riêng trên cùng VM.
Lưu stdout/stderr, thời điểm, scenario đang chạy, SHA/tree/dirty-state và run-dir
của lượt; không ghi vào capture đã chốt checksum. Chỉ chủ VM thực hiện phục hồi.

Ba thông báo có ý nghĩa khác nhau:

| Thông báo | Điều đã biết | Chưa được suy ra |
|---|---|---|
| `retaining launcher lock` | Cleanup ném exception; helper vào vòng ngủ giữ nguyên lock context | Worker đã hết hoặc helper sẽ tự thử lại |
| `lock helper still alive; not killed` | Coordinator chờ helper quá 10 giây | Helper chắc chắn treo hoặc có thể kill an toàn |
| `worker recovery failed` | Lệnh recovery lỗi hoặc quá 15 giây | Không còn worker/recovery process; khóa vẫn được giữ |

Helper không tự thử cleanup lại sau khi vào vòng ngủ giữ khóa. `clean` hoặc
`release` gửi thêm cũng không đưa nó ra khỏi vòng này. Timeout recovery có thể
chỉ dừng tiến trình `sudo` được chờ, không chứng minh mọi con của nó đã hết.

## 2. Chụp tiến trình và khóa trước khi tác động

Từ checkout candidate, ghi đầu ra các lệnh sau vào hồ sơ phục hồi mới, ngoài
source/capture lịch sử. Lệnh quan sát không gọi reset hoặc scenario:

```bash
date --iso-8601=seconds
id
uname -a
git rev-parse HEAD HEAD^{tree}
git status --porcelain=v1 --untracked-files=all
sudo -v
sudo ps -e -o user:20,uid,pid,ppid,pgid,sid,tty,lstart,stat,args --forest
sudo lslocks
sudo stat -Lc 'device=%d inode=%i mode=%a owner=%u:%g %n' /srv/hdh-permissions-demo
sudo cat /proc/locks
```

`environment.lock()` mở **thư mục `/srv/hdh-permissions-demo`** rồi `flock(LOCK_EX |
LOCK_NB)` trên descriptor đó; không có tệp `.lock` để xóa. Đối chiếu device/inode
với `/proc/locks`, và descriptor trong `/proc/<PID>/fd` cùng
`/proc/<PID>/fdinfo/<FD>`. `lslocks` chỉ là một nguồn đối chiếu; không thấy dòng có
đường dẫn không đủ chứng minh khóa đã hết. Có thể cần root để đọc `/proc`.

Lập bảng riêng cho từng PID nghi vấn:

| Vai trò | PID | start-time tick (field 22 stat) | UID | PPID/ancestor | SID/TTY | cmdline/cwd | FD/khóa |
|---|---|---|---|---|---|---|---|
| Coordinator `launcher.py <scenario>` | | | | | | | |
| sudo monitor / helper root `environment.py launch ...` | | | | | | | |
| scenario, sudo worker, actor / recovery helper | | | | | | | |

Cmdline của helper có `--coordinator-pid` và `--coordinator-start`, dùng để đối
chiếu với coordinator còn sống. Không chỉ dùng tên tiến trình, UID actor hoặc
TTY: nhiều lượt có thể trùng tên, và worker có thể ở SID/TTY khác. `start-time`
là tick kể từ boot, không phải giờ hiển thị bởi `ps`; `/proc/<PID>/stat` phải parse
sau dấu `)` cuối vì tên comm có thể chứa dấu cách/ngoặc.

Đọc một PID đã chọn (thay `12345` bằng PID vừa quan sát):

```bash
sudo python3 - 12345 <<'PY'
import json, os, pathlib, sys
p = pathlib.Path('/proc') / str(int(sys.argv[1]))
a = p.joinpath('stat').read_text().rsplit(')', 1)[1].split()
print(json.dumps(dict(pid=int(p.name), ppid=int(a[1]), state=a[0],
    start=int(a[19]), uid=p.stat().st_uid,
    cmdline=p.joinpath('cmdline').read_bytes().replace(b'\0', b' ').decode(errors='replace'),
    cwd=os.readlink(p/'cwd')), ensure_ascii=False))
PY
```

Nếu PID biến mất/đổi identity, đọc lại bảng và không dùng identity cũ để gửi tín
hiệu. Lưu cây toàn VM trước/sau vì worker có thể đã reparent sang PID 1 khi
coordinator chết. Không còn quan hệ ancestor thì cần bằng chứng đã ghi trước đó;
không được đoán worker theo tên. Không xác định được đầy đủ thì dừng, giữ hiện
trạng và chuyển chủ VM điều tra, chưa giải phóng khóa.

## 3. Thu hồi worker rồi mới cho holder thoát

1. Xác định lượt nào cần phục hồi và loại tiến trình của lượt khác khỏi danh sách.
   Nếu coordinator còn hoạt động bình thường và chưa trong nhánh giữ khóa, dùng
   cơ chế ngắt đã thiết kế để yêu cầu cleanup; quan sát kết quả trước bước thủ công.
2. Nếu đã ở nhánh giữ khóa, giữ holder còn sống. Chủ VM xác minh từng worker bằng
   PID/start-time/UID cùng cây quan hệ đã ghi, dừng worker bằng tín hiệu có kiểm
   identity và pidfd, theo thứ tự INT → đợi → TERM → đợi → KILL nếu còn sống.
   Không signal theo wildcard, tên, toàn UID hoặc toàn process group. Quét lại cả
   cây sau mỗi giai đoạn để phát hiện con mới/reparent; không mặc định danh sách
   PID ban đầu đã đầy đủ.
3. Chỉ khi tất cả worker của lượt đã biến mất hoặc ở Z/X, không còn worker sống
   ở SID khác và không còn recovery helper chạy, mới xem xét kết thúc holder.
   Z/X không còn thực thi nhưng vẫn ghi nhận việc reap; zombie tồn tại kéo dài cần
   kiểm parent. Nếu có tiến trình D hoặc không chứng minh được phạm vi: **dừng,
   không giải phóng khóa**.
4. Helper trong `ignore_cancellation()` bỏ qua INT/TERM. Sau khi chứng minh bước 3,
   chủ VM mới kết thúc đúng holder bằng pidfd/SIGKILL; đây là giải phóng khóa thủ
   công sau sự cố, không phải cleanup thành công. Kiểm cả sudo monitor và mọi FD
   cùng giữ descriptor: một PID chết chưa đủ chứng minh toàn bộ khóa đã mất.
5. Chụp lại cây tiến trình, `/proc/locks`, FD và device/inode. Kiểm khóa không còn
   bằng probe chỉ đọc bên dưới. Nếu khóa còn, xác định holder thực tế, không reset
   thử. Khi không còn worker/holder và khóa đã rảnh, ghi kết luận phục hồi; chỉ sau
   đó mới `sudo -n bash scripts/verify.sh` (sau khi đã xác thực ở Terminal quản trị). Verify đạt là kiểm môi trường, chưa phải PASS
   scenario. Lượt dở vẫn FAIL/INTERRUPTED; lượt chạy mới phải có hồ sơ riêng.

Mẫu gửi **một** tín hiệu đã chọn, chỉ dùng sau khi hoàn tất xác minh phạm vi ở
trên. Thay bốn giá trị mẫu bằng PID/start-time/UID/signal đã ghi cho chính target;
không copy nguyên ví dụ. pidfd được mở trước khi kiểm identity để tránh PID tái sử
dụng giữa kiểm và signal. Mẫu này không tự chứng minh target thuộc lượt cần xử lý:

```bash
sudo python3 - 12345 987654 1000 TERM <<'PY'
import os, pathlib, signal, sys
pid, start, uid = map(int, sys.argv[1:4])
sig = {'INT': signal.SIGINT, 'TERM': signal.SIGTERM, 'KILL': signal.SIGKILL}[sys.argv[4]]
fd = os.pidfd_open(pid)
try:
    p = pathlib.Path('/proc') / str(pid)
    a = p.joinpath('stat').read_text().rsplit(')', 1)[1].split()
    if int(a[19]) != start or p.stat().st_uid != uid:
        raise SystemExit('Identity changed; no signal sent')
    signal.pidfd_send_signal(fd, sig)
finally:
    os.close(fd)
PY
```

Probe dưới đây chỉ thử khóa trên đúng thư mục hiện hữu rồi đóng FD, không đổi dữ
liệu. Chỉ chạy sau khi đã chứng minh worker hết; probe thành công không thay thế
việc kiểm worker. Nếu thư mục bị thay/symlink hoặc inode khác bản chụp ban đầu,
dừng điều tra; không dùng kết quả inode mới để kết luận khóa cũ đã rảnh.

```bash
sudo python3 - <<'PY'
import fcntl, os
fd = os.open('/srv/hdh-permissions-demo', os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC)
try:
    s = os.fstat(fd)
    print('device=', s.st_dev, 'inode=', s.st_ino, flush=True)
    fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    print('Lock available at probe time only')
finally:
    os.close(fd)
PY
```

## 4. Helper/coordinator đã chết hoặc mất Terminal

- Holder bị SIGKILL: kernel có thể thả flock trước cleanup. Dừng mọi lượt cạnh
  tranh; ghi khoảng thời gian khóa không còn được bảo vệ. Không gọi recovery là
  bảo đảm “khóa chưa từng mất”. Chưa chạy reset trong lúc còn worker.
- `cleanup-launch` chỉ phục vụ recovery do coordinator còn sống tạo làm con.
  `OwnerScope` kiểm UID/start-time và đòi coordinator là ancestor của helper.
  **Không gọi lệnh này từ Terminal mới với PID sao chép**: nó không phải công cụ
  quản trị phục hồi độc lập và thường bị từ chối quan hệ ancestor. Khi coordinator
  chết, không dùng PID đã tái sử dụng thay thế nó.
- SIGHUP/đóng Terminal chưa có handler rõ trong patch. Có thể mất coordinator,
  helper hoặc quan hệ cây; phải đối chiếu bằng chứng trước/sau. Không hứa cleanup
  hay giữ khóa như SIGINT/SIGTERM khi chưa có kết quả VM.

Biên bản kết thúc ghi người xử lý, nguồn candidate, lượt lỗi, identity target,
lệnh/tín hiệu đã dùng, worker/lock trước-sau, kết quả verify và giới hạn còn lại.
Chưa đủ bằng chứng thì ghi **chưa phục hồi an toàn**, giữ điểm dừng và nhờ chủ VM
điều tra; không xóa log hoặc cài lại VM để thay thế kết luận.
