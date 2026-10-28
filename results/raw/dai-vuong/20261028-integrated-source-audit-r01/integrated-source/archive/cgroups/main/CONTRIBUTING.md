# Quy tắc làm việc nhóm cgroups v2

Áp dụng cho Minh Quyền, Văn Việt, Thế Phong, Đại Vương và Thế Khanh.
Mục tiêu là giảm xung đột và giữ main chạy được. Không có quy tắc nào bảo đảm tuyệt đối không có conflict.

## 1. Một việc một nhánh một người phụ trách
- `main` là bản đã tích hợp. Không code hoặc push trực tiếp lên main sau khởi tạo.
- Tạo nhánh theo nhiệm vụ: `feat/viet-cpu-baseline`, `fix/phong-memory-log`, `docs/khanh-report`.
- Không giữ một nhánh cá nhân xuyên suốt 4 tuần. Tạo PR nhỏ, thường trong 1–2 ngày.
- Mỗi Issue ghi người làm, người kiểm tra, tuần/hạn, tệp dự kiến sửa và tiêu chí nghiệm thu.
- Không force-push, không rewrite lịch sử main, không commit mật khẩu/token.

## 2. Phạm vi tệp
| Người phụ trách | Tệp hoặc thư mục chính | Người kiểm tra |
|---|---|---|
| Minh Quyền | README.md, cấu hình gốc, .github/, scripts/common/, scripts/run_demo.sh, docs/interface.md | Đại Vương |
| Văn Việt | workloads/cpu/, scripts/cpu/, docs/technical/cpu.md | Minh Quyền |
| Thế Phong | workloads/memory/, scripts/memory/, docs/technical/memory.md | Đại Vương |
| Đại Vương | tools/, tests/manual/, results/summary/, docs/data-format.md | Việt và Phong |
| Thế Khanh | docs/report/, docs/slides/, docs/demo-script.md, docs/qa.md, docs/release.md | Việt và Phong |

- Bảng là trách nhiệm theo thỏa thuận, chưa phải quyền GitHub cưỡng chế.
- Muốn sửa tệp người khác: báo trên Issue, thống nhất người thực hiện và thời điểm trước.
- Tệp chung như README, giao diện, schema chỉ người phụ trách sửa; người khác góp nội dung trong Issue/PR.
- Thay tham số hoặc schema phải cập nhật bên gọi/bên đọc cùng đợt, được chủ các phần liên quan đồng ý.
- Không đổi tên hàng loạt hoặc format cả repo trong PR chức năng.
- Dữ liệu: mỗi người thêm `results/raw/<ten-khong-dau>/<run-id>/`; run-id gồm thời điểm và cấu hình/lần đo. Không ghi đè hoặc sửa log gốc.
- Báo cáo DOCX/PPTX không merge nội dung tự động: Khanh là người xuất bản duy nhất; thành viên gửi phần kỹ thuật bằng Markdown riêng. Nếu dùng Google Docs/Slides thì ghi một liên kết nguồn chung, Khanh xuất bản chốt.

## 3. Luồng Git hằng ngày
Lần đầu, thay URL bên dưới bằng URL repo đã được tạo:
```bash
git clone <URL-REPO>
cd btl-hdh-cgroups-v2
git switch main
git pull --ff-only origin main
git switch -c feat/viet-cpu-baseline
```
Sau khi sửa, kiểm tra trước khi đưa lên:
```bash
git status
git diff
# Thay đường dẫn dưới bằng tệp thực sự đã sửa
git add workloads/cpu/cpu_work.py
git diff --cached
git commit -m "feat(cpu): them workload co dinh"
git push -u origin feat/viet-cpu-baseline
```
Không dùng `git add .` nếu chưa rà tất cả tệp mới/sửa. Tạo Pull Request, base=main và compare=nhánh công việc.

Trước khi bàn giao, khi main có cập nhật (commit việc đang làm trước, không merge với thay đổi chưa lưu):
```bash
git fetch origin
git merge origin/main
# Chạy lại phần bị ảnh hưởng rồi:
git push
```
Không dùng pull/rebase tùy tiện trên nhánh chia sẻ. Mặc định nhóm dùng merge main vào nhánh để không cần force-push.

## 4. Kiểm tra và merge
- PR mô tả mục tiêu, Issue, tệp sửa, lệnh chạy, kết quả thật và log/ảnh cần thiết.
- Người khác phải review và chạy phần bị ảnh hưởng trên VM. Kiểm tra cú pháp CI không thay thế chạy cgroups thật.
- CPU: cùng khối lượng công việc, đúng quota, có throttling; RAM: hữu hạn, đúng giới hạn, bằng chứng OOM và cleanup.
- Quyền merge từng PR bằng Squash and merge sau khi người kiểm tra xác nhận; PR của Quyền do Vương kiểm tra.
- Sau một PR thay tệp chung, PR còn lại cập nhật main và kiểm tra lại trước khi merge.
- Không merge khi còn conflict, CI lỗi, thiếu bằng chứng hoặc review chưa giải quyết.
- Sau merge: chuyển main, `git pull --ff-only origin main`; tạo nhánh mới cho việc tiếp theo. Chỉ xóa nhánh cũ khi chắc chắn mọi thay đổi đã được gộp; không ép xóa khi chưa kiểm tra.

## 5. Khi có conflict
1. Dừng và báo người phụ trách tệp; không chọn toàn bộ ours/theirs khi chưa đọc.
2. `git status` xác định tệp xung đột; mở từng tệp, xử lý các vùng `<<<<<<<`, `=======`, `>>>>>>>` để giữ đúng ý của hai thay đổi.
3. Chạy lại phần liên quan; `git add <tep-da-xu-ly>` rồi `git commit`, `git push`; yêu cầu review lại.
4. Nếu chưa biết xử lý: `git merge --abort` để hủy lần merge đang diễn ra, rồi trao đổi với Quyền. Lệnh này chỉ áp dụng khi đang merge; đừng dùng reset --hard để thử sửa lỗi.
5. Với Word/PowerPoint: giữ cả hai bản ngoài Git làm tham chiếu, giao Khanh tổng hợp thành một bản; không ghép nhị phân.

## 6. Quy ước kỹ thuật và bằng chứng
- UTF-8, LF cho code; Python 4 dấu cách, Bash 2 dấu cách. .gitattributes chuẩn hóa LF khi checkout script.
- Chạy Bash bằng `bash <script>` nếu chưa đặt quyền executable.
- Chỉ chạy tải và thử OOM trong VM; cleanup chỉ tác động unit/PID của demo, không kill hàng loạt.
- Bộ thu chạy ngoài nhóm thử nghiệm. Lấy ControlGroup từ systemd, không tự đoán đường dẫn.
- Mỗi kết quả ghi commit SHA, môi trường, tham số và mã lần chạy; không sửa số để khớp lý thuyết.
- Không đưa .venv, cache, token, VM, video lớn vào repo; không bỏ qua toàn bộ *.log vì log nhỏ là bằng chứng.

## 7. Cấu hình repo khi tạo trên GitHub
- Đề xuất tên `btl-hdh-cgroups-v2`, visibility Private, nhánh mặc định main.
- Mời thành viên sau khi xác minh đúng username; chưa dùng tên thật làm GitHub handle.
- Nếu gói tài khoản hỗ trợ bảo vệ main: yêu cầu PR, ít nhất 1 approval, giải quyết conversation, bật kiểm tra `syntax`, tắt force push/xóa nhánh; bật yêu cầu nhánh cập nhật nếu phù hợp.
- Bật kiểm tra bắt buộc sau khi workflow chạy lần đầu để chọn đúng tên check. Không ghi rằng đã bật nếu chưa kiểm tra Settings.
- Khả năng bảo vệ private repo phụ thuộc gói GitHub. Nếu không hỗ trợ, áp dụng quy trình review thủ công; không tự đổi repo thành public. CODEOWNERS cũng không tự chặn sửa hoặc merge.
- Chưa có username của 4 thành viên nên chưa tạo CODEOWNERS với tài khoản giả. Bổ sung sau khi xác minh.

## Tham khảo
https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches
https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/addressing-merge-conflicts
