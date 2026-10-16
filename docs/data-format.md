# Đề xuất định dạng dữ liệu CSV v1

Chủ trì: Đại Vương. Trạng thái: **đề xuất để nhóm xác nhận**, chưa chốt và chưa có kết quả đo thật.
Phiên bản schema: `1`.

## 1. Quy ước chung

- CSV dùng UTF-8 không BOM, xuống dòng LF, dấu phẩy phân cách, dòng đầu là header. Giữ đúng tên và thứ tự cột dưới đây, kể cả khi thiếu dữ liệu.
- Chuỗi chứa dấu phẩy, dấu nháy kép hoặc xuống dòng phải được bao bằng nháy kép; nháy kép bên trong ghi thành `""`. Dùng thư viện CSV để đọc/ghi.
- Số dùng dấu chấm thập phân, không phân cách hàng nghìn và không kèm đơn vị trong ô. Cột hậu tố `_bytes` dùng byte, `_usec` dùng microsecond, `_seconds` dùng giây. `1 MiB = 1048576 bytes`.
- Thời gian lịch dùng UTC dạng `YYYY-MM-DDTHH:MM:SS.ffffffZ`. Khoảng thời gian đo bằng đồng hồ monotonic, không trừ hai thời gian lịch.
- Dữ liệu thiếu ghi ô rỗng, JSON ghi `null`; không thay bằng `0`, `-1`, `NaN` hay chuỗi `N/A`. `0` chỉ dùng khi thực sự đo được bằng 0. Giá trị `max` nghĩa là không đặt giới hạn tại cgroup đó, không phải dữ liệu thiếu.
- Thiếu trường định danh bắt buộc hoặc không xác minh được cgroup thì đánh dấu lần chạy không hợp lệ. Giữ log lỗi; không bịa giá trị để tạo hàng CSV hợp lệ.
- Các tên cột `usage_usec`, `nr_throttled`, `throttled_usec` trong đề xuất ban đầu được đổi thành hậu tố `_delta` ở bảng CPU để tránh nhầm với bộ đếm tích lũy.

## 2. Mã lần chạy và bố trí tệp

Một `run_id` ứng với một lần chạy một workload với một cấu hình và một số lần lặp.

```text
<YYYYMMDDTHHMMSSffffffZ>-<nguoi-do>-<workload>-<configuration>-r<NN>
```

Ví dụ minh họa tên: `20261015T030000000000Z-dai-vuong-cpu-quota50-r01`.
Các thành phần tên chỉ dùng chữ thường không dấu, chữ số và dấu gạch ngang, riêng thời điểm theo mẫu trên.
`repeat` là số nguyên bắt đầu từ 1 trong từng cấu hình; `r01` tương ứng `repeat=1`.
Nếu trùng thư mục, tạo mã mới; không ghi đè hoặc nối lần chạy khác vào thư mục cũ.

```text
results/raw/<nguoi-do>/<run_id>/
  metadata.json
  cpu.csv                 # chỉ với workload CPU: một hàng kết quả
  memory.csv              # chỉ với workload RAM: nhiều hàng lấy mẫu
  snapshots/              # nội dung cgroup gốc trước/sau và giới hạn
  workload.stdout.log
  workload.stderr.log
  collector.log           # thời điểm, đường dẫn, lỗi đọc/thiếu dữ liệu
  unit-status.txt         # thuộc tính systemd và trạng thái kết thúc
```

Lưu nguyên nội dung tệp đã đọc trong `snapshots/`, tên có thứ tự lấy mẫu hoặc nhãn `start`/`end`; ghi đường dẫn và thời điểm đọc trong `collector.log`.
Không sửa log gốc sau khi bàn giao. Dữ liệu dẫn xuất đặt ở `results/summary/`, phải giữ `run_id` để truy ngược nguồn.
Dữ liệu minh họa để ở nơi riêng, gắn nhãn rõ; không đưa vào tập kết quả thật.

## 3. Metadata bắt buộc

`metadata.json` là một JSON object. Các khóa sau luôn phải có; khóa chưa thu được dùng `null` cùng lý do trong `collector.log`.
`schema_version`, `run_id`, `operator`, `workload`, `configuration`, `repeat`, `commit_sha` phải có giá trị trước khi chạy.
Các trường còn lại phải đủ khi kết thúc để coi lần chạy là đầy đủ bằng chứng.

| Khóa | Kiểu / ý nghĩa |
|---|---|
| `schema_version` | Số nguyên `1`. |
| `run_id`, `operator` | Chuỗi mã lần chạy và tên người đo không dấu, ví dụ `dai-vuong`. |
| `workload` | `cpu` hoặc `memory`. |
| `configuration`, `repeat` | Nhãn cấu hình và số nguyên lần lặp, trùng với CSV. |
| `commit_sha` | SHA đầy đủ của `git rev-parse HEAD` tại lúc bắt đầu, không dùng SHA rút gọn. |
| `git_dirty` | Boolean: có thay đổi đã theo dõi hoặc tệp chưa theo dõi trước khi tạo output. Nếu `true`, ghi lại diff và các tệp nguồn mới liên quan; SHA một mình không đủ tái lập. |
| `started_at`, `finished_at` | Thời điểm bắt đầu và kết thúc lần chạy, UTC theo mục 1. |
| `environment` | Object chứa `os_release`, `kernel_release`, `systemd_version`, `python_version` (chuỗi); `vcpu_count`, `memory_total_bytes` (số nguyên); `virtualization` (chuỗi); `cgroup_fs_type` (phải là `cgroup2fs`); `controllers` (mảng tên controller). Ghi thông số thực tế, không sao chép cấu hình dự kiến. |
| `unit`, `systemd_scope` | Tên đầy đủ có hậu tố `.service`/`.scope`; phạm vi manager `system` hoặc `user`. |
| `cgroup_mount`, `cgroup_path` | Điểm mount cgroup2 thực tế và giá trị `ControlGroup` từ systemd, ví dụ `/sys/fs/cgroup` và `/system.slice/<unit>`. Ghi sau khi unit được tạo. |
| `parameters` | Object chứa `argv` (mảng chuỗi lệnh workload), `workload_parameters` (object tham số thực tế), `systemd_properties` (object thuộc tính yêu cầu), `timeout_seconds` (số dương), `sample_interval_seconds` (số dương, đề xuất `0.1` cho RAM). Không ghi bí mật vào tham số/log. |
| `observed_limits` | Object chứa `cpu_max` (chuỗi nguyên văn đã bỏ newline), `memory_max`, `memory_swap_max` (số byte hoặc chuỗi `max`). Ghi giới hạn đọc được; không chỉ ghi cấu hình yêu cầu. |
| `outcome` | Object chứa `run_status` (`completed`, `timeout`, `failed`, `interrupted`), `data_status` (`complete`, `partial`, `invalid`), `systemd_result`, `exec_main_code`, `exec_main_status`, `cleanup_status` (`completed`, `failed`, `not_attempted`). Các thuộc tính systemd lưu giá trị đọc được; không coi status của signal là exit code thông thường. |

`completed` chỉ nói runner đã đi hết quy trình; kết luận workload thành công hoặc bị OOM phải dựa thêm vào trạng thái unit và bằng chứng tương ứng.

## 4. CSV CPU: `cpu.csv`

Header cố định:

```csv
schema_version,run_id,configuration,repeat,work_size,elapsed_seconds,usage_usec_delta,nr_throttled_delta,throttled_usec_delta,commit_sha,data_status
```

| Cột | Kiểu, đơn vị và nguồn |
|---|---|
| `schema_version`, `run_id`, `configuration`, `repeat`, `commit_sha` | Như metadata; không được rỗng. Nhãn đề xuất: `baseline`, `quota50`, `quota25`. |
| `work_size` | Số nguyên dương: số đơn vị công việc cố định. Việt cần chốt ý nghĩa cụ thể; giữ cùng giá trị và cùng thuật toán giữa các cấu hình so sánh. |
| `elapsed_seconds` | Số thực không âm, thời gian workload tự đo bằng monotonic từ trước đến sau phần công việc cố định. Thiếu mốc kết thúc thì để rỗng, không lấy thời gian runner thay thế. |
| `usage_usec_delta` | Số nguyên không âm, mức tăng của `usage_usec` trong `cpu.stat`, đơn vị microsecond CPU. |
| `nr_throttled_delta` | Số nguyên không âm, mức tăng của `nr_throttled` trong `cpu.stat`, đơn vị lần. |
| `throttled_usec_delta` | Số nguyên không âm, mức tăng của `throttled_usec` trong `cpu.stat`, đơn vị microsecond. |
| `data_status` | `complete`, `partial` hoặc `invalid`, nhất quán với metadata. |

### Cách ghi bộ đếm CPU

1. Đọc và lưu `cpu.stat` lúc đầu, trước khi phần công việc cố định bắt đầu; đọc lần cuối sau phần công việc và trước khi cgroup mất. Hai mốc cần được runner/workload phối hợp, không lấy mẫu đầu sau khi workload đã chạy rồi coi là đầy đủ.
2. Với từng khóa: `delta = end - start`. CSV chỉ ghi delta; snapshot giữ số tích lũy gốc. Không mặc định bộ đếm lúc đầu bằng 0.
3. Chỉ trừ số của cùng một cgroup trong cùng vòng đời unit. Unit khởi động lại hoặc cgroup bị tạo lại làm lần đo không hợp lệ; không ghép hai vòng đời.
4. Thiếu khóa hoặc thiếu một mốc thì để rỗng delta tương ứng, ghi lý do và đặt `data_status=partial`. Delta âm là dữ liệu không hợp lệ (`invalid`), không ép về 0.
5. Khoảng đo bộ đếm có thể bao gồm khởi động/kết thúc tiến trình trong cgroup; `elapsed_seconds` chỉ đo phần công việc. Không dùng hai đại lượng như cùng một khoảng đo nếu chưa đồng bộ mốc.

Lưu thêm `cpu.max` thực tế. Trong v1, `quota50` đề xuất nghĩa là quota/period = `0.5` của **một CPU**, `quota25` là `0.25`; không nhân theo số vCPU của VM. `baseline` không đặt quota tại unit, nhưng vẫn phải ghi nhận giới hạn của cgroup cha nếu có. Không suy luận giới hạn chỉ từ nhãn cấu hình.

## 5. CSV RAM: `memory.csv`

Header cố định:

```csv
schema_version,run_id,configuration,repeat,sample_index,timestamp,elapsed_seconds,memory_current_bytes,memory_max_bytes,memory_swap_max_bytes,oom_delta,oom_kill_delta,commit_sha,data_status
```

| Cột | Kiểu, đơn vị và nguồn |
|---|---|
| `schema_version`, `run_id`, `configuration`, `repeat`, `commit_sha` | Như metadata, không được rỗng. Nhãn đề xuất: `baseline`, `mem200m-noswap`. |
| `sample_index` | Số nguyên từ `0`, tăng từng lần lấy mẫu, không lặp trong một run. |
| `timestamp` | UTC tại lúc bắt đầu lấy mẫu, theo mục 1. |
| `elapsed_seconds` | Số giây monotonic tính từ lúc bắt đầu lấy mẫu đầu tiên, không phải thời gian hoàn thành workload RAM. |
| `memory_current_bytes` | Số nguyên không âm đọc từ `memory.current`; phản ánh bộ nhớ cgroup, không đồng nhất với số byte workload yêu cầu cấp phát. |
| `memory_max_bytes` | Số byte nguyên không âm hoặc chuỗi `max`, đọc từ `memory.max`. |
| `memory_swap_max_bytes` | Số byte nguyên không âm hoặc chuỗi `max`, đọc từ `memory.swap.max`; `0` là giới hạn swap bằng 0. |
| `oom_delta`, `oom_kill_delta` | Số nguyên không âm: bộ đếm `oom`, `oom_kill` trong `memory.events` ở mẫu hiện tại trừ mẫu đầu. Đây là mức tăng từ đầu run, không phải so với mẫu liền trước. |
| `data_status` | Tình trạng riêng của hàng mẫu: `complete`, `partial`, `invalid`. Metadata ghi tình trạng chung của cả run. |

Lưu `memory.events` nguyên bản ở mốc đầu và cuối, cùng `memory.max`, `memory.swap.max`; đọc mốc đầu trước khi workload cấp phát. Mẫu đầu có delta bằng 0 chỉ khi đã đọc được bộ đếm. Thiếu mốc hoặc delta âm xử lý như CPU. Ghi thời điểm đọc từng tệp vì một hàng mẫu không phải snapshot nguyên tử.

`oom_delta > 0` cho biết có sự kiện OOM trong phạm vi thống kê; chưa đủ kết luận có tiến trình bị kill. Kết luận bị OOM kill cần `oom_kill_delta > 0`, đối chiếu trạng thái unit và log. Dùng `memory.events` nhất quán, không trộn với `memory.events.local`; ghi nhận nếu có cgroup con hoặc mount option ảnh hưởng phạm vi thống kê.

Thông số đề xuất tuần 1: workload cấp phát/chạm/giữ khoảng `400 MiB`; cấu hình giới hạn yêu cầu `MemoryMax=200M`, `MemorySwapMax=0`. CSV ghi **số byte thực đọc được** thay vì chuỗi `200M`. Chu kỳ `0.1` giây là mục tiêu lấy mẫu, không bảo đảm bắt được đỉnh bộ nhớ hoặc mẫu sau OOM.

## 6. Vòng đời thu thập và dữ liệu thiếu

- Bộ thu chạy ngoài cgroup thử nghiệm, không nằm trong cây con bị giới hạn. Lấy `ControlGroup` từ đúng systemd manager, xác minh membership của workload và lưu bằng chứng; không dựng đường dẫn từ tên unit.
- Nếu `ControlGroup` rỗng, trỏ tới gốc hoặc không xác minh được workload, dừng thu thử nghiệm đó, ghi `invalid`; không đọc cgroup gốc thay thế.
- Runner cần giữ unit/cgroup đủ lâu để thu mốc đầu và cuối. Chỉ cleanup sau khi đã lưu số liệu, trạng thái unit và log. Cách giữ và đồng bộ này cần Quyền, Việt, Phong xác nhận trong giao diện tích hợp.
- Nếu cgroup biến mất hoặc bị từ chối quyền đọc, giữ mẫu đã có, ghi lỗi và đánh dấu `partial`; không tự dùng mẫu gần nhất làm mốc cuối, không suy luận OOM từ việc unit biến mất.
- Run có dữ liệu thiếu vẫn được lưu để điều tra; chỉ đưa run đủ bằng chứng vào so sánh CPU/RAM. Nếu workload lỗi, timeout hoặc bị gián đoạn, không dùng `elapsed_seconds` như thời gian hoàn thành thành công.
- Thay đổi schema sau khi chốt phải cập nhật bên ghi/bên đọc trong cùng đợt và có sự đồng ý của chủ các phần liên quan. Không thêm/đổi cột âm thầm dưới cùng phiên bản.

## 7. Những điểm cần xác nhận trước khi chốt

Các ô dưới đây đang chờ xác nhận; tài liệu này không thay cho sự đồng ý của thành viên.

| Người xác nhận | Nội dung cần chốt |
|---|---|
| Minh Quyền | [ ] Quy tắc unit và manager; truyền `run_id`, thư mục output và metadata; timeout; cách giữ cgroup, đồng bộ mốc trước/sau và cleanup trong `docs/interface.md`. |
| Văn Việt | [ ] Định nghĩa/giá trị `work_size`, thuật toán và đầu ra thời gian monotonic; ý nghĩa quota50/quota25; quota/period thực tế; tên cột và delta CPU; mốc đọc trước/sau workload. |
| Thế Phong | [ ] Tham số cấp phát/chạm/giữ; đơn vị bộ nhớ; baseline và giới hạn `200M`/swap `0`; chu kỳ lấy mẫu; cách giữ và thu bằng chứng OOM trước khi cgroup mất. |
| Quyền, Việt và Phong | [ ] Header CSV v1, tên cấu hình, ô rỗng, quy tắc `max`, metadata và `data_status`; cách runner/workload cung cấp các giá trị bắt buộc. |
| Việt và Phong (review) | [ ] Xác nhận bộ thu tương thích cả hai workload và mẫu dữ liệu thật có thể truy ngược bằng `run_id`, commit SHA, unit/cgroup và log gốc. |

Sau khi thống nhất, ghi ngày chốt và liên kết Issue/PR xác nhận tại đây; hiện **chưa có xác nhận**.

## Tham khảo kỹ thuật

Đối chiếu ý nghĩa tệp và bộ đếm với [tài liệu cgroup v2 của Linux kernel](https://docs.kernel.org/admin-guide/cgroup-v2.html), các phần CPU và Memory. Việc hỗ trợ trường cụ thể phải được kiểm tra trên kernel của VM thực tế.
