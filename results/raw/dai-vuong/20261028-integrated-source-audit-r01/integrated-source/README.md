# Quản lý quyền truy cập và chia sẻ dữ liệu trên Linux

## Triển khai W2-Q — bản chờ review và nghiệm thu VM

Đã bổ sung setup/reset/verify/launcher và helper chuyển user. Xem [giao diện, cách chạy và thứ tự công việc tuần 2](docs/plan/thu-tu-cong-viec-tuan-2.md).
Đã có bằng chứng VM cho setup mới trên clone, adopt/helper/reset lặp và launcher shared-dir; chờ Vương kết luận review W2-Q. Chưa tích hợp đủ ba scenario vào main hoặc nghiệm thu launcher all. Xem cập nhật ngày 26/10 trong tài liệu bàn giao.


## Chốt tuần 1 — 25/10/2026

**ĐÃ CHỐT tuần 1 theo yêu cầu của trưởng nhóm Minh Quyền ngày 25/10/2026.**
Nguồn chức năng được đối chiếu: `af9a505d2c0c9ae5b6f3486034de9c5584ff881d`.
PR #18 xác nhận nguồn cuối đã được Việt review P/G, Phong xác nhận D, CI đạt và tích hợp tại `90023d9a69d1cc23726967411edb568f21d64dfb`.
Không còn điểm chặn kỹ thuật tuần 1 được ghi nhận trong phạm vi bàn giao.

- Quyền: môi trường, review/tích hợp và bàn giao tiến độ hoàn tất.
- Việt: manual P/G, sửa guard và review P/G #10/#17/#18 hoàn tất.
- Phong: manual D và review D của tài liệu/bằng chứng hoàn tất.
- Vương: 11 ca lịch sử, 4 ca guard và đối chiếu nguồn tích hợp cuối hoàn tất.
- Khanh: đề cương, kịch bản và Q&A tuần 1 đã review và tích hợp qua #10.

11 PASS ngày 21/10 giữ nguồn W1-Q 2d91c39 / Việt 4a56506 / Phong 79c3309, HEAD local 4d91643 dirty.
4 PASS guard ngày 24/10 giữ nguồn main dccdee4, HEAD local 2eceba3 dirty.
Đối chiếu nguồn cuối không phát hiện thay đổi hành vi cần chạy lại VM; không tạo PASS mới, không gộp thành 15 ca và không tuyên bố chạy lại 11 ca trên main cuối.

[Biên bản chốt](docs/plan/bien-ban-chot-tuan-1-20261025.md) · [Bằng chứng nguồn cuối](results/raw/dai-vuong/20261025-main-integration-audit-r01/README.md)

Tuần 2 tiếp tục setup/reset, launcher và kiểm thử tự động theo [phân công 3 tuần](docs/plan/phan-cong-3-tuan.md).

## Lịch sử tiến độ trước khi chốt — các trạng thái chờ bên dưới đã được thay thế

Bài tập lớn môn Hệ điều hành — nhóm 5 thành viên — thời gian 17/10–06/11/2026.

Demo tối đa 10 phút về quyền tệp, chia sẻ theo nhóm, quyền thư mục, setgid,
umask và sticky bit trên Ubuntu. Ba tình huống: tệp riêng tư → thư mục dự án →
thư mục dùng chung. Phần trình bày tập trung vào thao tác thật và giải thích kết quả.

## Tiến độ ngày 23/10/2026
**Môi trường và cả ba manual đã tích hợp vào main; tuần 1 cả nhóm chưa chốt.**

| Hạng mục | Trạng thái có bằng chứng |
|---|---|
| Môi trường W1-Q | Verifier exit 0 trên VM Quyền; Vương review; PR #8/#9 đã merge |
| Tệp riêng tư và chia sẻ nhóm | PR #12 đã merge sau Quyền approve e132601; guard tránh ghi đè đã sửa |
| Quyền thư mục và sticky | PR #11 đã merge; Vương xác nhận D01–D04 PASS theo nguồn 79c3309 |
| Kiểm thử độc lập | PR #13 đã đủ review bằng chứng/helper theo phần và merge tại 1893f8a; 11 PASS thuộc nguồn ghim, chưa xác nhận main tích hợp |
| Báo cáo, kịch bản, Q&A | PR #10 tại 0c11076: Phong xác nhận phần D, Quyền đã approve lại ba nhận xét; chờ Việt review P/G |

PR #14 đã được Vương duyệt và squash merge tại dccdee4; cập nhật tiếp theo đang chờ review.

[Việc còn lại của từng thành viên](docs/plan/cong-viec-con-lai-tuan-1.md).
Bộ 11 PASS nằm tại [PR #13](https://github.com/NeyuQ3306/btl-hdh-linux-permissions/pull/13),
nguồn manual Việt 4a56506, Phong 79c3309, HEAD local của Vương 4d91643 với working tree dirty.
Bản sửa guard e132601 có log regression riêng.
Chưa gọi đây là lần kiểm thử lại 11 ca trên main sau tích hợp.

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
6. Thực hiện từng hướng dẫn thủ công: [private](demos/private/manual.md),
   [group-share](demos/group-share/manual.md), [shared-dir](demos/shared-dir/manual.md).
   Đọc điều kiện và kiểm tra fixture trước khi chạy; không dán toàn bộ cả ba manual như một script.
   Sau shared-dir, shared có mode 1770; verifier nền yêu cầu 0770 nên không dùng kết quả sau demo để kết luận ca sai.

setup.sh, reset.sh, verify.sh và run_demo.sh đã có bản W2-Q chờ nghiệm thu VM. tests/automated/run_all.sh và các scenario run.sh chờ chủ phần bàn giao; chưa xác nhận chạy trọn bộ demo.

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
