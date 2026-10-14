ĐỀ CƯƠNG BÁO CÁO BÀI TẬP LỚN MÔN HỆ ĐIỀU HÀNH - CGROUPS V2
THÔNG TIN CHUNG
Tên đề tài: Quản lý và giới hạn tài nguyên hệ thống bằng Cgroups v2

Môn học: Hệ điều hành

Tiến độ cập nhật: Tuần 1

CƠ CHẾ CGROUPS V2 VÀ MÔI TRƯỜNG THỰC NGHIỆM
1. Các khái niệm cơ bản (Lý thuyết tối thiểu)
- Tiến trình (Process): Mỗi chương trình đang chạy được hệ điều hành quản lý qua một mã định danh (PID). Các tiến trình hoạt động theo hệ thống phân cấp cha/con; trong đó tiến trình con sẽ tự động kế thừa các giới hạn cgroups từ tiến trình cha. Tiến trình kết thúc vòng đời qua các trạng thái và mã thoát.

- CPU và lập lịch: CPU phân bổ tài nguyên thông qua việc chia sẻ thời gian thực thi (time-slicing). Cần phân biệt "thời gian thực tế" và "thời gian CPU" vì tiến trình có thể chuyển sang trạng thái ngủ hoặc chờ I/O. Cơ chế Quota/Period đặt ra giới hạn thời gian CPU tối đa mà một nhóm tiến trình được phép chạy. Khi cạn kiệt quota, tiến trình sẽ bị "throttling" (điều tiết, làm chậm lại) thay vì bị hệ thống tiêu diệt (kill).

- Bộ nhớ ảo, RAM và Swap: Bộ nhớ ảo cho phép một tiến trình nhìn thấy một không gian bộ nhớ lớn hơn dung lượng RAM vật lý, và có thể tràn qua không gian Swap trên ổ cứng. Có sự khác biệt quan trọng giữa việc cấp phát bộ nhớ (allocation) và việc thực sự chạm/sử dụng dữ liệu (touching). Khi đạt đến giới hạn RAM cho phép, kernel sẽ tiến hành thu hồi bộ nhớ (reclaim). Nếu quá trình thu hồi thất bại sẽ dẫn đến trạng thái OOM (Out-of-Memory) và tiến trình có thể bị OOM Killer can thiệp.

- Cgroups v2: Là phiên bản Control Groups hợp nhất, quản lý các tài nguyên (CPU, memory, I/O) theo một cây phân cấp duy nhất. Các giới hạn được áp dụng chung cho cả một nhóm tiến trình, và bất kỳ nhóm con nào cũng phải chịu sự ràng buộc từ giới hạn cấp cha của nó.

- Systemd: Là trình quản lý hệ thống trên Linux. Đối tượng quản lý cốt lõi của systemd là các "Unit" (như service, slice, scope). Systemd đóng vai trò cấu hình tài nguyên cho unit, trong khi Kernel (thông qua cơ chế cgroups) trực tiếp thực thi việc giới hạn đó.

2. Môi trường thực nghiệm
- Hệ điều hành: Ubuntu 24.04 LTS (chạy trong VirtualBox).

- Cấu hình phần cứng ảo (đề xuất): 2 vCPU, 4GB RAM, 25GB Disk (vCPU có thể điều chỉnh xuống 1 tùy theo tình hình thực tế của máy chủ).

- Công cụ lập trình và giám sát: Python 3 (dùng để viết chương trình tạo tải/workload), Bash (kịch bản điều phối), systemd-run/systemctl (cấu hình cgroups), journalctl (theo dõi và ghi log).

- Môi trường Cgroups: Sử dụng chuẩn hệ thống tệp cgroup2fs với các controller thiết yếu đã được kích hoạt là cpu và memory.
