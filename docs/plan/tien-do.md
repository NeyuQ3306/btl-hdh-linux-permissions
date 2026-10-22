# Tiến độ đề tài phân quyền Linux
Cập nhật 22/10/2026 sau khi tích hợp PR #12 và #11.
Hạn chốt tuần 1: 23/10/2026. Chưa nghiệm thu toàn bộ tuần 1.

| Mã | Chủ phần | Đã có | Việc còn lại |
|---|---|---|---|
| W1-Q | Minh Quyền | Môi trường và log đạt; Vương review; #8/#9 merge. Đã review Việt, giải quyết thread lỗi cũ và tích hợp #12/#11. | Vương review tài liệu tiến độ; tích hợp #10/#13 sau review và kiểm tra bản cuối |
| W1-V | Văn Việt | Manual P/G, giải thích, log; sửa guard e132601 có regression; Quyền approve; #12 merge | Review #10 và phần helper P/G của #13 |
| W1-P | Thế Phong | Manual D, giải thích, log; Vương xác nhận 4 ca; #11 merge | Review #10 và phần helper D của #13 |
| W1-W | Đại Vương | #13 có 11 PASS, log/snapshot độc lập; Việt/Phong đã đối chiếu kết quả theo phần | Chốt review helper, cập nhật PR khỏi draft; review tài liệu Quyền; đối chiếu bản tích hợp |
| W1-K | Thế Khanh | #10 có đề cương, kịch bản, Q&A và bảng kết quả | Thêm nguồn bằng chứng/refs/dirty-state; sửa theo review Việt/Phong |

Chi tiết: [công việc còn lại](cong-viec-con-lai-tuan-1.md).
[Phân công 3 tuần](phan-cong-3-tuan.md) vẫn là phạm vi công việc chuẩn.

## Tích hợp đã thực hiện
- #8: e5185f1 — bộ khung đề tài.
- #9: 2d91c39 — môi trường W1-Q và bằng chứng.
- #12: 9509e8f — manual, lý thuyết và log P/G, bao gồm guard e132601.
- #11: 4024f88 — manual, lý thuyết và log D; đồng bộ main bằng 674d325,
  giữ nguyên blob D đã được Vương xác nhận, hai lượt CI đạt trước merge.
- #10 và #13 chưa merge.

## Đối chiếu bằng chứng
Môi trường Quyền: [run 19/10](../../results/raw/minh-quyen/20261019-194935-environment-r01/), verifier 0.
Ba manual/log của Việt và Phong hiện có trên main.
Bộ kiểm thử độc lập của Vương: [bảng nguồn 2eceba3](https://github.com/NeyuQ3306/btl-hdh-linux-permissions/blob/2eceba337e647582fbccd973890711f36cd43978/results/summary/week-1.md).
Nguồn Vương chạy gồm W1-Q main 2d91c39, manual Việt 4a56506, Phong 79c3309;
HEAD local 4d91643 với working tree dirty, có nguồn chụp/hash. 2eceba3 là commit đóng gói.
Sửa guard Việt e132601 có log riêng ngày 22/10 và kiểm tra mô phỏng của Quyền.
Không gán 11 PASS của nguồn cũ cho main tích hợp; cần kết luận cuối rõ phạm vi ca đã kiểm chứng.
Setup/reset/launcher tự động thuộc tuần 2.
