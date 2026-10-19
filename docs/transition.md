# Chuyển đề tài ngày 17/10/2026

Nhóm chốt đề tài “Quản lý quyền truy cập và chia sẻ dữ liệu trên Linux”, kế hoạch 3 tuần.
Tên mục tiêu từ 19/10/2026: btl-hdh-linux-permissions; thao tác đổi tên đang chờ chủ repo thực hiện. Xem docs/plan/repo-submission.md.

## Bảo toàn cgroups
- Bản main cũ: f3c8b012e5063de3f915ef3bdc1d0d266705883b.
- Nhánh dự phòng: archive/cgroups-integration-20261017 tại 16af1a8ad92125d9e693b6f62d813085de7d6861; chứa code tích hợp và log VM cũ.
- PR #2–#7 đã đóng ngày 19/10/2026 và thêm tiền tố [CŨ • cgroups]. Giữ các nhánh riêng, commit và log; không nhập chúng vào đề tài mới.
- Tài liệu cgroups đang ở main được chuyển vào archive/cgroups/main/ bằng đúng blob cũ.

| PR cũ | Nhánh | Commit giữ lại |
|---|---|---|
| #7 | feat/vuong-week1-metrics | f4ff8aba8beff952f3b3923ab1b45708e3e4dc9b |
| #6 | feat/phong-memory-baseline | 73b34f0707cd996bee24ab50a9659e221460f4a7 |
| #5 | feat/viet-week1-cpu | 97b051fe57df451d8be5ebd700250880c89d9afa |
| #4 | docs/khanh-report | bcdf89c00ff5eee24a2ff271f8fd0e14307fa86a |
| #3 | feat/quyen-week1-integration | 16af1a8ad92125d9e693b6f62d813085de7d6861 |
| #2 | docs/quyen-week1-interface | 708bde5cc4ed5bd1a96f82a58c082104422e0fa0 |

## Chuyển sang làm việc mới
Đợi PR chuyển đề tài được review và merge; commit hoặc cất riêng việc đang dở trước khi đổi nhánh.
Sau đó chạy git fetch origin, git switch main, git pull --ff-only origin main rồi tạo nhánh mới theo CONTRIBUTING.md.
Nếu cần xem bộ khung trước khi merge: checkout nhánh chore/linux-permissions-transition; không merge nhánh cgroups vào nhánh này.
Kết quả PASS của cgroups không được dùng làm bằng chứng cho đề tài mới.

