# Định dạng dữ liệu

Chủ trì: Đại Vương. Trạng thái: đề xuất, cần chốt ngày 2.

CPU: configuration, repeat, work_size, elapsed_seconds, usage_usec, nr_throttled, throttled_usec, commit_sha. Ghi rõ số tuyệt đối hay mức tăng.
RAM: timestamp, memory_current_bytes; lưu kèm memory.max, memory.events, log và trạng thái unit.
Metadata: người đo, thời điểm, môi trường, unit, cgroup path, tham số và commit SHA. Không dùng dữ liệu mẫu làm kết quả thật.
