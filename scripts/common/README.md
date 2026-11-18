# Hạ tầng chung — Quyền
W1-Q: làm theo [hướng dẫn setup thủ công](week1-setup.md), rồi chạy:
```bash
sudo bash scripts/common/verify-week1-env.sh
```
Verifier chỉ đọc cấu hình nền; cần chạy trên VM và giữ log trước bàn giao.
Xem [tiến độ W1-Q](../../docs/plan/w1-quyen.md).
Tuần 2 mới triển khai setup.sh, reset.sh, run_demo.sh và helper chuyển user.

## Candidate launcher W3 — chờ kiểm VM

`run_demo.sh` gọi coordinator thường trong `launcher.py`. Coordinator kiểm
`sudo -n -v` ở Terminal gốc rồi mở helper root chỉ để validate/reset và giữ khóa.
Helper báo sẵn sàng sau khi guard/reset đạt; coordinator mới chạy scenario bằng
user/session/TTY ban đầu, không qua bước sudo root → sudo về user.
Coordinator bật Linux child-subreaper để worker mồ côi vẫn thuộc cây tiến trình
của lượt này. Helper root thu hồi cây worker bằng pidfd trước khi thả khóa;
scenario đã exit0 nhưng còn worker cũng làm launcher thất bại, không chạy ca tiếp.
Helper kiểm coordinator PID/start-time/UID và quan hệ ancestor, loại chính nhánh
helper khỏi mục tiêu. Nếu không chứng minh được cleanup hoàn tất, helper giữ khóa
và báo MANUAL ACTION REQUIRED; coordinator không kill helper vì timeout.
SIGINT/SIGTERM được xử lý có kiểm soát khi cleanup; actor syscall và mã scenario
không thay đổi. Cần Linux procfs, prctl child-subreaper và pidfd signal support.

Nếu helper chết, coordinator dừng và thử cleanup phạm vi lượt bằng lệnh root
cleanup-launch, không reset dữ liệu. Nếu recovery không chạy được thì báo cần
xử lý thủ công. SIGKILL đối với tiến trình giữ khóa làm kernel thả flock; không
coi recovery là bảo đảm khóa chưa từng mất hoặc tự tiếp tục regression. Không
tự chạy lại launcher/reset khi đang có cảnh báo cleanup/khóa cần kiểm tra.

Khi chạy thủ công, xác thực trước ở Terminal (`sudo -v`) rồi dùng CLI cũ:
`bash scripts/run_demo.sh private|group-share|shared-dir|all` (chọn một giá trị).
Không sudo cả launcher. Collector đã xác thực đầu buổi; không dùng mật khẩu trong
pipe hoặc tắt use_pty. Nếu kiểm xác thực không tương tác lỗi, dừng và xác thực lại
ở Terminal trước lượt mới; không tiếp tục lượt lỗi như đã hoàn tất.

Kiểm offline mới, không sudo/VM/scenario thật:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s scripts/common -p 'test_launcher*.py' -v
```

Test dùng file lock, pipe, pseudo-terminal, worker/actor giả ở session khác và
nhánh orphan thật; guard/reset được mock trong test protocol, không thay thế
kiểm quyền hoặc sudo thật. Kiểm CLI còn xác nhận không tạo cache trong nguồn.
Cần kiểm trên VM có use_pty: cả ba scenario, all, cạnh tranh reset/launcher, lỗi/ngắt,
helper mất và không còn worker mồ côi trước khi nhận bản sửa đạt. Chưa đổi pin
collector; source đã sửa phải có SHA/tree mới, không nhận là chạy nguyên 5478795.

Hướng dẫn đi cùng candidate: [xử lý MANUAL ACTION REQUIRED](../../tests/manual/w3-launcher-candidate/MANUAL-RECOVERY.md)
và [checklist kiểm VM có use_pty](../../tests/manual/w3-launcher-candidate/VM-CHECKLIST.md).
Ghi SHA/tree bằng Git tại checkout thực tế khi bàn giao; chưa có kết quả VM.
