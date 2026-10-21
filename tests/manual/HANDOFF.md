# Bàn giao W1-W — Đại Vương

## Kết quả chuyển review

**11 PASS / 0 FAIL / 0 NOT_RUN** ở lượt hoàn chỉnh trên VM Vương ngày 21/10/2026,
bắt đầu 23:16:10 (+07:00). Đã đối chiếu actor, exit code, owner/group/mode,
nội dung/SHA-256 và trạng thái tệp trong transcript cùng 41 snapshot.

- [Bảng tuần 1](../../results/summary/week-1.md).
- [CSV kết quả](../../results/raw/dai-vuong/20261021-231610-manual-r01/result.csv).
- [Log lệnh](../../results/raw/dai-vuong/20261021-231610-manual-r01/terminal.log),
  [metadata](../../results/raw/dai-vuong/20261021-231610-manual-r01/metadata.txt),
  [states](../../results/raw/dai-vuong/20261021-231610-manual-r01/states.txt),
  [chi tiết đối chiếu](../../results/raw/dai-vuong/20261021-231610-manual-r01/review.json).
- [Lượt lỗi helper 23:11 đã giữ](../../results/raw/dai-vuong/20261021-231133-manual-r01/reviewer-notes.md):
  setup/verifier đạt nhưng dừng trước P01; 11 NOT_RUN. Đã sửa kiểm tra sudo policy
  và kiểm thử hồi quy, không ghi lỗi helper thành lỗi scenario của Việt/Phong.

## Phiên bản và giới hạn bằng chứng

| Nội dung | SHA thực sự tham chiếu lúc chạy |
|---|---|
| W1-Q/main | `2d91c396c0ab66223d7beb37845cacc458e89130` |
| Phong PR #11 | `79c33095b4e608f51cbd40ff6cab3d97b1606d2d` |
| Việt PR #12 | `4a56506272227d3475416d0d8248981f411f9657` |
| HEAD local | `4d916432bc58f948e1053be40fbcf0246cee3ebd`, **dirty** |

Bản đóng gói được đồng bộ với main trước khi bàn giao. Không ghi ngược SHA đóng gói
thành commit sạch đã chạy: metadata, replay.sh, execution-source và các hash vẫn giữ
đúng nguồn thực nghiệm. Snapshot nguồn bàn giao trong handoffs/ là bản sao chỉ để
truy vết; không sửa hoặc nhập thay các PR scenario đang chờ review.
PR #8/#9 đã merge, không còn phụ thuộc chặn từ #8. PR #11/#12 vẫn là nguồn ghim
cho kết quả; nếu hành vi/giao diện của chúng thay đổi phải kiểm tra lại ca bị ảnh hưởng.

## Người nhận và phần cần xác nhận

| Người nhận | Nội dung cần review/sử dụng | Còn thiếu |
|---|---|---|
| Việt | P01–P04, G01–G03; denial/hash, group kế thừa, umask 0002/0022; lệnh kiểm thử | Review và xác nhận phần kiểm thử, không chép PASS của lượt tự chạy thay kết quả Vương |
| Phong | D01–D04; fixture tồn tại trước xóa, khôi phục D03, tên/hash sau denial, stat owner Bob giữa D04 | Review và xác nhận phần kiểm thử |
| Khanh | Bảng tuần 1, CSV, OS/kernel/VM, log và snapshot đọc được để đưa báo cáo/slide | Chốt nguồn với reviewer; ghi đúng SHA/dirty-state và giới hạn đã nêu |
| Quyền | Phạm vi PR, main đã đồng bộ, bằng chứng và xác nhận reviewer | Chỉ merge sau review theo CONTRIBUTING; Codex không approve/merge thay |

PR để **draft** vì xác nhận của Việt/Phong chưa có. Không thiếu ca chạy trong lượt hoàn chỉnh;
chưa kết luận cả nhóm đã hoàn thành tuần 1 hoặc báo cáo/slide đã chốt.
Không gửi tin nhắn hay review GitHub thay người dùng.

## Kiểm tra gói bàn giao

- Kiểm thử helper và hồi quy sudo policy: 14 kiểm thử, không tạo user hoặc chạy scenario.
- Kiểm tra cú pháp Python/Bash trong phạm vi CI, liên kết nội bộ và phạm vi diff.
- Kiểm tra CSV/snapshot/hash nguồn; các SHA256SUMS được xác minh cho cả 3 run.
- Không cần chạy lại VM sau đồng bộ chỉ bổ sung phần main đã ghim và tài liệu bàn giao;
  không sửa hành vi đã chạy. Nếu sửa hành vi sau review thì phải kiểm tra lại.
- Thuộc tính Git trong thư mục bằng chứng/snapshot chỉ tắt chuẩn hóa newline tại đó,
  để CRLF trong CSV/log giữ đúng byte đã ghi và không làm sai checksum/blob SHA khi checkout.
