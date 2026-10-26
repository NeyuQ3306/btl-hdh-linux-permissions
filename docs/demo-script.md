# Kịch bản Mục tiêu Demo Tuần 2 (Thời lượng: ≤ 9 phút)

**Ghi chú chung:**
- Tổng thời lượng thực tế kiểm soát nghiêm ngặt ≤ 9 phút.
- **Trọng tâm Tuần 2:** Minh Quyền chạy các script tự động (`setup.sh`, các script tình huống, `run_all.sh`, `reset.sh`) trên Terminal duy nhất. Người trình bày giải thích chi tiết diễn biến từng ca kiểm thử theo script.

---

| Thời gian | Nội dung trình bày & Thao tác kiểm chứng chi tiết | Người phụ trách |
|---|---|---|
| **0:00–1:00** | **Tình huống & Mục tiêu:**<br>- **Khanh:** Giới thiệu nhóm 5, đề tài Quản lý quyền truy cập/chia sẻ dữ liệu trên Linux và 3 tình huống cốt lõi.<br>- **Quyền (Thao tác):** Chạy `scripts/setup.sh` để tự động khởi tạo không gian sandbox `/srv/hdh-permissions-demo`, tạo 3 user demo (`hdperm_alice`, `hdperm_bob`, `hdperm_outside`), nhóm `hdperm_team`, khóa mật khẩu và gán shell `nologin`. | **Khanh & Quyền** |
| **1:00–2:30** | **Tình huống 1 (Tệp riêng tư - Run `demos/private/run.sh`):**<br>- *Chuẩn bị:* Vì `private/` không có quyền ghi cho Alice, `root` chuẩn bị sẵn tệp `secret.txt` (mode `0600`, thuộc `hdperm_alice`).<br>- **P01 & P02 (Mode 0600):** `hdperm_alice` kiểm chứng đọc/ghi thành công. `hdperm_bob` cố truy cập bị từ chối hoàn toàn, nội dung/hash tệp giữ nguyên.<br>- **P03 & P04 (Mode 0640):** Đổi mode thành `0640` và cấp group `hdperm_team`. `hdperm_bob` đọc đúng nội dung nhưng bị từ chối khi cố ghi/sửa tệp. | **Việt** |
| **2:30–4:00** | **Tình huống 2 (Chia sẻ trong nhóm - Run `demos/group-share/run.sh`):**<br>- **G01 (Đồng kiểm soát):** Cấu hình thư mục `project/` (`root:hdperm_team`, mode `2770`). Tệp `report.txt` (mode `0660`) cho phép Alice và Bob cùng đọc và thêm dòng báo cáo thành công.<br>- **G02 (Chặn người ngoài):** `hdperm_outside` bị từ chối `cd` và đọc nội dung trong thư mục nhóm.<br>- **G03 (Kế thừa umask & setgid):** Bob tạo tệp mới trong thư mục nhóm. Nhờ `setgid` (`g+s`) kết hợp `umask 0002`, tệp mới tự động thuộc group `hdperm_team` với mode `0664` (đảm bảo `group-write`). Giải thích: `umask` chỉ loại bỏ quyền, không tự cấp thêm nếu lệnh tạo tệp không yêu cầu. | **Việt** |
| **4:00–5:45** | **Tình huống 3 (Quyền xóa thư mục, Traversal & Sticky bit - Run `demos/shared-dir/run.sh`):**<br>- **D01 (Traversal):** Tại `shared/traversal`, rút quyền `x` (mode `0760`) khiến Bob bị chặn đọc tệp. Đổi `0760` -> `0770` (khôi phục `x`) để đối chứng Bob đọc lại tệp `0644` thành công.<br>- **D02 (Xóa tệp chưa sticky):** Tại `shared/` (mode `0770`), Bob xóa thành công tệp `0644` của Alice vì Bob có quyền `w+x` trên thư mục cha.<br>- **D03 (Sticky bit `1770`):** Re-create tệp Alice rồi đổi mode thư mục lên `1770` (`drwxrwx--T`). Bob cố xóa hoặc đổi tên tệp của Alice nhưng bị hệ thống từ chối.<br>- **D04 (Quyền cá nhân):** Bob tự tạo, đổi tên và xóa tệp của chính mình trong `shared/` (`1770`) thành công. | **Phong** |
| **5:45–7:30** | **Đối chiếu Kiểm thử & Tự động hóa:**<br>- **Vương (Thao tác 1):** Chạy `tests/automated/run_all.sh` tự động quét ma trận kiểm thử, bắt mã thoát (exit code `0` / non-zero) và kiểm tra `stat mode` $\rightarrow$ Xuất báo cáo **11 PASS, 0 FAIL, 0 NOT_RUN**.<br>- **Vương (Thao tác 2):** Chạy `scripts/reset.sh`. Giải thích cơ chế an toàn: Script kiểm tra **Marker File** (`.hdperm_sandbox_marker`) trước khi dọn dẹp, không xóa log và không ảnh hưởng hệ thống thật. | **Vương** |
| **7:30–8:15** | **Kết luận & Hạn chế:**<br>- **Khanh:** Tổng kết thành công của mô hình phân quyền POSIX chuẩn, `setgid`, `umask` và `sticky bit` được tự động hóa hoàn toàn.<br>- Nêu hạn chế cứng 3 cấp (`u/g/o`) của POSIX và hướng mở rộng sang ACL/SELinux cho doanh nghiệp. | **Khanh** |
| **8:15–9:00** | **Quỹ thời gian dự phòng:**<br>- Dành cho độ trễ hệ thống hoặc trả lời câu hỏi nhanh. | **Cả nhóm** |

---
