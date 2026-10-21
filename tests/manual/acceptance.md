# Ma trận nghiệm thu – Vương
Chưa có kết quả chạy đề tài mới. Tất cả ca bắt đầu NOT RUN.
| ID | Thao tác / trạng thái | Kỳ vọng |
|---|---|---|
| P01 | Alice đọc và ghi secret.txt 0600 của Alice | Được |
| P02 | Bob đọc/ghi secret.txt 0600, thư mục cha đi qua được | Bị từ chối, nội dung không đổi |
| P03 | Bob đọc secret.txt 0640, group hdperm_team | Được |
| P04 | Bob ghi cùng tệp 0640 | Bị từ chối |
| G01 | Bob đọc/sửa report.txt 0660 trong project 2770 | Được |
| G02 | Outside truy cập project/ | Bị từ chối |
| G03 | Bob tạo tệp trong project với umask 0002 | Group hdperm_team, mode 0664 với tạo tệp thông thường |
| D01 | User thiếu x thư mục, thử đọc tệp đã biết tên bên trong | Bị từ chối; cấp lại x thì đọc được nếu mode tệp cho phép |
| D02 | Bob xóa tệp 0644 của Alice ở shared 0770 | Được; tệp biến mất |
| D03 | Tạo lại fixture, shared 1770; Bob xóa/đổi tên tệp Alice | Bị từ chối; tệp vẫn ở tên cũ |
| D04 | Bob tạo rồi xóa tệp của Bob ở shared 1770 | Được |

Mỗi ca ghi id, stat trước/sau, lệnh, stdout/stderr, exit code và trạng thái tệp.
Đảm bảo denial không do sai đường dẫn, thiếu tệp hoặc chạy sai user. Reset giữa những ca phá fixture.
Tuần 2 bổ sung setup/reset lặp hai lần, tài khoản trùng tên, đường dẫn symlink và chạy máy thứ hai.
Tuần 3 tổng duyệt 3 lượt có thời gian và version.
