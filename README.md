# Quản lý quyền truy cập và chia sẻ dữ liệu trên Linux

## Cập nhật W3 hiện hành — 18/11/2026

- **Trình bày 6 phút, trả lời vấn đáp 4 phút.** Vương nói mở đầu, lệnh chung và demo 1; Quyền nói demo 2–3 và kết luận.
- **Quyền phụ trách slide. Không yêu cầu báo cáo DOCX.**
- **Khanh thao tác toàn bộ demo trên máy/VM của Khanh**, chạy lệnh rồi giữ output để người trình bày giải thích. Không yêu cầu kiểm lại trên máy thứ hai.
- Kế hoạch hiện hành bỏ yêu cầu ba lượt tổng duyệt và kiểm VM dự phòng/restore. Giới hạn và kết luận của từng bằng chứng cũ giữ nguyên.
- Candidate đã kiểm: `2d8a6e7b27c13ebca79266b730fd53e378a14763`. Bản tích hợp và slide được Quyền chỉ định merge qua PR #31, không chờ xác nhận Vương thêm cho lần này. SHA bàn giao là SHA commit squash merge #31, ghi trong mô tả PR sau merge.
- Slide đã chốt: [PowerPoint W3-20261118-r01](docs/slides/SLIDE_BTL_HDH_6_PHUT.pptx), 7 slide chính + 2 phụ lục, có Notes lời nói. Mỗi demo trình bày lý thuyết trên slide rồi chạy và giải thích output tại Terminal.
- [Kịch bản 6+4 phút](docs/demo-script.md) · [Phân công](docs/plan/phan-cong-3-tuan.md) · [Bàn giao Quyền cho Khanh](docs/plan/w3-quyen-handoff.md) · [Checklist nộp](docs/release.md).

Các phần tiến độ W1/W2 bên dưới lưu lịch sử theo ngày; áp dụng phân công/thời lượng hiện hành ở trên cho buổi báo cáo.

## Chốt tuần 2 — 30/10/2026

**ĐÃ CHỐT tuần 2 theo yêu cầu trực tiếp của trưởng nhóm Minh Quyền**, sau khi #23 được tích hợp tại `6ee91cf1569e4c248f9b18e2e9d0982b02e6552b`.
Môi trường, ba scenario, runner/bằng chứng và tài liệu W2 đã vào main qua #20/#21/#22/#23/#24/#25/#26/#27.
Đối chiếu nguồn cuối giữ nguyên 31/31 blob/mode scripts/demos so với nguồn VM `9bf3724`; đây là đối chiếu nguồn, không phải lượt VM mới.
Kết quả VM Vương ngày 28/10: 4 private + 3 group-share + 11 all-r01 + 11 all-r02 = 29 kết quả của 11 mã ca; reset hai lượt baseline giống nhau, verify đầu/cuối đạt.
Phạm vi một VM; tiêu chí VM thứ hai đã bỏ theo quyết định #27, không ghi thành đã kiểm chứng hai máy.
Tài liệu/slide: Việt approve P/G tại 1c7dd04, Phong approve D/chung tại 2d2089d. Review slide dựa trên PNG; chưa xác minh độc lập PDF/ZIP đồng nhất với ảnh. Hoàn thiện bản xuất, tổng duyệt và gói nộp thuộc tuần 3.
Xem [biên bản chốt](docs/plan/bien-ban-chot-tuan-2-20261030.md).
Các trạng thái “chưa chốt/chờ merge” dưới đây là lịch sử theo thời điểm, được thay thế bởi cập nhật này.


## Quyết định phạm vi tuần 2 — 29/10/2026

Trưởng nhóm Minh Quyền thống nhất bỏ tiêu chí VM thứ hai để tập trung hoàn thiện và chốt bài. Vương/Khanh không còn nhiệm vụ chạy VM thứ hai như điều kiện nghiệm thu tuần 2.
Giữ kết luận kiểm thử trên một VM Vương và bằng chứng fresh setup trên clone Quyền theo nguồn/phạm vi riêng; chưa xác nhận tái lập trên môi trường độc lập thứ hai. Bỏ tiêu chí không tạo thêm kết quả PASS hoặc biến lượt chưa chạy thành đã đạt.
Vẫn yêu cầu đủ 11 ca, launcher/reset lặp, review kỹ thuật, đối chiếu nguồn cuối và tài liệu khớp bằng chứng. #24/#25 đã merge; còn review/tích hợp #26 (đối chiếu sau merge) và #23 (tài liệu Khanh) trước quyết định chốt.
Các mốc cũ nhắc VM thứ hai bên dưới là lịch sử kế hoạch đã được thay thế bởi quyết định này.


## Tiến độ tuần 2 — 28/10/2026

Môi trường và cả ba scenario tự động đã tích hợp trên main `9bf372426aa0d9455bad01308d2e48f2c3cdbca6`:
Quyền #21 (`5bdb03e`), Phong #20 (`7a668f3`), Việt #22 (`9bf3724`), sau review đúng chủ phần.

[PR #24 — W2-W](https://github.com/NeyuQ3306/btl-hdh-linux-permissions/pull/24) tại `c99c800` bàn giao runner và bằng chứng trên nguồn tích hợp:
private 4 PASS, group-share 3 PASS, hai lượt all mỗi lượt 11/11 PASS; reset hai lượt exit 0 với trạng thái baseline giống nhau.
Đây là 29 kết quả của 11 mã ca. Phong đã approve phần D/collector liên quan; còn Việt review P/G. PR chưa merge.
Kết quả VM này do Vương bàn giao, không phải lượt chạy mới của người cập nhật README.

[PR #23 — W2-K](https://github.com/NeyuQ3306/btl-hdh-linux-permissions/pull/23) tại `8ea2f63` bổ sung tài liệu và slide, chờ Việt/Phong review lại.
#24 đã merge tại `3f7b877`; còn review/tích hợp #26 và #23, xác nhận nguồn cuối và cập nhật biên bản chốt tuần 2.
Xem [thứ tự công việc và bàn giao](docs/plan/thu-tu-cong-viec-tuan-2.md).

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
4. Trên VM chưa có account/sandbox demo, tạo mới:
   ```bash
   sudo bash scripts/setup.sh
   ```
   Với môi trường demo đã quản lý, kiểm tra và nhận môi trường hiện có:
   ```bash
   sudo bash scripts/setup.sh --adopt-w1
   ```
   Adopt không sửa hoặc chuẩn hóa cấu hình sai. Giữ snapshot trước thay đổi; nếu setup lỗi giữa chừng, giữ log và xử lý theo hướng dẫn bàn giao.
5. Kiểm tra môi trường:
   ```bash
   sudo bash scripts/verify.sh
   ```
6. Trong chính Terminal dùng để demo, xác thực sudo rồi chạy launcher bằng tài khoản điều phối thường:
   ```bash
   sudo -v
   sudo -n -v
   bash scripts/run_demo.sh all
   ```
   Chỉ chạy launcher khi `sudo -n -v` trả exit 0. Launcher yêu cầu xác thực sẵn tại Terminal đó. Nếu hết phiên xác thực, chạy lại `sudo -v` trước lượt tiếp theo.
   Có thể chọn `private`, `group-share` hoặc `shared-dir`. Launcher reset trước lượt và gọi scenario tuần tự.
7. Đưa fixture về trạng thái vắng để bàn giao:
   ```bash
   sudo bash scripts/reset.sh
   sudo bash scripts/verify.sh
   ```

Scenario/launcher tạo bằng chứng theo lượt; verify môi trường exit 0 không thay kết quả P/G/D.
Runner kiểm chứng W2 đã tích hợp qua #24; kết quả W3 dẫn theo gói Vương bàn giao, xem hướng dẫn bàn giao hiện hành.
Các manual W1 vẫn được giữ để học và truy vết; đọc guard fixture trước khi dùng.

## Thành viên và bàn giao
| Thành viên | Phần phụ trách | Reviewer |
|---|---|---|
| Minh Quyền | Môi trường, tích hợp, kế hoạch; phụ trách slide và trình bày demo 2–3 | Đại Vương; Việt/Phong rà kỹ thuật slide |
| Văn Việt | Tệp riêng tư, chia sẻ nhóm, setgid/umask | Minh Quyền |
| Thế Phong | Quyền thư mục, traversal, sticky bit | Đại Vương |
| Đại Vương | Kiểm thử, đối chiếu bằng chứng; giới thiệu và trình bày demo 1 | Việt và Phong |
| Thế Khanh | Chuẩn bị máy, thao tác toàn bộ demo, video và phối hợp kịch bản/Q&A | Việt và Phong |

Cập nhật phân công 14/11/2026: bỏ hạng mục báo cáo DOCX. Quyền làm slide và thống nhất nội dung với Vương; hai người đại diện trình bày 6 phút, sau đó vấn đáp 4 phút. Khanh dùng máy/VM của mình, chạy lệnh và giữ output để người trình bày giải thích. [Phân công hiện hành](docs/plan/phan-cong-3-tuan.md).

Quyền bàn giao user/group/path → Việt và Phong làm scenario → Vương kiểm tra →
Quyền tổng hợp slide, Khanh chuẩn bị demo/video theo bằng chứng và SHA đã xác nhận. Account chỉ tồn tại trên VM đã setup,
không được tạo khi git pull.

## Cấu trúc đang sử dụng
| Đường dẫn | Nội dung |
|---|---|
| scripts/common/ | Setup, reset, verify, launcher và helper actor; hướng dẫn W1 |
| demos/private/, demos/group-share/ | Phần tình huống của Việt |
| demos/shared-dir/ | Phần tình huống của Phong |
| tests/manual/, tests/automated/ | Ma trận thủ công; kiểm thử tự động đang bàn giao tại #24 |
| results/raw/, results/summary/ | Log thực tế theo người/lượt và bảng tổng hợp |
| docs/interface.md, docs/technical/ | Giao diện và giải thích kỹ thuật |
| docs/plan/ | Phân công, tiến độ, bàn giao |
| docs/report/, docs/slides/ | Tài liệu báo cáo và thuyết trình |
| docs/demo-script.md, docs/qa.md, docs/release.md | Kịch bản, vấn đáp, checklist nộp |

## Mốc hoàn thiện
- 23/10: ba tình huống thủ công có log và giải thích đúng.
- 30/10: đóng gói setup/reset/launcher; kiểm thử tự động và hoàn thiện tài liệu trên phạm vi một VM đã nghiệm thu.
- W3 hiện hành: slide do Quyền phụ trách, trình bày 6 phút + vấn đáp 4 phút; Khanh demo trên máy/VM của mình.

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
