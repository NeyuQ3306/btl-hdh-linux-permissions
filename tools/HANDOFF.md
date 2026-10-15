# Bàn giao tuần 1 — Đại Vương

Nhánh: `feat/vuong-week1-metrics`; đích PR: `main`.
Người review: Việt (`TongViet1701`) và Phong (`nguyenthephongntp2709-sys`).

## Nội dung bàn giao

| Nội dung | Tài liệu / công cụ |
|---|---|
| Đề xuất CSV v1, metadata, đơn vị, dữ liệu thiếu và delta | [docs/data-format.md](../docs/data-format.md) |
| Bộ thu từ unit systemd, xuất CSV và bằng chứng gốc | [collect_metrics.py](collect_metrics.py) |
| Cách chạy, run spec, giao thức ready/finish | [README.md](README.md) |
| Checklist CPU, RAM/OOM, dữ liệu và cleanup | [tests/manual/README.md](../tests/manual/README.md) |
| Mẫu ghi biên bản từng run | [tests/manual/RUN_REPORT.md](../tests/manual/RUN_REPORT.md) |
| Kiểm tra công cụ và lưu bằng chứng | [verify_metrics.py](verify_metrics.py), [tests/](tests/) |
| Kết quả đã thực thi | [Báo cáo kiểm tra](../results/summary/20261015T171013181606Z-dai-vuong-verification-toolchecks-r01.md) |

## Người nhận bắt đầu từ đâu

Từ thư mục gốc repo, dùng Python 3.10+; không cần cài thư viện ngoài:

```bash
python3 tools/collect_metrics.py --help
python3 -m unittest discover -s tools/tests -v
```

Để kiểm tra systemd thật và lưu một bộ bằng chứng mới trên VM:

```bash
python3 tools/verify_metrics.py
```

Chạy từ terminal VM ngoài sandbox nếu sandbox không truy cập được systemd.
Lệnh trên chỉ truy vấn hệ thống, kiểm tra unit không tồn tại và chạy test;
không khởi chạy demo CPU/RAM. Đọc bảng tổng hợp kể cả khi mã thoát là 0 vì ca
demo còn có thể `BLOCKED`.

Để thu demo thật sau khi runner được triển khai, runner tạo unit/wrapper chờ,
khởi chạy bộ thu bên ngoài cgroup, chờ `ready.json` rồi mới chạy công việc.
Sau công việc, runner ghi log và `finish.json`, giữ cgroup đến khi bộ thu thoát,
rồi cleanup và ghi bằng chứng riêng. Xem ví dụ lệnh và JSON trong README của
tools; tên workload trong ví dụ chưa phải tệp đã được triển khai.

## Kết quả đã kiểm tra

- 22/22 unittest PASS: dữ liệu thiếu, lỗi quyền đọc, dữ liệu sai định dạng,
  lỗi bus, đơn vị/cgroup không hợp lệ, restart, timeout, chống ghi đè và đồng bộ
  ready/finish. Các bộ đếm trong test là dữ liệu giả.
- Trên systemd thật, ca unit không tồn tại PASS: bộ thu thoát 2, metadata
  `invalid`, không phát ready và không xuất delta CPU giả.
- Preflight ngoài sandbox xác nhận PID 1 là systemd, trạng thái `running`,
  ảo hóa `oracle` (VirtualBox), mount cgroup2 gốc đầy đủ. Python 3.12.3,
  kernel `7.0.0-38-generic`.
- 488 tệp bằng chứng đã đối chiếu SHA256. Nguồn chạy test có thay đổi chưa
  commit so với HEAD `f3c8b012e5063de3f915ef3bdc1d0d266705883b`; snapshot nguồn
  và diff đã lưu để tái lập, không sửa commit SHA trong bằng chứng về sau.
- Đã sửa trường hợp thiếu `memory.max` ở mẫu cuối bị coi là đổi giới hạn:
  hiện ghi `partial`; chỉ giá trị đọc được thực sự thay đổi mới ghi `invalid`.

## Giới hạn còn lại và việc cần nhóm xác nhận

1. **Chưa nghiệm thu demo thật.** CPU baseline/quota50 và RAM baseline/OOM/
   cleanup đều `BLOCKED`: lúc kiểm tra chưa có `workloads/cpu/cpu_work.py`,
   workload RAM và `scripts/run_demo.sh`.
2. **CSV/giao thức chưa chốt.** Quyền xác nhận vòng đời unit, manager, output,
   timeout và cleanup; Việt xác nhận work size, mốc thời gian và quota; Phong
   xác nhận cấp phát/chạm/giữ, RAM/swap và bằng chứng OOM. Các mục chi tiết
   nằm cuối đề xuất CSV v1.
3. **Bộ thu không điều khiển unit.** Runner phải giữ wrapper/cgroup qua mốc
   đầu/cuối, kể cả khi workload OOM; bộ thu không tự tạo tải, sửa giới hạn hoặc
   cleanup. `unit-status.txt` có thể còn `active`; không dùng nó thay kết quả
   tiến trình workload hoặc bằng chứng cleanup của runner.
4. **Phạm vi môi trường.** Cần cùng namespace/cây cgroup với systemd và mount
   gốc đầy đủ. User manager phải dùng đúng tài khoản. Chu kỳ RAM là mục tiêu
   lấy mẫu, không bảo đảm bắt được đỉnh tuyệt đối.
5. **Phân biệt bằng chứng.** `synthetic_fixture` là dữ liệu giả cho kiểm thử;
   `real_negative_probe` là truy vấn lỗi thật nhưng không đo tải. Chưa có
   bằng chứng `real_demo`; không đưa hai nhóm trước vào bảng hiệu năng.

## Trọng tâm review

- Việt: tên/đơn vị cột CPU, delta từ hai mốc, thời gian monotonic, cùng lượng
  công việc và ý nghĩa quota50/quota25; tương thích đầu ra workload CPU.
- Phong: byte/MiB, giới hạn swap, `memory.events`, dữ liệu thiếu, snapshot sau
  OOM và giao thức giữ wrapper; khả năng thu đủ dữ liệu với workload RAM.
- Cả hai: chạy test, đọc log ca unit không tồn tại, rà CSV/metadata và checklist;
  ghi nhận điểm chưa thống nhất trên PR. Review code không thay nghiệm thu
  CPU/RAM thực tế. Chỉ đề nghị merge khi các điều kiện của CONTRIBUTING được đáp ứng.
