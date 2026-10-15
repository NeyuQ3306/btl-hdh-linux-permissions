## Mục tiêu và Issue

Thêm bộ thu số liệu tuần 1 cho phần Đại Vương: lấy đúng ControlGroup từ systemd,
thu CPU/RAM theo mốc trước/sau workload, xuất CSV v1 và giữ metadata/log gốc để
Việt và Phong kiểm tra. Repo trước thay đổi mới có khung và mô tả dữ liệu ngắn.

Chưa có Issue liên kết. Schema và giao thức runner đang là đề xuất; PR này cần
review kỹ thuật và xác nhận tích hợp, chưa đủ bằng chứng để nghiệm thu demo thật.

## Tệp thay đổi

- `docs/data-format.md`: header CPU/RAM, đơn vị, dữ liệu thiếu, delta và metadata.
- `tools/collect_metrics.py`: bộ thu ngoài cgroup, kiểm tra identity, xuất CSV,
  snapshot và xử lý mất unit/lỗi đọc/timeout.
- `tools/verify_metrics.py`, `tools/tests/`: kiểm tra không tạo tải và lưu bằng chứng.
- `tools/README.md`, `tools/HANDOFF.md`: hướng dẫn chạy, giao thức ready/finish,
  giới hạn và trọng tâm review.
- `tests/manual/`: checklist nghiệm thu và mẫu biên bản.
- `results/raw/dai-vuong/`, `results/summary/`: bằng chứng đã phân loại và bảng tổng hợp.

## Cách kiểm tra

- Môi trường / commit: VM VirtualBox (`oracle`), systemd `running`, cgroup2,
  Python 3.12.3, kernel `7.0.0-38-generic`. Bộ bằng chứng được chạy từ working
  tree có thay đổi trên HEAD `f3c8b012e5063de3f915ef3bdc1d0d266705883b`, có snapshot nguồn.
- Lệnh đã chạy:

  ```bash
  python3 tools/collect_metrics.py --help
  python3 -m unittest discover -s tools/tests -v
  python3 tools/verify_metrics.py
  git diff --cached --check -- docs tools tests/manual results/summary
  ```

- Kết quả: 22/22 unittest PASS; ca unit không tồn tại trên systemd thật PASS
  (exit 2, invalid, không ready, delta rỗng). Đã đối chiếu 488 SHA256 tệp bằng chứng.
- Đã sửa lỗi: thiếu giới hạn RAM ở mẫu cuối ghi `partial`, không coi là đổi
  giới hạn. Dữ liệu giả có nhãn `synthetic_fixture`, không dùng làm kết quả đo thật.
- Kiểm tra whitespace áp dụng cho nguồn/tài liệu/bảng tổng hợp. Một số log gốc
  và dòng ngữ cảnh trong `results/raw/` có khoảng trắng cuối dòng; giữ nguyên
  để bảo toàn bằng chứng và SHA256, nên kiểm tra toàn bộ raw sẽ báo các dòng đó.
- Log / dữ liệu: xem `tools/HANDOFF.md` và
  `results/summary/20261015T171013181606Z-dai-vuong-verification-toolchecks-r01.md`;
  CSV cùng tên có trạng thái từng ca và đường dẫn bằng chứng.

## Giới hạn còn lại và review

- Demo CPU/RAM thật còn BLOCKED vì thiếu workload và runner phối hợp mốc đo;
  chưa có bằng chứng throttling, OOM hoặc cleanup thật.
- Runner phải chờ ready trước công việc, ghi finish sau công việc và giữ cgroup
  đến khi bộ thu thoát. Bộ thu không tạo/dừng unit hoặc tự cleanup.
- Cần Quyền, Việt, Phong chốt schema/giao thức. Chưa ghi rằng nhóm đã xác nhận.
- Việt (`TongViet1701`): review CPU, work size, quota/period, delta và mốc thời gian.
- Phong (`nguyenthephongntp2709-sys`): review RAM/swap, OOM và vòng đời thu dữ liệu.

## Checklist

- [ ] Đã thống nhất schema và giao thức với các phần liên quan
- [x] Đã đối chiếu main trên GitHub: HEAD hiện tại trùng base f3c8b01; đã kiểm tra phần bị ảnh hưởng
- [x] Không thêm token, VM, video lớn hoặc ghi đè dữ liệu gốc
- [x] Kiểm tra công cụ và phân loại bằng chứng đã thực hiện
- [ ] Demo CPU/RAM thật đủ bằng chứng và cleanup
- [ ] Việt và Phong kiểm tra, xác nhận
