# Công việc còn lại để chốt tuần 1
Cập nhật ngày 22/10/2026. Hạn chốt 23/10/2026.
Đề tài: Quản lý quyền truy cập và chia sẻ dữ liệu trên Linux.
Nguồn trạng thái: PR và review đã kiểm tra trên GitHub, không suy diễn việc local chưa push.

## Đã hoàn thành
- W1-Q: môi trường, verifier và log VM đã được Vương review; PR #8/#9 đã merge.
- W1-V: Quyền đã approve e132601 sau sửa guard ghi đè, kiểm tra mô phỏng hai nhánh và đối chiếu log bổ sung; PR #12 đã merge.
- W1-P: Vương đã xác nhận D01–D04 PASS, không có điểm chặn ở 79c3309; PR #11 đã merge sau đồng bộ main và CI.
- Đã có đủ ba manual trên main. Các file scenario và log gốc được giữ nguyên khi tích hợp.
- W1-W: có bộ bằng chứng độc lập báo 11 PASS tại PR #13 (2eceba3); Việt đã đối chiếu P/G, Phong đã đối chiếu D.
- W1-K: đã có đề cương/kịch bản/Q&A và bảng kết quả ở PR #10 (3f20f6f), chờ review.

## Danh sách cần thực hiện theo người
| Người | Công việc còn lại | Cần nhận từ ai | Đầu ra / người xác nhận |
|---|---|---|---|
| Minh Quyền | Đã hoàn tất review Việt và tích hợp hai scenario. Bàn giao bản cập nhật README/tiến độ này cho Vương review; sau khi #10/#13 đủ review thì tích hợp, kiểm tra diff/CI và chốt biên bản. | Vương review tài liệu Quyền; Việt/Phong review #10/#13 | PR cập nhật tiến độ; cuối cùng main và biên bản chốt tuần. Không tự duyệt PR của mình. |
| Văn Việt | Rà phần helper chung/P-G của PR #13, nêu rõ phạm vi và kết luận; review phần quyền tệp/nhóm/setgid/umask trên PR #10. Nếu bản tích hợp có thay đổi hành vi thì phối hợp chạy lại phần bị ảnh hưởng. | Mã helper Vương; tài liệu Khanh; main đã tích hợp | Nhận xét review nêu lỗi hoặc xác nhận; phản hồi cho Vương/Khanh. Phần sửa lỗi report.txt đã xong. |
| Thế Phong | Rà phần helper chung/D của PR #13 trong phạm vi phù hợp; review phần traversal, sticky, xóa/đổi tên và ngoại lệ trên PR #10. | Mã helper Vương; tài liệu Khanh | Nhận xét review, phản hồi cho Vương/Khanh. Manual/log D01–D04 đã được tích hợp. |
| Đại Vương | Xử lý nhận xét helper, cập nhật mô tả PR #13 hết mâu thuẫn chờ xác nhận; chỉ chuyển ready khi đủ review. Review bản cập nhật README/tiến độ của Quyền. Đối chiếu bản main cuối với nguồn đã chạy; chạy lại phần bị ảnh hưởng và lưu run mới nếu cần. | Review Việt/Phong và main tích hợp | #13 sẵn sàng tích hợp; review tài liệu Quyền; kết luận rõ nguồn/SHA được nghiệm thu. |
| Thế Khanh | Thêm link tới PR #13/bảng/log/metadata nguồn, ghi rõ refs và dirty-state lúc chạy. Xử lý review Việt/Phong; diễn đạt Q&A chính xác, dùng sudo -u theo interface. Cập nhật tài liệu khi các PR được tích hợp. | Bằng chứng Vương; review Việt/Phong | PR #10 được duyệt; đề cương/kịch bản/Q&A khớp cùng phiên bản và bằng chứng. |

## Điểm cần lưu ý khi review tài liệu Khanh
- Hash hỗ trợ đối chiếu tính toàn vẹn; không tự chứng minh chưa từng có sửa đổi hoặc đã được nghiệm thu.
- Các thao tác trong project/private phải khớp ownership: private thuộc root:root 0755,
  fixture secret.txt do quản trị chuẩn bị và giao Alice, không bảo Alice tự tạo tệp trong private.
- Umask là mặt nạ lúc tạo, áp dụng cả khi root tạo tệp; tránh nói root bỏ qua umask.
- Quyền xóa cần w+x và các điều kiện như sticky/đặc quyền, không mô tả phụ thuộc “hoàn toàn” vào w+x.
- Dùng sudo -u USER -- COMMAND cho tài khoản demo khóa mật khẩu/nologin.
- setup/reset/launcher tự động là đầu ra tuần 2; chỉ trình bày như kế hoạch khi chưa triển khai.
- Ghi rõ kết quả 11 PASS của Vương được chạy từ nguồn ghim, không gán hồi tố cho commit main tích hợp.

## Thứ tự chốt còn lại
1. Việt/Phong review #10 và phần helper #13; Khanh/Vương sửa nếu có nhận xét.
2. Vương review tài liệu tiến độ của Quyền; chuyển #13 khỏi draft khi sẵn sàng.
3. Quyền tích hợp những PR đã được duyệt, cập nhật main vào nhánh có thay đổi nền trước merge.
4. Vương đối chiếu bản cuối và kiểm chứng lại ca bị ảnh hưởng; ghi SHA, lệnh và log mới nếu chạy.
5. Cả nhóm xác nhận biên bản: ba tình huống thủ công, 11 ca có bằng chứng, tài liệu khớp, không còn lỗi chặn.

## Giới hạn bằng chứng hiện tại
- Bộ 11 PASS của Vương chạy HEAD local 4d91643 có working tree dirty, nguồn W1-Q main 2d91c39,
  manual Phong 79c3309 và manual Việt 4a56506; snapshot nguồn/hash được lưu tại PR #13.
- Việt sửa guard ở e132601 và bổ sung lượt 20261022-195644-fixture-guard-r01.
  Quyền đã mô phỏng kiểm tra nhánh existing/absent; đây không phải lần chạy VM toàn bộ.
- Chưa tuyên bố 11 ca đã được chạy lại trên main sau tích hợp.
- Chưa chốt tuần 1 toàn nhóm. Tuần 2 chưa cần hoàn thành trong mốc tuần 1.
