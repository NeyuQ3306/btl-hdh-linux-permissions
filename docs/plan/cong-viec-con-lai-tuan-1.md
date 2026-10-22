# Công việc còn lại để chốt tuần 1
Cập nhật 22/10/2026 lúc 23h. Hạn 23/10/2026. **Chưa chốt tuần 1.**
Nguồn: PR, review, CI và bằng chứng thực tế trên GitHub.

## Đã tích hợp
- Quyền: #8/#9; Việt: #12 sau sửa guard e132601; Phong: #11.
- Vương: #13 đã ready, Việt approve helper chung/P-G tại 6bd46c4; Phong xác nhận bằng chứng và helper D tại 2eceba3.
- #13 squash merge tại `1893f8afc35288af4cc2f56a3dd5e21d5adb501e`. Các blob helper/raw không đổi khi đồng bộ main. Hai check syntax success; kiểm tra tích hợp chạy lại 9+5 kiểm thử helper đạt.
- Không dùng kiểm thử helper hoặc CI cú pháp thay nghiệm thu VM.

## Việc còn lại từng người
| Người | Việc cần hoàn thành | Đầu ra / xác nhận |
|---|---|---|
| Minh Quyền | Đã tích hợp #13 và sửa trạng thái lỗi thời trong #14 theo Request changes của Vương; đồng bộ main vào nhánh bàn giao. Tích hợp #14/#10 sau đủ review, kiểm tra bản cuối và cập nhật biên bản khi đủ điều kiện. | #14 cần Vương review lại; chưa tự duyệt. |
| Văn Việt | Review kỹ thuật P/G, setgid/umask trong #10 sau khi Khanh sửa; phối hợp Vương kiểm tra phần guard group-share mới trên bản tích hợp. | Review #10 đúng phạm vi; nguồn/lệnh/log rõ ràng. Review helper #13 đã xong. |
| Thế Phong | Kiểm tra lại #10 sau khi Khanh xử lý sáu nhận xét ở review 3f20f6f. | Xác nhận nội dung D/traversal/sticky và nguồn bằng chứng. Review helper D #13 đã xong. |
| Đại Vương | Review lại #14 đã sửa; đối chiếu main cuối với nguồn đã chạy, kiểm chứng phần bị ảnh hưởng trên VM và ghi kết luận bản tích hợp. | SHA/dirty-state, lệnh, expected/actual, log/run mới nếu chạy; không gán 11 PASS cũ cho main mới. |
| Thế Khanh | Sửa #10 theo review Phong; bổ sung nguồn ghim/dirty-state; nhận review Việt/Phong. | Đề cương, kịch bản, Q&A đúng kỹ thuật và khớp bằng chứng. |

## Các điểm đang chặn PR #10
Theo [review Phong](https://github.com/NeyuQ3306/btl-hdh-linux-permissions/pull/10):
1. Gắn người chạy, run và link result.csv/terminal.log/metadata/review.json tại nguồn đóng gói 2eceba3 ngay cạnh bảng 11 PASS.
2. SHA-256 chỉ đối chiếu byte với metadata, không chứng minh nguồn đáng tin hoặc loại trừ mọi can thiệp.
3. Xóa tên tệp cần w+x thư mục cha trong điều kiện thông thường; sticky và hạn chế hệ thống có thể chặn. rm -f không vượt quyền.
4. Sticky không cấp w+x, không bảo vệ nội dung khi tệp cho ghi. 0777 chưa sticky, 1777 là rwxrwxrwt; demo 1770 là drwxrwx--T.
5. D01: shared/traversal 0760 -> 0770, cùng tệp 0644; khôi phục x trước D02 -> D03 -> D04.
6. Chạy lặp qua setup/reset là mục tiêu tuần 2; replay lịch sử tuần 1 cần fixture vắng sẵn.

## Nguồn bằng chứng và điều kiện chốt
Bộ 11 PASS của Vương thuộc run `20261021-231610-manual-r01`:
W1-Q 2d91c39, manual Việt 4a56506, Phong 79c3309; HEAD local 4d91643 **dirty**.
2eceba3 là commit đóng gói; 1893f8a là commit tích hợp, đều không phải SHA sạch đã chạy hồi tố.
Guard group-share e132601 có regression riêng; replay_handoffs.py vẫn dùng snapshot lịch sử.

Chỉ chốt khi #10/#14 đủ review và tích hợp, ba tình huống/11 ca có bằng chứng hợp lệ,
tài liệu khớp nguồn và Vương xác nhận bản tích hợp cuối. Setup/reset/launcher tự động là tuần 2.
