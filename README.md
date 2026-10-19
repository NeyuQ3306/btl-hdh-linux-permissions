# Quản lý quyền truy cập và chia sẻ dữ liệu trên Linux
Bài tập lớn Hệ điều hành – Minh Quyền, Văn Việt, Thế Phong, Đại Vương, Thế Khanh.

## Phạm vi đã chốt ngày 17/10/2026
Demo tối đa 10 phút: tệp riêng tư → chia sẻ theo nhóm → thư mục dùng chung và sticky bit.
Ba tuần: 17–23/10, 24–30/10, 31/10–06/11/2026.
Không triển khai ACL, SELinux/AppArmor, setuid hay giao diện web trong phạm vi chính.

## Trạng thái
Đây là bộ khung chuyển đề tài và kế hoạch, chưa phải demo phân quyền đã hoàn thiện.
Kết quả cgroups trước đây không phải kết quả của đề tài này.
Tên URL repo cũ được giữ để các thành viên không phải đổi remote.

## Bắt đầu
1. Đọc [quy tắc](CONTRIBUTING.md), [phân công 3 tuần](docs/plan/phan-cong-3-tuan.md).
2. Xem [giao diện chung](docs/interface.md) và [ma trận kiểm thử](tests/manual/acceptance.md).
3. Dùng Ubuntu trong VirtualBox; dữ liệu thí nghiệm đặt trên đĩa Linux của VM, không đặt trên thư mục chia sẻ Windows.
4. Chạy `bash scripts/check.sh` để đọc thông tin công cụ; lệnh này không tạo user hoặc đổi quyền.
5. Quyền chuẩn bị theo [W1-Q: setup thủ công](scripts/common/week1-setup.md), lưu log và bàn giao; xem [tiến độ](docs/plan/w1-quyen.md).
6. Tuần 1 thực hiện thủ công theo tài liệu của Việt/Phong; tuần 2 Quyền tích hợp setup/reset/launcher.

## Cấu trúc
| Thư mục | Nội dung | Chủ phần |
|---|---|---|
| scripts/common/, scripts/setup.sh, scripts/reset.sh, scripts/run_demo.sh | Môi trường và điều phối (cần triển khai tuần 1–2) | Quyền |
| demos/private/, demos/group-share/ | Tệp riêng tư và chia sẻ theo nhóm | Việt |
| demos/shared-dir/ | Quyền thư mục và sticky bit | Phong |
| tests/manual/, tests/automated/, results/ | Kiểm thử và bằng chứng | Vương |
| docs/technical/ | Giải thích kỹ thuật của chủ phần | Việt, Phong |
| docs/report/, docs/slides/, docs/demo-script.md, docs/qa.md | Báo cáo và thuyết trình | Khanh |
| docs/plan/ | Kế hoạch, bàn giao | Quyền |
| archive/cgroups/ | Tài liệu cũ và vị trí bản code dự phòng | Chỉ tham khảo |

## Tiêu chí kết thúc
Các ca trong ma trận kiểm thử đạt với user thường; setup/reset chạy lại được;
người khác chạy được theo README; 3 lần tổng duyệt không quá 10 phút;
báo cáo, slide và log khớp cùng phiên bản code.

## Bản cũ
Xem [bàn giao chuyển đề tài](docs/transition.md). Không merge PR cgroups #2–#7 vào đề tài mới.
