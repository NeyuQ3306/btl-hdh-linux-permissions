# Phân công 3 tuần – Quản lý quyền truy cập và chia sẻ dữ liệu trên Linux

## Phân công báo cáo hiện hành — 14/11/2026

Theo quyết định của Minh Quyền, bỏ hạng mục báo cáo DOCX. Quyền phụ trách biên soạn, chỉnh sửa và xuất slide để thống nhất nội dung với Vương, hai người đại diện trình bày.

| Thành viên | Nhiệm vụ hiện hành |
|---|---|
| Minh Quyền | Review và chốt tích hợp, README/lệnh chạy và SHA cuối; phụ trách slide; trình bày demo 2 và demo 3, kết luận. |
| Đại Vương | Kiểm thử, bàn giao ma trận và bằng chứng, đối chiếu bản tích hợp cuối; trình bày giới thiệu, lệnh dùng chung và demo 1. |
| Thế Khanh | Chuẩn bị máy demo, chạy lệnh và dừng ở output để người báo cáo giải thích; chuẩn bị video theo SHA cuối và kiểm tra quyền truy cập link. |
| Văn Việt | Rà kỹ thuật tệp riêng tư, chia sẻ nhóm, umask và setgid trên slide/kịch bản; ôn vấn đáp demo 2 và demo 3. |
| Thế Phong | Rà kỹ thuật quyền thư mục, sticky bit, xóa/đổi tên trên slide/kịch bản; ôn vấn đáp demo 1. |

Phần trình bày 6 phút, gồm thời gian chạy lệnh; sau đó dành 4 phút trả lời vấn đáp. Máy/VM của Khanh là môi trường thực hiện demo. Không yêu cầu kiểm tra lại trên máy thứ hai, ba lượt tổng duyệt hay kiểm VM dự phòng/restore. Vương và Quyền thống nhất lời nói với slide do Quyền tổng hợp. Việt/Phong gửi xác nhận kỹ thuật hoặc điểm cần sửa theo phần phụ trách. Khanh dùng slide và SHA cuối đã bàn giao để chuẩn bị demo/video. Xem [kịch bản](../demo-script.md).

Các mục giao Khanh làm slide hoặc yêu cầu DOCX trong kế hoạch cũ được thay thế bởi phân công này. Tài liệu và bằng chứng các tuần trước giữ vai trò lịch sử.

## Quyết định phạm vi tuần 2 — 29/10/2026

Trưởng nhóm Minh Quyền thống nhất bỏ tiêu chí VM thứ hai để tập trung hoàn thiện và chốt bài. Vương/Khanh không còn nhiệm vụ chạy VM thứ hai như điều kiện nghiệm thu tuần 2.
Giữ kết luận kiểm thử trên một VM Vương và bằng chứng fresh setup trên clone Quyền theo nguồn/phạm vi riêng; chưa xác nhận tái lập trên môi trường độc lập thứ hai. Bỏ tiêu chí không tạo thêm kết quả PASS hoặc biến lượt chưa chạy thành đã đạt.
Vẫn yêu cầu đủ 11 ca, launcher/reset lặp, review kỹ thuật, đối chiếu nguồn cuối và tài liệu khớp bằng chứng. #24/#25 đã merge; còn review/tích hợp #26 (đối chiếu sau merge) và #23 (tài liệu Khanh) trước quyết định chốt.
Các mốc cũ nhắc VM thứ hai bên dưới là lịch sử kế hoạch đã được thay thế bởi quyết định này.

Nhóm: Minh Quyền, Văn Việt, Thế Phong, Đại Vương, Thế Khanh.
Bắt đầu 17/10/2026; chốt tuần vào 23/10, 30/10 và 06/11/2026. Hạn nội bộ, điều chỉnh nếu lịch nộp môn học khác.
Mục tiêu hiện hành: trình bày tối đa 6 phút theo phân công cập nhật ở trên.
Phạm vi: tệp riêng tư; chia sẻ theo nhóm; quyền thư mục và sticky bit. Không mở rộng ACL/SELinux/setuid/web.
Tuần 1 làm thủ công trước; tuần 2 đóng gói; tuần 3 chốt và tập trình bày. Không coi bộ khung là demo đã hoàn thành.

## TUẦN 1 | 17–23/10/2026
Chốt 23/10: ba tình huống chạy thủ công, có log và giải thích đúng.

| Mã / người | Việc phải làm | Cần ai / bàn giao ai | Đầu ra / kiểm tra |
|---|---|---|---|
| W1-Q • Minh Quyền | 17–18/10: chốt giao diện; chuẩn bị VM, 3 user, nhóm và sandbox. Viết hướng dẫn setup thủ công, xác minh account trùng tên và thư mục cha. | Nhận phản hồi account/path từ Việt, Phong, Vương. Gửi môi trường và interface cho cả nhóm trước khi làm scenario. | scripts/common/, docs/interface.md, README; Vương kiểm tra user/group và phạm vi sandbox. |
| W1-V • Văn Việt | 19–21/10: thực hiện tệp riêng tư và chia sẻ nhóm; soạn lệnh, expected và giải thích 0600/0640/0660, setgid/umask. | Cần W1-Q. Trao đổi Phong về traversal; giao lệnh và log P01–P04/G01–G03 cho Vương, giải thích cho Khanh. | demos/private/manual.md, demos/group-share/manual.md, docs/technical/file-and-group.md; Quyền review. |
| W1-P • Thế Phong | 19–21/10: demo quyền x của thư mục; so sánh xóa trước/sau sticky; thử đổi tên và xóa tệp của mình. | Cần W1-Q; thống nhất fixture với Việt. Gửi ca D01–D04 và log cho Vương; giải thích cho Khanh. | demos/shared-dir/manual.md, docs/technical/directory-and-sticky.md; Vương review. |
| W1-W • Đại Vương | 17–18/10 lập ma trận; 21–22/10 chạy lại lệnh Việt/Phong bằng đúng user, kiểm tra mode và kết quả tệp. Ghi lỗi cụ thể. | Nhận W1-Q, W1-V, W1-P. Trả lỗi cho chủ phần; chuyển bảng đã xác nhận cho Khanh. | tests/manual/acceptance.md, results/raw/dai-vuong/, results/summary/week-1.md; Việt/Phong review. |
| W1-K • Thế Khanh | 17–20/10 dựng đề cương và lý thuyết tối thiểu; 22–23/10 thêm môi trường, 3 tình huống và ảnh/log đã xác nhận. | Khung làm ngay; phần kết quả cần Vương, giải thích cần Việt/Phong, môi trường cần Quyền. | docs/report/outline.md, docs/demo-script.md, docs/qa.md; Việt/Phong duyệt nội dung. |

## TUẦN 2 | 24–30/10/2026
Chốt 30/10: demo có setup/reset, kiểm thử tự động và hướng dẫn chạy; nghiệm thu trong phạm vi một VM, không yêu cầu VM thứ hai.

| Mã / người | Việc phải làm | Cần ai / bàn giao ai | Đầu ra / kiểm tra |
|---|---|---|---|
| W2-Q • Minh Quyền | 24–26/10: đóng gói setup.sh, reset.sh, run_demo.sh và helper chuyển user. Kiểm tra marker, symlink, tài khoản trùng; reset không xóa log. 29–30/10 tích hợp sửa lỗi. | Dựa W1 đã đạt; chốt helper với Việt/Phong/Vương trước khi họ tự động hóa. | scripts/ và README chạy đầy đủ; Vương review, setup/reset hai lượt không gây lỗi. |
| W2-V • Văn Việt | 25–27/10: chuyển hai manual thành run.sh, dùng helper chung; kiểm tra trạng thái đầu/cuối, cập nhật phần kỹ thuật. | Cần giao diện W2-Q; phối hợp W2-W về expected/exit code; gửi ảnh và lời giải thích cho Khanh. | demos/private/run.sh, demos/group-share/run.sh; Quyền review; các ca P/G đạt. |
| W2-P • Thế Phong | 25–27/10: tự động hóa shared-dir; tạo lại fixture giữa hai trạng thái, phân biệt sticky với quyền ghi nội dung. | Cần W2-Q; thống nhất reset và ca D với Vương; gửi tình huống hoàn chỉnh cho Khanh. | demos/shared-dir/run.sh; Vương review; các ca D đạt, không chạm dữ liệu ngoài demo. |
| W2-W • Đại Vương | 24–28/10: viết run_all.sh, thu log; kiểm tra denial đúng nguyên nhân. 28–29/10 đối chiếu nguồn sau tích hợp, bàn giao số liệu cho Khanh; kiểm tra reset lặp và các điều kiện lỗi. | Nhận W2-Q/V/P. Gửi bug có lệnh tái hiện; chỉ đóng bug sau chạy lại. | tests/automated/run_all.sh, results/summary/week-2.md; Việt/Phong review; log theo SHA. |
| W2-K • Thế Khanh | 24–27/10: báo cáo và 6–7 slide nháp; 28–30/10 thử làm theo README, cập nhật kịch bản 9 phút và câu hỏi. | Nhận số liệu W2-W, kỹ thuật W2-V/P và luồng chạy W2-Q. | docs/report/, docs/slides/, docs/demo-script.md, docs/qa.md; Việt/Phong kiểm tra. |

## TUẦN 3 — kế hoạch hiện hành

Các mốc W1/W2 phía trên là lịch sử. Công việc W3 áp dụng phân công và thời lượng hiện hành, thay thế các yêu cầu cũ về DOCX, ba lượt tổng duyệt và VM thứ hai/dự phòng/restore.

| Mã / người | Việc phải hoàn thành | Đầu ra và người nhận |
|---|---|---|
| W3-Q · Quyền | Review bản sửa cache, tích hợp sau review; bàn giao SHA, README/lệnh chạy; biên soạn và xuất slide 6 phút, thống nhất lời nói với Vương. | SHA tích hợp, hướng dẫn cho Khanh, slide và kịch bản. Vương rà bản tích hợp; Việt/Phong rà kỹ thuật nội dung. |
| W3-V · Việt | Rà tệp riêng tư/chia sẻ nhóm, umask và setgid; phản hồi điểm cần sửa ở slide. Ôn vấn đáp demo 2–3. | Xác nhận kỹ thuật theo SHA/bản slide hoặc danh sách lỗi. |
| W3-P · Phong | Rà quyền thư mục, sticky bit, xóa/đổi tên và ngoại lệ; phản hồi slide. Ôn vấn đáp demo 1. | Xác nhận kỹ thuật theo SHA/bản slide hoặc danh sách lỗi. |
| W3-W · Vương | Bàn giao báo cáo, ma trận và bằng chứng đã kiểm; review tích hợp và đối chiếu nguồn cuối. Trình bày mở đầu, lệnh chung, demo 1. | Hồ sơ kiểm thử có phạm vi rõ, xác nhận tích hợp; kiểm lại phần bị ảnh hưởng nếu hành vi thay đổi. |
| W3-K · Khanh | Giữ máy/VM của mình làm máy demo, chạy lệnh và giữ output cho người nói; chuẩn bị video theo SHA cuối. | Môi trường demo của Khanh, link video có quyền xem; đối chiếu cùng SHA và slide Quyền bàn giao. |

Không yêu cầu Khanh dựng hoặc kiểm thêm một máy/VM thứ hai để nghiệm thu. Khâu chuẩn bị máy Khanh chỉ nhằm dùng đúng nguồn, tài khoản và lệnh đã bàn giao. Các ca chưa chạy và giới hạn quan sát trong báo cáo cũ giữ nguyên trạng thái.

## Thứ tự bàn giao hiện hành

1. Quyền đối chiếu candidate và nhánh tích hợp, cập nhật README/lệnh chạy.
2. Vương review tích hợp, Việt/Phong rà kỹ thuật theo phần. Review được giao làm thay phải ghi đúng người thực hiện, không ký tên người khác.
3. Quyền squash merge sau review, ghi SHA main thực tế và bàn giao cho Khanh.
4. Quyền xuất slide; Vương cùng Quyền thống nhất nội dung 6 phút. Khanh dùng cùng SHA cho demo/video.
5. Cả nhóm chuẩn bị 4 phút vấn đáp và đối chiếu checklist nộp. Không yêu cầu chạy lại toàn bộ regression chỉ để bổ sung đóng gói.

## Cách cập nhật tiến độ
Mỗi bàn giao: mã việc, commit/PR, tệp, lệnh kiểm tra, expected/actual, log, người nhận, phần còn thiếu.
Đầu tuần: nhận việc; giữa tuần: gửi PR nháp; cuối tuần: review và nghiệm thu. Không đợi sát hạn mới báo vướng.
Một PR có thể đóng nhiều mã việc nếu cùng phạm vi, nhưng không gộp code của cả nhóm thành một commit không rõ tác giả.

## Điều kiện nghiệm thu cuối
- Các ca P01–P04, G01–G03, D01–D04 đạt, người thực hiện là user thường.
- Có setup/reset an toàn và chạy lặp, log gắn commit, README khớp nguồn đã nghiệm thu trên một VM.
- Slide do Quyền phụ trách; trình bày 6 phút và vấn đáp 4 phút. Khanh thao tác demo trên máy/VM của mình.
- Slide/video khớp SHA và bằng chứng. Không yêu cầu DOCX, máy thứ hai, ba lượt tổng duyệt hay kiểm restore.
- Cả nhóm giải thích được câu hỏi nền tảng, ghi rõ phần chưa kiểm.

## Phân vai báo cáo 6 phút và vấn đáp 4 phút
Vương giới thiệu và trình bày demo 1; Quyền trình bày demo 2, demo 3 và kết luận. Khanh chạy toàn bộ lệnh, chờ kết quả và giữ màn hình để người nói giải thích output. Quyền phụ trách slide, Việt/Phong rà kỹ thuật.
Chi tiết thời lượng: [kịch bản](../demo-script.md).
