# Quy ước bằng chứng – Vương
`results/raw/<ten-khong-dau>/<YYYYMMDD-HHMMSS>-<scenario>-rNN/`
Mỗi lượt có metadata.txt (SHA, dirty status, OS/kernel/filesystem, user/group), terminal.log (lệnh/output/exit code), states.txt (stat/id trước/sau), result.csv.
Header CSV: `case_id,actor,action,expected,actual,exit_code,status,evidence_path`.
status là NOT_RUN, PASS hoặc FAIL; định dạng CSV phải quote trường có dấu phẩy/newline.
Dữ liệu minh họa ghi nhãn rõ, không tính như log chạy thật. Lượt lỗi vẫn lưu, không ghi đè.
Ảnh chụp chỉ bổ sung cho log. Gửi Vương đường dẫn commit/run-id; Vương tổng hợp results/summary/.
