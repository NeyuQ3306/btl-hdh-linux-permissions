# Quy tắc làm việc chung – đề tài phân quyền Linux
Áp dụng từ 17/10/2026 cho Minh Quyền, Văn Việt, Thế Phong, Đại Vương, Thế Khanh.

## 1. Một đầu việc, một nhánh, một người làm
- Không push trực tiếp main, không force-push và không rewrite lịch sử.
- Mỗi việc có mã tuần/người, phạm vi tệp, đầu vào cần nhận, đầu ra và người kiểm tra.
- Nhánh mới: `feat/quyen-w1-env`, `feat/viet-w1-file-permissions`, `feat/phong-w1-sticky`, `test/vuong-w1-cases`, `docs/khanh-w1-outline`.
- Dùng PR nhỏ; commit rõ mục đích; chỉ stage các tệp đã đọc diff.
- Không tiếp tục phát triển đề tài mới trên các nhánh cgroups.

## 2. Phạm vi và review
| Người | Tệp chính | Reviewer |
|---|---|---|
| Quyền | README, cấu hình gốc, .github/, scripts/, docs/interface.md, docs/plan/, docs/transition.md; slide tại docs/slides/ và docs/Slide.md | Vương; Việt/Phong rà kỹ thuật slide theo phần |
| Việt | demos/private/, demos/group-share/, docs/technical/file-and-group.md | Quyền |
| Phong | demos/shared-dir/, docs/technical/directory-and-sticky.md | Vương |
| Vương | tests/, results/summary/, docs/evidence-format.md | Việt và Phong |
| Khanh | Chuẩn bị máy và thao tác demo, video; phối hợp docs/demo-script.md, docs/qa.md, docs/release.md | Việt và Phong |
- Mỗi người chỉ thêm log trong results/raw/<ten>/<run-id>/, không sửa log người khác.
- Sửa tệp người khác phải thống nhất chủ tệp trước; tệp dùng chung do chủ phần thực hiện.
- Cập nhật 14/11/2026: bỏ hạng mục báo cáo DOCX. Quyền tổng hợp và xuất slide, thống nhất nội dung với Vương. Vương giới thiệu và trình bày demo 1; Quyền trình bày demo 2–3 và kết luận; Khanh thao tác toàn bộ lệnh demo. Tài liệu phân công do Quyền quản lý. Thời lượng 6 phút trình bày + 4 phút vấn đáp. Khanh dùng máy/VM của mình để demo; không yêu cầu kiểm máy thứ hai, ba lượt tổng duyệt hoặc kiểm VM dự phòng/restore.

## 3. Bàn giao và phụ thuộc
- Mẫu: mã việc → commit/PR → tệp/log → kết quả thực tế → người nhận → điểm còn lỗi.
- Quyền chốt tài khoản/nhóm/đường dẫn → Việt và Phong xây tình huống → Vương kiểm tra → Khanh lấy bằng chứng đã xác nhận.
- Tuần 1 ưu tiên lệnh thủ công; tuần 2 mới đóng gói tự động; tuần 3 chốt nội dung và tổng duyệt.
- Không đổi account, thư mục, mode hoặc tên scenario mà không cập nhật docs/interface.md và các bên sử dụng.
- Các hạn tuần trong docs/plan/phan-cong-3-tuan.md là mốc chốt; báo sớm nếu vướng.

## 4. Quy trình Git
Trước khi tạo nhánh, commit/cất riêng thay đổi đang làm; không dùng reset --hard để dọn.
```bash
git fetch origin
git switch main
git pull --ff-only origin main
git switch -c feat/viet-w1-file-permissions
# sửa đúng phần của mình
git diff
git add demos/private/ docs/technical/file-and-group.md
git diff --cached
git commit -m "feat: add private file demo"
git push -u origin feat/viet-w1-file-permissions
```
Trước khi merge PR, chủ nhánh cập nhật `git merge origin/main` sau `git fetch origin`, giải quyết conflict với chủ tệp và chạy lại phần liên quan. Không chọn toàn bộ ours/theirs khi chưa đọc.
Quyền Squash and merge sau khi reviewer xác nhận. PR của Quyền do Vương review.
Chưa merge khi CI lỗi, thiếu log, còn conflict hoặc nhận xét chưa xử lý.
Tài liệu không đổi hành vi cần review nội dung; PR code demo phải kiểm thử trên VM.

## 5. Quy ước demo
- Chỉ tạo tài khoản thí nghiệm có tiền tố hdperm_; không thay quyền thư mục thật của người dùng.
- Root/sudo chỉ dùng khâu chuẩn bị; phép thử đọc/sửa/xóa chạy bằng user thường và ghi `id`.
- Dùng `sudo -u hdperm_bob -- ...` để bắt đầu tiến trình kiểm thử mới sau khi thay nhóm; kiểm tra `id`, không dựa vào session cũ.
- Setup/reset phải kiểm tra đường dẫn cố định, từ chối symlink/đường dẫn ngoài vùng demo, không xóa user có sẵn không do demo tạo. Có marker/manifest do root sở hữu để nhận diện dữ liệu được tạo.
- Reset chỉ khôi phục dữ liệu demo; không xóa log. Không tự động xóa tài khoản để reset mỗi lượt.
- Không dùng chmod -R 777 để chữa lỗi. Không thử trên /home thật, /etc hoặc thư mục Windows chia sẻ.
- Không tắt các cơ chế bảo vệ hệ thống để làm demo chạy được; ghi nhận nếu môi trường làm kết quả khác dự kiến.
- UTF-8, LF, Bash 2 dấu cách. Không commit mật khẩu, token, VM, video lớn hoặc dữ liệu cá nhân.
- Trạng thái “bị từ chối đúng dự kiến” là PASS của ca kiểm thử, không phải lỗi script; phải kiểm tra cả trạng thái tệp sau thao tác.

## 6. Bằng chứng và chốt tuần
Ghi SHA, môi trường, user/group, mode trước/sau, lệnh, exit code, expected/actual, PASS/FAIL.
Không ghi PASS khi chưa chạy; CI cú pháp không chứng minh quyền truy cập hoạt động đúng.
Tuần 1: 3 tình huống thủ công. Tuần 2: setup/reset và chạy độc lập. Tuần 3: tổng duyệt và gói nộp.
Quy tắc review được thực hiện trong nhóm; không tuyên bố GitHub đã cưỡng chế bảo vệ main nếu chưa cấu hình được.
