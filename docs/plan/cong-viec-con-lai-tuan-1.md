# Công việc còn lại để chốt tuần 1
Cập nhật 23/10/2026. Hạn 23/10/2026. **Chưa chốt tuần 1.**

## Đã hoàn thành
- #8/#9 môi trường, #12 P/G và guard e132601, #11 D, #13 bằng chứng/helper đã tích hợp.
- #14 được Vương approve tại f0650e5; hai check syntax success; squash merge thành dccdee4278d360dcb2d866e557d87e09c409b77d.
- #10 head 0c11076: Khanh đã sửa ba điểm Quyền; Phong xác nhận phần D; Quyền đã approve lại tại [review 5630943113](https://github.com/NeyuQ3306/btl-hdh-linux-permissions/pull/10#pullrequestreview-5630943113). Còn Việt review P/G.

## Công việc từng thành viên
| Người | Việc còn lại |
|---|---|
| Minh Quyền | Nhận review Vương cho cập nhật tài liệu lần này; tích hợp #10 sau Việt xác nhận và chủ nhánh đồng bộ main; kiểm tra CI/diff rồi tích hợp. Nhận kiểm chứng Vương và cập nhật biên bản chốt khi đủ điều kiện. |
| Văn Việt | Review #10 phần private/P/G/setgid/umask; phối hợp đối chiếu guard report.txt trên nguồn main mới. |
| Thế Phong | Phần D của #10 đã được xác nhận tại 0c11076; review lại nếu bản mới thay đổi phạm vi D. |
| Đại Vương | Kiểm chứng nguồn main tích hợp bằng manual hiện tại; ghi SHA, dirty-state, lệnh và log mới. Kiểm tra report.txt có sẵn phải dừng và giữ nguyên nội dung/hash/quyền/inode; tệp mới tạo đúng nội dung/owner/group/mode 0660. Đồng bộ bảng tổng kết/HANDOFF và review cập nhật tài liệu Quyền. |
| Thế Khanh | Nhận review P/G của Việt, xử lý góp ý nếu có; đồng bộ main vào nhánh #10 và kiểm tra nội dung trước tích hợp. |

## Nguồn bằng chứng
11 PASS thuộc run 20261021-231610-manual-r01: W1-Q 2d91c39, Việt 4a56506, Phong 79c3309; HEAD local 4d91643 **dirty**.
2eceba3 đóng gói bằng chứng; 1893f8a và dccdee4 là tích hợp, không phải nguồn được chạy hồi tố.
Regression guard của Việt/Quyền và 14 kiểm thử helper không thay lượt kiểm chứng VM mới của Vương.
replay_handoffs.py dùng snapshot cũ, không dùng để tuyên bố đã chạy manual main mới.

## Điều kiện chốt
#10 đủ review và tích hợp; cập nhật tài liệu Quyền được Vương review và tích hợp; bằng chứng hợp lệ cho ba tình huống/11 ca được truy vết, phần thay đổi được kiểm chứng trên nguồn mới; Vương xác nhận bản cuối; Quyền ghi biên bản chốt.
Setup/reset/launcher tự động thuộc tuần 2.
