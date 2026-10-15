# Thử nghiệm giới hạn bộ nhớ bằng cgroups v2

Người thực hiện: Nguyễn Thế Phong.
Người kiểm tra theo phân công: Đại Vương.

## 1. Mục tiêu

- Viết workload cấp phát bộ nhớ theo từng khối.
- Ghi vào từng trang nhớ để thực sự sử dụng bộ nhớ.
- Giữ tham chiếu đến các khối trong suốt quá trình chạy.
- Xuất tiến độ ngay bằng flush=True.
- So sánh chạy bình thường với chạy dưới giới hạn bộ nhớ.
- Thu bằng chứng OOM thật trên máy ảo Ubuntu.

## 2. Môi trường

- Máy ảo: VirtualBox.
- Hệ điều hành: Ubuntu 24.04.5 LTS.
- Python: 3.12.3.
- systemd: 255.
- /sys/fs/cgroup có kiểu cgroup2fs.
- Có controller memory.
- Thông tin môi trường chi tiết nằm trong environment.txt
  của lần chạy bằng script.

## 3. Các file

- workloads/memory/memory_work.py: chương trình cấp phát bộ nhớ.
- scripts/memory/run_limited.sh: chạy thử giới hạn và lưu bằng chứng.
- results/raw/the-phong/: dữ liệu thực tế của từng lần chạy.

## 4. Giao diện workload đề xuất

Chạy từ thư mục gốc của repo:

```bash
python3 workloads/memory/memory_work.py \
  --mib 400 --block-mib 10 --hold-seconds 5
```

Các tham số:

- --mib: tổng bộ nhớ dữ liệu muốn cấp phát, đơn vị MiB.
  Mặc định 400; cho phép từ 1 đến 1024.
- --block-mib: kích thước mỗi khối, đơn vị MiB.
  Mặc định 10; phải từ 1 đến tổng bộ nhớ mục tiêu.
- --hold-seconds: thời gian giữ dữ liệu sau khi cấp phát đủ.
  Mặc định 5; cho phép từ 0 đến 60 giây.

Mã thoát của workload:

- 0: hoàn thành cấp phát và giữ dữ liệu.
- 2: tham số không hợp lệ hoặc Python phát sinh MemoryError.
  Xem thông báo lỗi để phân biệt hai trường hợp.
- Nếu bị OOM killer gửi SIGKILL, chương trình không thể tự
  in thông báo hoàn thành hoặc trả mã thoát bình thường.
  Cần xem trạng thái systemd và journal để xác nhận.

Đây là giao diện đề xuất để thống nhất với người tích hợp;
không thay thế tài liệu giao diện chung của nhóm.

## 5. Cách workload hoạt động

1. Đọc và kiểm tra tham số.
2. Cấp phát lần lượt các bytearray.
3. Ghi giá trị vào từng trang nhớ của khối.
4. Lưu khối vào danh sách blocks để giữ tham chiếu.
5. In số MiB đã cấp phát với flush=True.
6. Nghỉ 0,1 giây giữa các khối.
7. Khi đủ mục tiêu, giữ dữ liệu theo --hold-seconds.
8. In COMPLETE và kết thúc.

Thời gian được đo bằng time.monotonic().
Số MiB trong PROGRESS chỉ là dữ liệu đã cấp phát,
không phải tổng bộ nhớ mà cgroup tính cho tiến trình.

## 6. Kiểm tra nhỏ

```bash
python3 workloads/memory/memory_work.py \
  --mib 40 --block-mib 10 --hold-seconds 2
echo $?
```

Kết quả đã quan sát:

- Tiến độ: 10, 20, 30, 40 MiB.
- Có HOLD và COMPLETE.
- Thời gian: 2,443 giây.
- Mã thoát: 0.

## 7. Baseline 400 MiB

```bash
python3 workloads/memory/memory_work.py \
  --mib 400 --block-mib 10 --hold-seconds 5
```

Kết quả đã quan sát:

- Cấp phát đủ 400 MiB.
- Giữ dữ liệu 5 giây.
- Có COMPLETE.
- Thời gian: 9,598 giây.
- Mã thoát: 0.

Lần baseline chạy trực tiếp trong Terminal, không đặt thêm
giới hạn bộ nhớ riêng bằng script này.

## 8. Thử giới hạn 200 MiB

```bash
bash scripts/memory/run_limited.sh
```

Script dùng systemd-run với:

- MemoryAccounting=yes.
- MemoryMax=200M, tương ứng 209715200 byte.
- MemorySwapMax=0.
- RuntimeMaxSec=30.
- Workload vẫn yêu cầu cấp phát 400 MiB.

Kết quả chạy bằng script ngày 15/10/2026:

- Run ID: 20261015-221228-memory-limited-4190.
- Result=oom-kill.
- ExecMainCode=2, ExecMainStatus=9.
- Thời gian service: 2,144 giây.
- Memory peak: 200,0 MiB.
- Memory swap peak: 0 byte.
- Script báo PASS: systemd confirmed oom-kill.

Thư mục bằng chứng:

results/raw/the-phong/20261015-221228-memory-limited-4190/

Lần chạy thủ công trước đó ghi được tiến độ đến 190 MiB
trước khi bị OOM killer dừng. Giới hạn tính cả bộ nhớ
của Python và các thành phần được cgroup hạch toán,
nên tiến độ dữ liệu có thể chưa đạt 200 MiB.

## 9. Log và dọn dẹp

Script tạo thư mục mới cho mỗi lần chạy và lưu:

- base-commit.txt: commit nền tại thời điểm chạy.
- git-status.txt: trạng thái các thay đổi trong repo.
- memory_work.py: bản sao workload thực tế đã chạy.
- environment.txt: môi trường thực tế.
- unit-name.txt: tên service của lần chạy.
- runner.log: kết quả systemd-run.
- runner-exit-code.txt: mã trả về của systemd-run.
- unit-result.txt: trạng thái và giới hạn service.
- journal.log: tiến độ workload và thông báo OOM.

Code lúc thử nghiệm chưa commit; base-commit.txt không
có nghĩa toàn bộ code đã chạy nằm trong commit đó.
Đối chiếu thêm bản sao workload và git-status.txt.

Script lưu bằng chứng trước khi stop và reset-failed
service do chính lần chạy đó tạo.

Mã thoát 0 của script nghĩa là xác nhận được OOM như
mong đợi, không có nghĩa workload cấp phát thành công.

## 10. Phạm vi đã kiểm tra và phần còn lại

Đã kiểm tra trên máy ảo của Phong:

- Workload nhỏ 40 MiB hoàn thành.
- Baseline 400 MiB hoàn thành.
- Bản giới hạn 200 MiB bị OOM thật.
- Script tự động chạy và lưu log thành công.

Chưa thực hiện:

- Thu trực tiếp memory.events và các bộ đếm cgroup
  trong lúc cgroup còn tồn tại.
- Tích hợp với collector và định dạng CSV chung.
- Review và chạy lại trên môi trường của Đại Vương.

Phối hợp với người tích hợp và người làm collector để
thống nhất giao diện, định dạng dữ liệu và kiểm tra
đúng cgroup trước khi tích hợp.
