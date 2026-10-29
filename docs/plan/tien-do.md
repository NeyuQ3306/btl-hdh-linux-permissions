# Tiến độ đề tài phân quyền Linux

## Quyết định phạm vi tuần 2 — 29/10/2026

Trưởng nhóm Minh Quyền thống nhất bỏ tiêu chí VM thứ hai để tập trung hoàn thiện và chốt bài. Vương/Khanh không còn nhiệm vụ chạy VM thứ hai như điều kiện nghiệm thu tuần 2.
Giữ kết luận kiểm thử trên một VM Vương và bằng chứng fresh setup trên clone Quyền theo nguồn/phạm vi riêng; chưa xác nhận tái lập trên môi trường độc lập thứ hai. Bỏ tiêu chí không tạo thêm kết quả PASS hoặc biến lượt chưa chạy thành đã đạt.
Vẫn yêu cầu đủ 11 ca, launcher/reset lặp, review kỹ thuật, đối chiếu nguồn cuối và tài liệu khớp bằng chứng. #24/#25 đã merge; còn review/tích hợp #26 (đối chiếu sau merge) và #23 (tài liệu Khanh) trước quyết định chốt.
Các mốc cũ nhắc VM thứ hai bên dưới là lịch sử kế hoạch đã được thay thế bởi quyết định này.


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

[Biên bản chốt](bien-ban-chot-tuan-1-20261025.md) · [Bằng chứng nguồn cuối](../../results/raw/dai-vuong/20261025-main-integration-audit-r01/README.md)

Tuần 2 tiếp tục setup/reset, launcher và kiểm thử tự động theo [phân công 3 tuần](phan-cong-3-tuan.md).

## Lịch sử tiến độ trước khi chốt — các trạng thái chờ bên dưới đã được thay thế

Cập nhật 23/10/2026 sau tích hợp #14 tại dccdee4; chưa chốt tuần 1.
Hạn chốt tuần 1: 23/10/2026. Chưa nghiệm thu toàn bộ tuần 1.

| Mã | Chủ phần | Đã có | Việc còn lại |
|---|---|---|---|
| W1-Q | Minh Quyền | Môi trường và log đạt; Vương review; #8/#9 merge. Đã review Việt, giải quyết thread lỗi cũ và tích hợp #12/#11/#13. | Đã merge #14 sau Vương approve; đã approve lại #10 tại 0c11076. Tích hợp #10 khi đủ review, nhận kiểm chứng Vương rồi chốt biên bản |
| W1-V | Văn Việt | Manual P/G, giải thích, log; sửa guard e132601 có regression; Quyền approve; #12 merge | Đã approve helper P/G #13 tại 6bd46c4; còn review #10 sau khi Khanh sửa |
| W1-P | Thế Phong | Manual D, giải thích, log; Vương xác nhận 4 ca; #11 merge | Đã review helper D #13 tại 2eceba3; đã xác nhận phần D của #10 tại 0c11076; chưa thấy việc sửa thêm trong phạm vi D |
| W1-W | Đại Vương | #13 đã được Việt/Phong review bằng chứng và helper theo phần, merge 1893f8a | Đã approve #14; còn kiểm chứng main mới, guard report.txt và xác nhận bản tích hợp cuối; đồng bộ tài liệu bàn giao |
| W1-K | Thế Khanh | #10 có đề cương, kịch bản, Q&A và bảng kết quả | Đã sửa ba điểm Quyền và ghim nguồn; Phong xác nhận D. Chờ Việt review P/G, xử lý góp ý nếu có |

Chi tiết: [công việc còn lại](cong-viec-con-lai-tuan-1.md).
[Phân công 3 tuần](phan-cong-3-tuan.md) vẫn là phạm vi công việc chuẩn.

## Tích hợp đã thực hiện
- #8: e5185f1 — bộ khung đề tài.
- #9: 2d91c39 — môi trường W1-Q và bằng chứng.
- #12: 9509e8f — manual, lý thuyết và log P/G, bao gồm guard e132601.
- #11: 4024f88 — manual, lý thuyết và log D; đồng bộ main bằng 674d325,
  giữ nguyên blob D đã được Vương xác nhận, hai lượt CI đạt trước merge.
- #13: 1893f8a — bằng chứng/helper đã đủ review theo phần; CI syntax đạt, 14 kiểm thử helper đạt khi kiểm tra tích hợp.
- #14: dccdee4 — Vương approve f0650e5, hai check syntax success trước squash merge.
- #10: chưa merge; head 0c11076, Phong xác nhận D và Quyền approve lại; còn Việt review P/G.
- Cập nhật tài liệu lần này cần Vương review theo CONTRIBUTING; không tự duyệt.

## Đối chiếu bằng chứng
Môi trường Quyền: [run 19/10](../../results/raw/minh-quyen/20261019-194935-environment-r01/), verifier 0.
Ba manual/log của Việt và Phong hiện có trên main.
Bộ kiểm thử độc lập của Vương: [bảng nguồn 2eceba3](https://github.com/NeyuQ3306/btl-hdh-linux-permissions/blob/2eceba337e647582fbccd973890711f36cd43978/results/summary/week-1.md).
Nguồn Vương chạy gồm W1-Q main 2d91c39, manual Việt 4a56506, Phong 79c3309;
HEAD local 4d91643 với working tree dirty, có nguồn chụp/hash. 2eceba3 là commit đóng gói.
Sửa guard Việt e132601 có log riêng ngày 22/10 và kiểm tra mô phỏng của Quyền.
Không gán 11 PASS của nguồn cũ cho main tích hợp; cần kết luận cuối rõ phạm vi ca đã kiểm chứng.
Setup/reset/launcher tự động thuộc tuần 2.
