# Quy ước bằng chứng – Vương
`results/raw/<ten-khong-dau>/<YYYYMMDD-HHMMSS>-<scenario>-rNN/`
Mỗi lượt có metadata.txt (SHA, dirty status, OS/kernel/filesystem, user/group), terminal.log (lệnh/output/exit code), states.txt (stat/id trước/sau), result.csv.
Header CSV: `case_id,actor,action,expected,actual,exit_code,status,evidence_path`.
status là NOT_RUN, PASS hoặc FAIL; định dạng CSV phải quote trường có dấu phẩy/newline.
Dữ liệu minh họa ghi nhãn rõ, không tính như log chạy thật. Lượt lỗi vẫn lưu, không ghi đè.
Ảnh chụp chỉ bổ sung cho log. Gửi Vương đường dẫn commit/run-id; Vương tổng hợp results/summary/.

## Thu bằng chứng thủ công tuần 1

Làm theo [acceptance.md](../tests/manual/acceptance.md). Helper
`tests/manual/evidence.py` chỉ ghi từng lệnh do người kiểm thử chọn, không chạy cả suite
và không tự kết luận PASS/FAIL. `fixtures.py` chỉ chuẩn bị fixture kiểm thử trong sandbox
W1-Q đã có marker, không thay setup/reset hoặc manual của chủ scenario.

- `init` tạo lượt mới dưới `results/raw/dai-vuong/`, khởi tạo đủ 11 ca `NOT_RUN`;
  metadata ghi SHA, dirty status, OS/kernel/filesystem, user/group, loại VM và hash
  tài liệu/helper. Commit phiên bản cần nghiệm thu trước khi chạy; dirty status phải được
  giải thích nếu lượt chẩn đoán có sửa chưa commit.
- `run` ghi argv, danh tính trong tiến trình mới, stdout/stderr, exit code vào
  `terminal.log` và `commands/<label>.json`. Nhãn được giữ độc nhất, không ghi đè.
- `prepare` và `state` cũng ghi vào `states.txt`: UID/GID, mode, inode/link count,
  tồn tại/nội dung/SHA-256 của các tệp fixture cố định qua `fstat`, không đi theo symlink.
  Trước/sau thao tác phải chụp trạng thái; D04 cần thêm snapshot sau tạo, trước xóa.
- `result CASE_ID PASS|FAIL 'actual'` là kết luận **thủ công** sau đối chiếu đủ ca.
  Không đủ thao tác, thiếu snapshot hoặc lỗi chuẩn bị/identity thì không được ghi PASS.
  Helper không tự xác minh nội dung actual; người kiểm thử chịu trách nhiệm đối chiếu.
- Với ca nhiều thao tác, `exit_code` lưu `nhãn=rc;nhãn=rc` để không mất các lần denial.
  `evidence_path` trỏ tới terminal.log của run; commands JSON và states đối chiếu cùng nhãn.
- Ca chưa có thao tác user giữ `NOT_RUN`, actual/exit_code/evidence_path để trống.
  Ca đã thử nhưng lỗi môi trường ghi `FAIL`, actual bắt đầu `environment:`;
  sai hành vi ghi `FAIL`, actual bắt đầu `behavior:`. Giữ log lỗi, lượt sửa dùng run mới.

Mẫu chưa chạy nằm ở `tests/manual/templates/week1-result.csv`; không sao chép mẫu thành
bằng chứng PASS. Kiểm tra helper bằng `test_helpers.py` dùng thư mục tạm và lệnh giả lập,
không phải bằng chứng VM cho P/G/D và không cập nhật bảng nghiệm thu.
