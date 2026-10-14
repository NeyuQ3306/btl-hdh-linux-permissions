# Demo cgroups v2 trên Linux

Bài tập lớn Hệ điều hành — nhóm Minh Quyền, Văn Việt, Thế Phong, Đại Vương, Thế Khanh.

## Trạng thái
Bộ khung khởi tạo; chưa có code demo và chưa kiểm thử trên Linux của nhóm.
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