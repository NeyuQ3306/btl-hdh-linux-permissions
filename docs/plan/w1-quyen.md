# W1-Q — Theo dõi phần Minh Quyền
Cập nhật 19/10/2026 sau lượt chạy VM 19:49–20:00 (+07:00).
Reviewer: Đại Vương. Hạn: 23/10/2026.

| Hạng mục | Trạng thái | Bằng chứng / việc tiếp |
|---|---|---|
| User/group/path, mode nền | Đã có đặc tả v1 | docs/interface.md; chờ Việt/Phong/Vương xác nhận |
| Setup thủ công, kiểm tra trùng tên và thư mục cha | Đã thực hiện trên VM | terminal.log ghi kiểm tra va chạm và tạo nền |
| Kiểm tra nền chỉ đọc | ĐẠT trên VM | states.txt tất cả OK; result.txt exit 0 |
| Tài khoản và nhóm | ĐẠT trên VM | Alice/Bob thuộc team; Outside không thuộc; cả ba khóa mật khẩu, nologin |
| Quyền sudo | ĐẠT trên VM | sudo-policy.txt: cả ba không được chạy sudo |
| Bàn giao môi trường | Đã có bộ bằng chứng để bàn giao | Việt/Phong xác nhận account/path; Vương review; Khanh nhận metadata |
| Nghiệm thu W1-Q | CHỜ REVIEW / XÁC NHẬN | Chưa thay xác nhận của Vương hoặc Việt/Phong |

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
| Việt | private/ 0755; project/ 2770; account/group theo interface | Xác nhận dùng được; thực hiện W1-V |
| Phong | shared/ 0770 và account/group chung | Xác nhận dùng được; thực hiện W1-P |
| Vương | 5 file bằng chứng, verifier, interface | Review W1-Q; kiểm tra độc lập |
| Khanh | Thông tin OS/kernel/filesystem thật | Dùng metadata cho phần môi trường báo cáo |

Nền này tồn tại trên VM của Quyền; mỗi VM khác cần chuẩn bị riêng theo hướng dẫn,
không có account tự đồng bộ khi git pull.
Chưa chạy các ca P01–P04/G01–G03/D01–D04; không suy ra PASS từ kiểm tra môi trường.

Nhánh feat/quyen-w1-env dựa trên chore/linux-permissions-transition vì PR #8 chưa merge.
PR #9 hướng vào nhánh chuyển đề tài để chỉ hiển thị thay đổi W1-Q.
Sau khi #8 merge, cập nhật base/main theo quy trình nhóm. Chờ Vương review trước merge.
