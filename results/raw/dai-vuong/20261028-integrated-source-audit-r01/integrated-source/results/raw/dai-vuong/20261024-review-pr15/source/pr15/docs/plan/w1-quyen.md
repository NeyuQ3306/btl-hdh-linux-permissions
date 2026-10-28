# W1-Q — Theo dõi phần Minh Quyền
Cập nhật 23/10/2026 sau tích hợp #14 và review lại #10.
Reviewer: Đại Vương. Hạn: 23/10/2026.

| Hạng mục | Trạng thái | Bằng chứng / việc tiếp |
|---|---|---|
| User/group/path, mode nền | Đã có đặc tả v1 | docs/interface.md; môi trường đã được sử dụng trong log Việt/Phong/Vương |
| Setup thủ công, kiểm tra trùng tên và thư mục cha | Đã thực hiện trên VM | terminal.log ghi kiểm tra va chạm và tạo nền |
| Kiểm tra nền chỉ đọc | ĐẠT trên VM | states.txt tất cả OK; result.txt exit 0 |
| Tài khoản và nhóm | ĐẠT trên VM | Alice/Bob thuộc team; Outside không thuộc; cả ba khóa mật khẩu, nologin |
| Quyền sudo | ĐẠT trên VM | sudo-policy.txt: cả ba không được chạy sudo |
| Bàn giao môi trường | Đã có bộ bằng chứng để bàn giao | Đã có log scenario Việt/Phong, kiểm thử Vương và tài liệu môi trường Khanh |
| Nghiệm thu môi trường W1-Q | ĐÃ REVIEW VÀ MERGE | Vương approve #8/#9; main tích hợp 2d91c39 |
| Review/tích hợp tuần 1 | Đã review Việt và tích hợp #12/#11/#13 | Đã merge #14 tại dccdee4 sau Vương approve; đã approve lại #10 tại 0c11076. Còn Việt review #10 và Vương kiểm chứng main mới |

## Bằng chứng
[Run environment-r01](../../results/raw/minh-quyen/20261019-194935-environment-r01/):
metadata.txt, terminal.log, states.txt, result.txt, sudo-policy.txt.
Code được chạy: 4815ffe9e0332d130f88279a58b58c9d7630a4fa.
Commit đưa bằng chứng lên repo: 578060023e8db38568023affe646cca294d098df.
Metadata có untracked results/raw/minh-quyen/ do tạo thư mục bằng chứng trước khi ghi metadata;
đây không phải bản sửa code đã được kiểm thử.
Môi trường ghi nhận: Ubuntu 24.04.5 LTS, kernel 7.0.0-38-generic,
ext4 /dev/sda2, VirtualBox (tên máy trong log).

## Trạng thái bàn giao
| Người nhận | Nội dung sẵn có | Còn cần |
|---|---|---|
| Việt | private/ 0755; project/ 2770; account/group theo interface | Đã nộp W1-V, sửa guard, #12 đã merge |
| Phong | shared/ 0770 và account/group chung | Đã nộp W1-P, Vương xác nhận D01–D04; #11 đã merge |
| Vương | 5 file bằng chứng, verifier, interface | Đã review W1-Q, có bộ kiểm thử độc lập tại #13 |
| Khanh | Thông tin OS/kernel/filesystem thật | Dùng metadata cho phần môi trường báo cáo |

Nền này tồn tại trên VM của Quyền; mỗi VM khác cần chuẩn bị riêng theo hướng dẫn,
không có account tự đồng bộ khi git pull.
Chưa chạy các ca P01–P04/G01–G03/D01–D04; không suy ra PASS từ kiểm tra môi trường.

PR #8/#9 đã merge ngày 21/10. Quyền approve e132601 và merge #12 ngày 22/10;
đã tích hợp #11 dựa trên xác nhận của Vương. Không coi việc tích hợp là chạy lại VM.
PR #13 đã tích hợp tại 1893f8a sau review bằng chứng/helper của Việt và Phong theo phần.
PR #14 đã được Vương approve tại f0650e5 và squash merge thành dccdee4; hai check syntax success.
Quyền đã approve lại #10 tại 0c11076 sau khi ba nhận xét được sửa; không thay review P/G của Việt.
Cập nhật tài liệu mới này cần Vương review. Chưa có bằng chứng Vương kiểm chứng nguồn main mới.
Xem [công việc còn lại](cong-viec-con-lai-tuan-1.md).

## Bản nháp lời giới thiệu môi trường (lưu để ghép kịch bản cuối)
Nhóm mình sử dụng máy ảo Ubuntu để demo quyền truy cập và chia sẻ dữ liệu trên Linux.
Môi trường có ba tài khoản thường hdperm_alice, hdperm_bob và hdperm_outside.
Alice và Bob cùng thuộc hdperm_team, Outside không thuộc nhóm.
Dữ liệu thí nghiệm nằm trong /srv/hdh-permissions-demo, gồm private, project và shared.
Quyền quản trị dùng để chuẩn bị; các thao tác kiểm chứng chạy bằng tài khoản thường.
Đây là bản nháp phần Quyền, Khanh ghép và điều chỉnh khi chốt kịch bản toàn nhóm.
