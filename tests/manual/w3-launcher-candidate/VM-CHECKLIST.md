# W3 — Checklist VM cho candidate launcher

Chủ việc: Vương. Soạn ngày 02/11/2026 theo phản hồi review của Quyền.
**Đây là kế hoạch chưa thực thi; mọi ca dưới đây đang NOT_RUN.** Không phải
collector, kết quả regression hoặc bằng chứng VM mới. Tài liệu này đi cùng mã candidate khi tích hợp; đọc SHA/tree từ Git checkout thực tế.
Chưa chạy VM, đổi pin hay đóng gói collector.

## Nguồn phải ghi trước khi chạy

- Nền patch: commit `547879598149187f46c1a93efda366c059311418`, tree
  `64b24133511c7b0a96b28f0150cdb3b654c969dc`.
- Artifact review nguồn lịch sử: `launcher-fix-5478795.patch` (artifact review lịch sử, không kèm trong candidate),
  SHA256 `ccb5407aa09aee1cfabb4401578fc31128db8ea4a629042b14937c60c140cf61`.
  Hash trên chỉ nhận diện artifact review gốc. Candidate có README/docs bổ sung;
  định danh bằng SHA/tree Git, không dùng hash artifact làm hash candidate.
- Candidate SHA/tree: lấy từ checkout đang kiểm, không tự ghi SHA vào chính
  nội dung commit đó. Khi bàn giao, ghi `git rev-parse HEAD`, `git rev-parse 'HEAD^{tree}'`,
  `git status --short` và hash diff đã áp dụng. Không gọi cây đã sửa là nguyên
  baseline 5478795. Không dùng sparse checkout làm đầu vào collector đầy đủ.
- Quyền/Vương thực hiện checklist sau khi
  nhận đúng candidate đã được chốt; lưu bằng chứng riêng, không ghi đè r01.

## Đầu vào và cách quan sát

1. VM Ubuntu đúng môi trường demo, có snapshot phục hồi trước kiểm; account
   thường điều phối không phải `hdperm_alice`/`hdperm_bob`/`hdperm_outside`. Có Terminal A chạy demo và
   Terminal B độc lập để quan sát/phục hồi nếu A đóng. Không còn lượt demo/reset
   khác. Xác minh trạng thái VM ban đầu theo hướng dẫn dự án; không tự setup/reset
   để bỏ qua guard đang lỗi.
2. Có Linux `/proc`, Python hỗ trợ `os.pidfd_open` và
   `signal.pidfd_send_signal`, prctl child-subreaper; account có sudo hợp lệ.
   Ghi OS/kernel/Python, user/UID/groups, `tty`, chính sách sudo có hiệu lực
   (`sudo -l`, chủ VM đối chiếu Defaults và cấu hình liên quan). Phải xác nhận
   `use_pty` có hiệu lực, không suy ra chỉ từ phiên bản sudo; không sửa sudoers.
3. Từ thư mục gốc checkout candidate, Terminal A xác thực bằng `sudo -v`, sau đó
   `sudo -n -v`. Chỉ nhập mật khẩu ở bước xác thực đã chủ động thực hiện trước
   ca; không đưa mật khẩu vào log/pipe. Nếu có prompt giữa scenario thì ghi lỗi,
   dừng lượt; không nhập tiếp để biến lượt thành đạt.
4. Chạy CLI trực tiếp trước. Sau đó cần một lượt `all` với cách cấp stdin và thu
   stdout/stderr tương đương collector W3; mô tả rõ harness/lệnh thực tế dùng.
   Chưa chạy collector cũ trên nguồn mới hoặc sửa pin chỉ để thực hiện bước này.
   Nếu chưa có harness đã đối chiếu thì ghi ca tương đương collector NOT_RUN;
   CLI trực tiếp đạt chưa chứng minh pipe/use_pty của collector đạt.

Lệnh quan sát ở Terminal B (chỉ đọc; giữ output trước/trong/sau ca):

```bash
date -Is
ps -eo user:20,pid,ppid,pgid,sid,tty,lstart,stat,args --forest
sudo lslocks -o PID,COMMAND,TYPE,MODE,PATH
sudo stat -Lc 'device=%d inode=%i mode=%a owner=%u:%g path=%n' /srv/hdh-permissions-demo
```

Nếu phiên bản `lslocks` không hỗ trợ cột, xem `lslocks --help` rồi ghi lệnh thay
thế và giới hạn quan sát. Khóa là `flock` trên FD thư mục
`/srv/hdh-permissions-demo`, không phải tệp `.lock` để xóa. Đối chiếu PID helper
Python thực, nhánh sudo monitor và FD/inode bằng `/proc/<pid>/fd`, `/proc/locks`
với quyền chủ VM khi cần. `ps`/`lslocks` riêng lẻ không chứng minh không còn worker.

Trước signal, ghi PID/start-time/UID coordinator và helper, PPID/ancestor,
command line và SID/TTY; kiểm lại ngay trước tác động. Start-time là field 22
của `/proc/<pid>/stat` (phải parse sau dấu `)` cuối của comm, không cắt cột bằng
`awk '{print $22}'`). Ghi cả cây con, actor/root worker và các PID được reparent
trong ca, không tìm chỉ theo tên `python`/`sudo`. Không dùng kill theo tên hoặc
PID từ ca trước. Nếu mất liên hệ cây tiến trình, chuyển sang xử lý thủ công.

## Ma trận và tiêu chí

Mỗi hàng chạy thành lượt riêng; quan sát worker/khóa trước khi bắt đầu lượt sau. V08a và V08b là hai lượt độc lập; đóng Terminal
có thể tác động nhiều tiến trình khác với gửi SIGHUP riêng coordinator.
Sau mỗi lệnh ghi exit code ngay ở Terminal A bằng `printf 'exit=%s\n' "$?"`.
Không pipeline CLI trực tiếp vì có thể thay TTY hoặc che exit code.

| Ca | Thao tác trên VM | Kỳ vọng và bằng chứng |
| --- | --- | --- |
| V01–V03 | Lần lượt `bash scripts/run_demo.sh private`, `bash scripts/run_demo.sh group-share`, `bash scripts/run_demo.sh shared-dir` | Mỗi lượt exit 0, scenario hoàn tất theo verifier của nó; không có prompt giữa lượt; user/groups/TTY coordinator đúng; không còn worker sống, khóa được thả. Lưu log scenario nguyên byte và exit code. |
| V04 | `bash scripts/run_demo.sh all` | Thứ tự private → group-share → shared-dir, exit 0; khóa giữ liên tục qua reset và cả ba scenario; không prompt giữa lượt; worker hết trước unlock. |
| V05 | Lượt `all` với stdio tương đương collector đã đối chiếu | Như V04; lưu chính xác harness/argv, fd/TTY và provenance. Không dùng kết quả V04 thay hàng này. |
| V06 | Chạy `all`, Ctrl+C tại Terminal A khi scenario còn chạy | Không bắt đầu scenario tiếp; coordinator thường trả 130; root helper thu hồi cả cây worker rồi mới unlock. Lưu thời điểm ngắt, cây trước/sau và exit code thực. |
| V07 | Lượt mới `all`, gửi SIGTERM riêng tới coordinator đã xác minh từ B | Như V06: patch chuyển SIGTERM thành KeyboardInterrupt. Gửi tới coordinator, không vô tình sudo monitor/holder hoặc cả nhóm shell. Ghi chính xác target và thời điểm. |
| V08a | Lượt mới đang chạy, gửi SIGHUP riêng tới coordinator đã xác minh từ B | Chưa có handler SIGHUP trong patch; ghi exit/signal thực, trạng thái helper/worker/khóa. Không mặc định cleanup đạt. Nếu owner mất hoặc không quan sát được thứ tự cleanup/unlock, ghi FAIL/NOT_VERIFIED và xử lý thủ công. |
| V08b | Lượt mới đang chạy, đóng Terminal A; quan sát từ B | Ghi signal/thay đổi cây và khóa thực tế. Patch chỉ xử lý rõ SIGINT/SIGTERM, chưa có handler SIGHUP: không mặc định kỳ vọng 130 hoặc cleanup thành công. Chỉ đạt yêu cầu đóng Terminal khi chứng minh không còn worker và không unlock sớm; nếu owner mất, giữ NOT_VERIFIED/FAIL và phục hồi thủ công. |
| V09 | Khi `all` chắc chắn đang giữ khóa, từ B chạy `sudo -n bash scripts/reset.sh` | Reset cạnh tranh trả lỗi, không sửa sandbox; launcher đang chạy không bị ảnh hưởng. Lưu stderr/exit, holder và trạng thái sandbox trước/sau. Không chạy reset sau khi launcher đã xong rồi gọi đó là kiểm tranh khóa. |
| V10 | Khi một launcher giữ khóa, từ B đã xác thực chạy `bash scripts/run_demo.sh private` | Launcher thứ hai bị từ chối trước reset/scenario; lượt thứ nhất tiếp tục. Ghi phân biệt hai coordinator/nhánh helper và exit code. |
| V11 | Fault injection helper chết trong lượt `all`, theo kế hoạch bên dưới | Coordinator phát hiện helper mất, không chạy ca tiếp, thử cleanup-launch có root; ghi kết quả recovery và worker còn lại. Không tuyên bố giữ khóa xuyên sự cố helper chết. |
| V12 | Fault injection scenario exit nhưng còn worker, theo kế hoạch bên dưới | Helper phát hiện/thu hồi worker; `leftovers > 0` làm coordinator dừng trước scenario tiếp dù scenario exit 0. Worker hết trước unlock. Không chỉ kiểm tiến trình scenario trực tiếp. |

SIGTERM gửi helper không mô phỏng helper chết: helper đang dùng
`ignore_cancellation()` nên bỏ qua SIGINT/SIGTERM. SIGKILL helper thực làm kernel
đóng FD và thả flock; không có bảo đảm khóa liên tục trong V11. Không cho một
reset/launcher mới chạy vào khoảng hở đó. Recovery `cleanup-launch` chỉ nhằm
thu hồi cây thuộc coordinator còn sống, không sửa dữ liệu hoặc tự retry.

V11/V12 cần chủ VM chuẩn bị trước cách tạo lỗi có kiểm soát và phạm vi target:

- V11: xác định chính xác root Python helper giữ FD/inode của lượt hiện tại,
  bảo đảm không có tác vụ cạnh tranh; chủ VM ghi signal dự định, snapshot và
  cách phục hồi trước khi thực hiện. Không hard-kill sudo monitor tùy đoán,
  coordinator hoặc mọi tiến trình tên giống nhau. Tài liệu này không cung cấp
  lệnh kill PID chưa xác minh.
- V12: patch hiện có test offline worker giả/orphan, chưa có fixture VM đã
  review. Cần harness tối thiểu tạo worker thuộc đúng cây coordinator, ghi PID,
  start-time/UID và cho scenario fixture thoát; không đổi actor/scenario thật
  rồi gọi đó là regression nguồn candidate. Kiểm harness riêng, ghi rõ đây là
  kiểm fault injection bổ sung. Nếu chưa có harness hoặc chưa được chủ VM
  chấp nhận cách thực hiện, V12 là NOT_RUN, không dùng offline để điền PASS.
- Không ép lỗi bằng cách phá `/proc`, đổi mount, sửa quyền sandbox hay chèn
  worker lạ vào lượt sản xuất. Không tự mở rộng sửa mã vì chưa có fixture.

## Điều kiện dừng và phục hồi

Dừng chuỗi ngay khi có prompt bất ngờ, helper mất, worker còn sót, không đọc được
cây/identity hoặc `MANUAL ACTION REQUIRED`. Không chạy lại launcher/reset/collector
để thử vận may. Giữ Terminal B và lưu log/cây/khóa trước thao tác phục hồi.
Làm theo [hướng dẫn MANUAL ACTION REQUIRED](MANUAL-RECOVERY.md), gồm nhận diện
lượt/worker/holder, tín hiệu qua pidfd và probe khóa chỉ sau khi worker đã hết.

- `retaining launcher lock` / `lock helper still alive; not killed`: có thể
  holder vẫn bảo vệ worker. Chủ VM phải đối chiếu lượt/PID/start-time/UID,
  ancestor, toàn bộ worker kể cả root/session khác và FD/inode khóa; thu hồi
  worker đã nhận diện rồi chứng minh không còn worker sống trước khi giải phóng
  holder. Không xóa/đổi tên thư mục để vượt khóa. SIGINT/SIGTERM có thể bị bỏ qua.
- `worker recovery failed`: không coi là cleanup đạt; nếu coordinator đã thoát,
  không chạy lại lệnh cleanup-launch với PID cũ. OwnerScope đòi owner còn đúng
  start-time/UID và là ancestor của helper; lệnh root tùy ý từ shell khác không
  đáp ứng quan hệ này. Chủ VM dùng cây/identity đã lưu để quyết định phục hồi.
- Không đủ dữ liệu định danh hoặc còn worker trạng thái không thể thu hồi:
  giữ VM cách ly khỏi lượt kiểm mới, báo Vương/Quyền xử lý trực tiếp. Nếu phục
  hồi bằng snapshot thì ghi rõ; không nhận dữ liệu sau restore là hoàn tất ca.

## Hồ sơ cần bàn giao

Mỗi ca ghi: mã ca, NOT_RUN/PASS/FAIL/NOT_VERIFIED; nguồn SHA/tree và dirty-state;
VM/OS/kernel/Python/sudo/use_pty; user/UID/groups/TTY; thời gian/argv/harness;
exit code và prompt; cây PID/start-time/UID/ancestor trước-trong-sau; holder/FD/
inode khóa; log scenario và cleanup nguyên byte; hành động phục hồi, giới hạn
quan sát. Nếu không quan sát được thứ tự worker hết → unlock, ghi chưa xác minh
thay vì suy ra từ ảnh chụp cuối lượt. Không cần kéo dài scenario hoặc sửa actor
chỉ để lấy ảnh; nêu rõ cửa sổ quan sát bị bỏ lỡ.

Giữ một nguồn bằng chứng chính trong thư mục output mới trên VM. Khi được giao
đóng gói mới lập SHA256/manifest, không sửa log, snapshot hay checksum r01.
Đủ các hàng áp dụng và giải quyết lỗi cụ thể mới đánh giá sẵn sàng chốt nguồn
regression/collector mới; checklist này chưa cấp kết luận nghiệm thu W3.
