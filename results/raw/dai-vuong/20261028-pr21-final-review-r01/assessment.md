# Chốt review PR #21 — 28/10/2026

Kết luận: APPROVE head `75e1edc1b07f351da5b4b1f9321e107a29a28989`.
Review: https://github.com/NeyuQ3306/btl-hdh-linux-permissions/pull/21#pullrequestreview-5679137059
PR vẫn open/draft, chưa merge tại thời điểm kiểm tra trước review.

Review chốt W2-Q — trợ lý Vương, head 75e1edc1b07f351da5b4b1f9321e107a29a28989; đối chiếu delta từ 9fbf3f0636ac4bc8d5f984614e78568f09339a01.

APPROVE trong phạm vi W2-Q. Bằng chứng mới đã đáp ứng phần truy vết setup tạo mới còn thiếu ở review 5667745098; không còn lỗi chặn đã biết trong phạm vi đã kiểm tra.

Đã xác minh độc lập gói results/raw/minh-quyen/20261028-131444-498692-fresh-setup-r01/:
- Delta chỉ thêm 17 tệp bằng chứng, không đổi mã thực thi/test hoặc raw/checksum lịch sử. Tải base64 tại đúng head, tính lại 17/17 Git blob và 16/16 SHA256SUMS đều khớp; result.csv giữ CRLF.
- collector-source.py nguyên byte khớp collector Vương đã chuẩn bị và collector_sha256 trong metadata. Bảy tệp execution-source khớp SHA256/Git blob trong provenance, gói đã chuẩn bị và bảy tệp nguồn tại head hiện tại; nguồn ghim 9fbf3f0, mã giữ nguyên từ 05127aa.
- commands.json ghi id coordinator UID1000 và root UID0, Ubuntu24.04.5/kernel7.0.0-38-generic/VirtualBox, ext4 trước/sau. Sandbox absent và not-symlink đều exit0; đủ 8 getent passwd/group exit2, stdout trống trước setup.
- argv/cwd theo collector và bash -x wrapper nối đúng nguồn export; setup không --adopt-w1, setup/verify/state đều exit0. Manifest khớp accounts/team; base/private root:root 0755, project root:team 2770, shared root:team 0770; ba thư mục scenario trống. states.txt khớp snapshot, terminal.log tái tạo nguyên byte từ commands.json, CSV/metadata nhất quán.
- git rev-parse/status exit128 được giữ nguyên vì gói export nằm ngoài checkout; không gán dirty-state sạch hoặc dùng SHA checkout làm nguồn thực thi. Nguồn chạy được xác định bằng provenance và snapshot có hash.

Đây là đối chiếu bằng chứng lượt VM mới do Quyền cung cấp trên clone đã dọn riêng demo, không phải Ubuntu cài mới hoặc lượt VM mới của Vương; không sửa/gán lại bằng chứng r02. Giữ kết quả mount/ancestor, adopt/verify/helper actor thật, reset lặp và launcher shared-dir đã xác nhận tại 05127aa; hai thread P2 cũ đã resolve, mã không đổi nên không chạy lại bộ cũ.

Approve này cho phép tiếp tục bước tích hợp W2-Q, không xác nhận launcher private/group-share/all, 11 ca trên cùng nguồn tích hợp hoặc toàn bộ tuần 2. Các đường đó cần kiểm chứng ở bước tích hợp; không merge PR trong lượt review này. Phần mô tả PR cũ về #22/VM thứ hai cần được đồng bộ với bàn giao hiện tại khi chuẩn bị tích hợp, không dùng các dòng cũ làm kết quả nghiệm thu.

## Bản lưu đối chiếu

`download/` giữ nguyên byte 17 tệp tải từ head trên bằng GitHub Contents base64.
17/17 Git blob và 16/16 checksum đã được tính lại bằng Python.
Đối chiếu cục bộ chỉ đọc dữ liệu, không chạy setup/reset/sudo hoặc thay account/sandbox.
Không chạy lại các kiểm thử đã đạt vì delta không đổi mã thực thi.

