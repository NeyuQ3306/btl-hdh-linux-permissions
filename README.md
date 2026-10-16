# Demo cgroups v2 trên Linux

Bài tập lớn Hệ điều hành — nhóm Minh Quyền, Văn Việt, Thế Phong, Đại Vương, Thế Khanh.

## Trạng thái
Nhánh tích hợp có script kiểm tra cấu hình và điểm chạy `scripts/run_demo.sh check`.
CPU (PR #5), RAM (PR #6) và collector (PR #7) đang ở nhánh riêng; chưa tích hợp,
chưa nghiệm thu tuần 1 trên main. Xem đánh giá ngày 16/10 bên dưới.
Kế hoạch: 4 tuần, demo CPU/RAM, báo cáo tối đa 10 phút.

## Bắt đầu
1. Đọc `CONTRIBUTING.md` và file phân công trong `docs/`.
2. Dùng Ubuntu 24.04 LTS trong VM; cấu hình tham khảo 2 vCPU, 4 GB RAM, 25 GB đĩa.
3. Ghi phiên bản kernel, systemd, Python; kiểm tra cgroup2fs và controller cpu/memory, quyền sudo.
4. Quyền và Vương chốt `docs/interface.md`, `docs/data-format.md` trước khi tích hợp.
5. Mỗi nhiệm vụ dùng một Issue và một nhánh ngắn; tạo PR vào main.

## Thí nghiệm dự kiến
- CPU: lượng việc cố định, baseline/50%/25%, ít nhất 3 lần mỗi cấu hình.
- RAM: cấp phát/chạm/giữ khoảng 400 MiB; baseline và MemoryMax=200M, MemorySwapMax=0.
- Lưu dữ liệu thật và commit SHA; quan sát đúng cgroup, thu bằng chứng cuối trước khi mất unit.

Lệnh chạy hoàn chỉnh sẽ được bổ sung sau nghiệm thu tuần 1. Không có kết quả mô phỏng trong bộ khung này.

## Trách nhiệm
Xem bảng trong CONTRIBUTING.md. Không upload VM, video hoặc dữ liệu cá nhân. Video dự phòng lưu riêng, ghi liên kết truy cập phù hợp trong docs/release.md.

## Môi trường đã xác nhận của Quyền

- Máy ảo: VirtualBox.
- Hệ điều hành: Ubuntu 24.04.5 LTS.
- CPU: 1 vCPU.
- RAM: 4 GB.
- PID 1: systemd.
- cgroups v2: đã xác nhận `/sys/fs/cgroup` có kiểu `cgroup2fs`.
- Có các controller `cpu`, `memory` và `pids`.
- Đã cài Python 3, Git, htop và VS Code.

Môi trường đã sẵn sàng để phát triển; chưa kiểm thử demo giới hạn CPU/RAM.

## Kiểm tra cấu hình giới hạn cgroups v2

Chạy trong Ubuntu VM đã cài systemd, sử dụng cgroups v2
và tài khoản có quyền sudo.

Từ thư mục gốc repository:

```bash
bash scripts/common/check_limits.sh
```

Chạy bằng tài khoản thường, không thêm sudo trước lệnh trên.
Script sẽ yêu cầu quyền sudo để tạo và dừng service.

Script thực hiện:
- Tạo service tạm thời chạy bằng tài khoản hiện tại.
- Đặt CPUQuota=50%, MemoryMax=200M, MemorySwapMax=0.
- Lấy đường dẫn ControlGroup thực tế từ systemd.
- Đọc cpu.max, memory.max và memory.swap.max để đối chiếu.
- Tự dừng service khi kết thúc.

Kết quả thành công:

```text
CPU: 50000 / 100000
RAM: 209715200 bytes
Swap: 0 bytes
PASS: Cấu hình CPU 50%, RAM 200 MiB, swap 0.
```

CPUQuota=50% tương ứng nửa thời gian của một CPU.
MemoryMax=200M tương ứng 200 MiB.

Bài kiểm tra này dùng sleep để xác minh cấu hình, chưa kiểm chứng
throttling khi chạy tải CPU hoặc OOM khi vượt giới hạn RAM.

Bằng chứng chạy thử được lưu tại:
results/raw/minh-quyen/20261014-082531-check-limits/

## Điểm chạy chung

```bash
bash scripts/run_demo.sh --help
bash scripts/run_demo.sh check
```

Đường dẫn script được xác định theo chính file nên gọi bằng đường dẫn tuyệt đối
từ thư mục khác cũng được. Không truyền tham số hoặc dùng --help: mã 0;
lệnh lạ/thừa tham số: mã 2. Lệnh check trả nguyên mã thoát của check_limits.sh.
CPU và memory chưa được mở qua điểm chạy chung vì giao diện chưa chốt.

## Rà soát tuần 1 — 16/10/2026, giờ Việt Nam

**Chưa đủ điều kiện chốt tuần 1.** Đối chiếu CONTRIBUTING.md và bản phân công
docs/Phan_cong_cgroups_v2_5_thanh_vien.docx (Git blob
cbca8f1962f804840c5240c30b4e3e620277da79).
Main tại f3c8b012e5063de3f915ef3bdc1d0d266705883b.
Đã kiểm tra đủ 7 nhánh hiện có, PR #2–#7, review và comment.
PR #1 đã được gộp theo lịch sử main; các PR #2–#7 hiện còn mở.
Tại thời điểm rà soát, #2–#7 đều chưa có review được gửi; khả năng merge của
GitHub không thay thế nghiệm thu hoặc chạy trên VM.

| Người | Nguồn bàn giao đã kiểm tra | Kết luận / còn thiếu |
|---|---|---|
| Quyền | PR #3, HEAD 3fe14fd trước lần bổ sung này; có check_limits.sh, log PASS và README | Đã bổ sung run_demo.sh trong PR này; còn tích hợp CPU/RAM/collector, thử tải, Ctrl+C và review của Vương |
| Việt | PR #5, 97b051fe57df451d8be5ebd700250880c89d9afa | Có workload --iterations, runner, log baseline/50% và throttling; hash nguồn không khớp metadata, chưa chốt giao diện/review/chạy lại |
| Phong | PR #6, 73b34f0707cd996bee24ab50a9659e221460f4a7 | Có workload --mib/--block-mib/--hold-seconds, baseline 400 MiB hoàn tất và journal Result=oom-kill; chưa memory.events/CSV, review và thử lại cleanup |
| Vương | PR #7, f4ff8aba8beff952f3b3923ab1b45708e3e4dc9b | Có collector, schema, checklist và bàn giao; chạy lại 22/22 unittest đạt với dữ liệu giả; chưa chạy phối hợp CPU/RAM thật, chưa chốt schema/review |
| Khanh | PR #4, bcdf89c00ff5eee24a2ff271f8fd0e14307fa86a | Có đề cương 28 dòng; chưa thấy docs/qa.md và nhật ký tự chạy workload trong bàn giao |

### CPU: xác minh nguồn trước khi công nhận số đo

Hai metadata trong results/raw/viet/ ghi SHA256 workload:
2eb6deb94602dd3153b2e2ed288d661bd8abab1b418e3a368ddc62f3157079b4.

Nội dung chính xác của workloads/cpu/cpu_work.py tại commit 97b051f
(Git blob 27d134be56aac53c4db3e739c2b1ba01fda18e49, không có newline cuối)
cho SHA256:
27f7166c7a7f27f13b68a3a533656776c944d9985e964890343657e31e2f92cd.

Thêm newline cuối vẫn không khớp. Chưa xác định nguồn thật đã chạy; giữ nguyên
log cũ. Cần Việt cung cấp đúng snapshot khớp hash hoặc đo lại từ commit đã chốt.
Log quota50 có delta nr_throttled=217 và throttled_usec=11455051;
đây là nội dung log đã bàn giao, chưa đủ để gắn kết quả với nguồn hiện tại.

### RAM và vòng đời collector

Phong đã xác nhận giao diện hiện tại tại
https://github.com/NeyuQ3306/btl-hdh-cgroups-v2/pull/2#issuecomment-6196359532 :
workloads/memory/memory_work.py --mib 400 --block-mib 10 --hold-seconds 5.
Mã 2 có thể là tham số sai hoặc MemoryError; cần đọc stderr để phân biệt.

Runner RAM hiện chạy workload bằng root (chưa có --uid) và không có trap
EXIT/INT/TERM; cần Phong bổ sung hoặc thống nhất chuyển trách nhiệm này sang
runner chung. Cleanup hiện chỉ nằm ở cuối luồng chạy bình thường, chưa phải
bằng chứng đã dọn trong mọi trường hợp lỗi/ngắt.

Collector #7 yêu cầu wrapper chờ ready.json trước tải, gửi finish.json nguyên tử,
và giữ cgroup đến khi collector thu mẫu cuối rồi mới cleanup.
Runner CPU hiện dùng start/exit-code.txt, chưa nối ready/finish.
Runner RAM hiện dùng systemd-run --wait rồi đọc trạng thái; không giữ wrapper
để bảo đảm đọc được memory.events sau OOM.
Không thể chỉ nối hai runner vào dispatcher rồi coi đã tích hợp collector.

PR #2 vẫn đề xuất tên cpu_workload.py/--work-size và memory_workload.py với
các tham số khác code thật. Phong đã xác nhận giao diện của mình; chưa có
xác nhận tương ứng của Việt và Vương trong PR #2. Schema/giao thức #7 cũng
được tác giả ghi rõ còn là đề xuất.

### Kiểm tra thực hiện trong lần rà soát này

- bash -n với script Bash của Quyền, Việt và Phong: đạt.
- Launcher: help, lệnh sai/thừa tham số, gọi từ thư mục khác và truyền nguyên
  mã thoát của check qua script thay thế trong thư mục tạm: đạt.
- python3 -m unittest discover -s tools/tests -v với nguồn #7: 22/22 đạt;
  systemd/cgroup được giả lập, không phải bằng chứng hiệu năng hoặc OOM.
- Môi trường rà soát: PID 1 là supervisord; /sys/fs/cgroup chỉ đọc.
  Chưa chạy lại systemd service, throttling, OOM hoặc cleanup trên VM.
- Log PASS cấu hình trước đây là bằng chứng riêng của check_limits.sh cũ;
  không suy rộng thành bằng chứng demo tích hợp.

### Thứ tự xử lý và lệnh chạy trên VM

1. Việt xác minh snapshot/hash CPU hoặc đo lại; Việt và Vương cùng Quyền chốt
   giao diện thực tế, schema và ready/finish. Ghi quyết định ở PR #2/#7.
2. Chốt cách giữ cgroup sau OOM, user workload, timeout và cleanup khi lỗi/Ctrl+C.
3. Tích hợp trên nhánh Quyền, giữ code/tài liệu của từng tác giả qua PR;
   chạy các lệnh dưới trên checkout có đủ các phần đã thống nhất.
4. Vương kiểm tra phần Quyền/RAM; Quyền kiểm tra CPU; Việt/Phong review
   collector và phần Khanh. Khanh bổ sung câu hỏi và nhật ký chạy.
5. Sau review, Quyền quyết định merge từng PR và chạy lại main để nghiệm thu.
   Lần rà soát này không merge vào main.

```bash
# Nhánh Quyền: chỉ xác nhận cấu hình, không tạo tải
bash scripts/run_demo.sh check

# Nhánh Việt: xác minh hash trước, cùng số vòng cho hai lần chạy
sha256sum workloads/cpu/cpu_work.py
bash scripts/cpu/run_cpu.sh baseline 50000000
bash scripts/cpu/run_cpu.sh 50 50000000

# Nhánh Phong: chỉ thử tải/OOM trong VM
python3 workloads/memory/memory_work.py --mib 400 --block-mib 10 --hold-seconds 5
bash scripts/memory/run_limited.sh

# Nhánh Vương: kiểm tra công cụ, chưa thay thế demo tích hợp
python3 -m unittest discover -s tools/tests -v
python3 tools/verify_metrics.py
```

Các lệnh trên thuộc các nhánh riêng, chưa có tất cả trên main hoặc nhánh Quyền.
Lưu log vào run-id mới, snapshot nguồn/hash, trạng thái Git, giới hạn thực,
bộ đếm đầu/cuối và trạng thái unit sau cleanup. Không sửa bằng chứng gốc.
CPU 25% và ít nhất 3 lần/mức thuộc các giai đoạn sau theo bản phân công;
không dùng chúng làm yêu cầu bổ sung để trì hoãn riêng nghiệm thu tuần 1.

Nguồn: [PR #2](https://github.com/NeyuQ3306/btl-hdh-cgroups-v2/pull/2),
[PR #3](https://github.com/NeyuQ3306/btl-hdh-cgroups-v2/pull/3),
[PR #4](https://github.com/NeyuQ3306/btl-hdh-cgroups-v2/pull/4),
[PR #5](https://github.com/NeyuQ3306/btl-hdh-cgroups-v2/pull/5),
[PR #6](https://github.com/NeyuQ3306/btl-hdh-cgroups-v2/pull/6),
[PR #7](https://github.com/NeyuQ3306/btl-hdh-cgroups-v2/pull/7).
