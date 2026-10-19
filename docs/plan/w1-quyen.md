# W1-Q — Theo dõi phần Minh Quyền
Cập nhật 19/10/2026. Reviewer: Đại Vương. Hạn: 23/10/2026.

| Hạng mục | Trạng thái | Bằng chứng / việc tiếp |
|---|---|---|
| User/group/path, mode nền | Đã có đặc tả v1 | docs/interface.md; chờ Việt/Phong/Vương xác nhận |
| Setup thủ công, kiểm tra trùng tên và thư mục cha | Đã soạn | scripts/common/week1-setup.md |
| Kiểm tra nền chỉ đọc | Đã viết | scripts/common/verify-week1-env.sh |
| Chuẩn bị VM và chạy kiểm tra | CHƯA CHẠY trên VM của Quyền | Thực hiện hướng dẫn và lưu log |
| Bàn giao môi trường | CHỜ LOG | Việt/Phong nhận môi trường; Vương kiểm tra; Khanh nhận metadata |
| Nghiệm thu W1-Q | CHƯA HOÀN THÀNH | Cần VM evidence và review Vương |

Nhánh feat/quyen-w1-env dựa trên chore/linux-permissions-transition vì PR #8 chưa merge.
PR tuần 1 hướng vào nhánh chuyển đề tài để chỉ hiển thị thay đổi W1-Q.
Sau khi #8 merge, Quyền cập nhật base/main theo quy trình nhóm; không tự merge trước review.
Đây là phần môi trường, chưa thực hiện thay các ca của Việt/Phong/Vương.

Kiểm tra cục bộ: bash -n đạt cho verifier và toàn bộ khối Bash trong hướng dẫn; verifier trả 1 khi thiếu sandbox. Chưa thử nhánh thành công trên VM Ubuntu hoặc thay đổi account trong môi trường cục bộ.
