# Quản lý quyền truy cập và chia sẻ dữ liệu trên Linux
Bài tập lớn môn Hệ điều hành — nhóm 5 thành viên — thời gian 17/10–06/11/2026.

Demo tối đa 10 phút về quyền tệp, chia sẻ theo nhóm, quyền thư mục, setgid,
umask và sticky bit trên Ubuntu. Ba tình huống: tệp riêng tư → thư mục dự án →
thư mục dùng chung. Phần trình bày tập trung vào thao tác thật và giải thích kết quả.

## Tiến độ ngày 19/10/2026
**Đã chạy đạt phần môi trường W1-Q trên VM của Quyền. Chưa nghiệm thu tuần 1 cả nhóm.**

| Hạng mục | Trạng thái có bằng chứng |
|---|---|
| VM Ubuntu, công cụ, đĩa ext4 | Đã kiểm tra: Ubuntu 24.04.5 LTS, kernel 7.0.0-38-generic |
| 3 user, nhóm, sandbox và quyền nền | Verifier đạt, exit 0; user khóa mật khẩu, không có sudo |
| Tệp riêng tư và chia sẻ theo nhóm (Việt) | Chưa có bằng chứng nghiệm thu trên nhánh hiện tại |
| Quyền thư mục và sticky bit (Phong) | Chưa có bằng chứng nghiệm thu trên nhánh hiện tại |
| Kiểm thử độc lập (Vương) | Có ma trận 11 ca; chưa có kết quả P/G/D đã xác nhận |
| Báo cáo và thuyết trình (Khanh) | Có khung; cần nội dung và bằng chứng được review |

Xem [tiến độ và việc tiếp theo](docs/plan/tien-do.md),
[bằng chứng VM](results/raw/minh-quyen/20261019-194935-environment-r01/)
và [chi tiết W1-Q](docs/plan/w1-quyen.md).
Kết quả môi trường không thay cho PASS của các ca demo.

## Bắt đầu chạy
Yêu cầu: Ubuntu 24.04 LTS trong VM, tài khoản quản trị có sudo,
dữ liệu trên đĩa Linux. Dùng Bash và các công cụ hệ thống, chưa cần framework hoặc giao diện web.

1. Đọc [quy tắc làm việc](CONTRIBUTING.md) và [phân công 3 tuần](docs/plan/phan-cong-3-tuan.md).
2. Xem [giao diện chung](docs/interface.md) và [ma trận kiểm thử](tests/manual/acceptance.md).
3. Chạy kiểm tra công cụ:
   ```bash
   bash scripts/check.sh
   ```
4. Trên VM mới, làm theo [setup thủ công tuần 1](scripts/common/week1-setup.md).
   Lệnh tạo môi trường sẽ dừng khi account hoặc sandbox đã tồn tại;
   VM của Quyền đã chuẩn bị xong nên không chạy lại khối tạo.
5. Kiểm tra nền trước khi chạy scenario:
   ```bash
   sudo bash scripts/common/verify-week1-env.sh
   ```
6. Việt/Phong bổ sung các manual theo phân công, Vương chạy kiểm thử độc lập.

setup.sh, reset.sh, run_demo.sh và tests/automated/run_all.sh là đầu ra tuần 2,
**chưa được triển khai**. Hiện chưa có lệnh chạy trọn bộ demo.

## Thành viên và bàn giao
| Thành viên | Phần phụ trách | Reviewer |
|---|---|---|
| Minh Quyền | Môi trường, giao diện chung, tích hợp, kế hoạch | Đại Vương |
| Văn Việt | Tệp riêng tư, chia sẻ nhóm, setgid/umask | Minh Quyền |
| Thế Phong | Quyền thư mục, traversal, sticky bit | Đại Vương |
| Đại Vương | Kiểm thử, đối chiếu kết quả và bằng chứng | Việt và Phong |
| Thế Khanh | Báo cáo, slide, kịch bản, Q&A | Việt và Phong |

Quyền bàn giao user/group/path → Việt và Phong làm scenario → Vương kiểm tra →
Khanh dùng bằng chứng đã xác nhận. Account chỉ tồn tại trên VM đã setup,
không được tạo khi git pull.

## Cấu trúc đang sử dụng
| Đường dẫn | Nội dung |
|---|---|
| scripts/common/ | Hướng dẫn setup thủ công và verifier môi trường |
| demos/private/, demos/group-share/ | Phần tình huống của Việt |
| demos/shared-dir/ | Phần tình huống của Phong |
| tests/manual/, tests/automated/ | Ma trận thủ công và chỗ dành cho kiểm thử tự động |
| results/raw/, results/summary/ | Log thực tế theo người/lượt và bảng tổng hợp |
| docs/interface.md, docs/technical/ | Giao diện và giải thích kỹ thuật |
| docs/plan/ | Phân công, tiến độ, bàn giao |
| docs/report/, docs/slides/ | Tài liệu báo cáo và thuyết trình |
| docs/demo-script.md, docs/qa.md, docs/release.md | Kịch bản, vấn đáp, checklist nộp |

## Mốc hoàn thiện
- 23/10: ba tình huống thủ công có log và giải thích đúng.
- 30/10: đóng gói setup/reset/launcher; kiểm thử tự động và chạy trên VM thứ hai.
- 06/11: báo cáo, slide, gói nộp; ba lần tổng duyệt không quá 10 phút.

Không mở rộng ACL, SELinux/AppArmor, setuid hoặc web trong phạm vi chính.
Chưa phát hành bản demo hoàn chỉnh.

## Lịch sử và thông tin nộp
Tên repo: **btl-hdh-linux-permissions**.
Hướng dẫn cập nhật remote và chuẩn bị link nộp:
[quản lý repo](docs/plan/repo-submission.md).
Đã đổi tên repo ngày 19/10/2026. Link: https://github.com/NeyuQ3306/btl-hdh-linux-permissions.

Đề tài trước đã dừng. PR #2–#7 đã đóng và đánh dấu cũ; nhánh/commit vẫn giữ lịch sử.
Tài liệu tham khảo cũ nằm trong archive/cgroups/;
[bản ghi chuyển đề tài](docs/transition.md) nêu vị trí bản dự phòng.
Log cũ không phải bằng chứng của đề tài phân quyền.
