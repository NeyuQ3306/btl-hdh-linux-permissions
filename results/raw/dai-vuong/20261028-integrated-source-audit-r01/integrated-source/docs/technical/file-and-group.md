# Quyền tệp và chia sẻ theo nhóm — Tuần 1

Người thực hiện: Văn Việt.

## 1. Owner, group và other

Mỗi tệp có chủ sở hữu (owner) và nhóm sở hữu (group).

Trong mô hình quyền Unix thông thường:
- Nếu user là chủ tệp, áp dụng quyền owner.
- Nếu không phải chủ nhưng thuộc nhóm của tệp, áp dụng quyền group.
- Các user còn lại áp dụng quyền other.

Các nhóm quyền không cộng dồn. Thành viên nhóm được xét theo
nhóm chính và các nhóm bổ sung của tiến trình đang thao tác.

## 2. Quyền r, w, x

| Quyền | Giá trị | Với tệp thường | Với thư mục |
| --- | --- | --- | --- |
| r | 4 | Đọc nội dung | Liệt kê tên bên trong |
| w | 2 | Sửa nội dung | Thay đổi mục bên trong, thường cần cả x |
| x | 1 | Cho phép thực thi | Đi qua và tra cứu tên bên trong |

Để truy cập một tệp theo đường dẫn, cần quyền x trên từng thư mục cha.
Quyền ghi tệp và quyền xóa tệp là hai vấn đề khác nhau:
xóa phụ thuộc quyền thư mục cha và các giới hạn như sticky bit.

## 3. Các mode sử dụng

| Mode | Owner | Group | Other | Mục đích |
| --- | --- | --- | --- | --- |
| 0600 | rw- | --- | --- | Chỉ Alice đọc và sửa secret.txt |
| 0640 | rw- | r-- | --- | Alice sửa; Bob cùng nhóm chỉ đọc |
| 0660 | rw- | rw- | --- | Alice và Bob cùng sửa report.txt |
| 0755 | rwx | r-x | r-x | Cho phép đi qua thư mục private |
| 2770 | rwx | rwx | --- | Thư mục nhóm có setgid |

Chữ số 2 ở đầu 2770 biểu diễn setgid.
Các chữ số quyền thường là tổng r=4, w=2 và x=1.

## 4. chmod, chown và chgrp

- chmod thay đổi mode của tệp hoặc thư mục.
- chown thay đổi chủ sở hữu; có thể đổi cả nhóm.
- chgrp thay đổi nhóm sở hữu.

Ví dụ đã dùng trong demo:
- chmod 0640 secret.txt: owner đọc/ghi, group chỉ đọc.
- chgrp hdperm_team secret.txt: đổi nhóm của tệp sang hdperm_team.
- install -o hdperm_alice -g hdperm_team -m 0660:
  tạo fixture có owner, group và mode xác định.

Không dùng chmod -R 777 để xử lý lỗi quyền.
Không hardcode UID/GID; sử dụng tên user/group của giao diện thống nhất.

## 5. Nhóm của phiên làm việc

Thay đổi thành viên nhóm không tự cập nhật mọi tiến trình đã chạy.
Với phiên đăng nhập thông thường, cần đăng nhập lại để nhận nhóm mới.

Demo dùng sudo -u USER -- COMMAND và kiểm tra id dưới đúng user
để xác nhận danh tính cùng các nhóm thực tế.
Tài khoản demo có shell nologin; không dùng su - USER.
Các tài khoản demo không được cấp quyền sudo.

## 6. Setgid và umask

Setgid trên project/ giúp tệp mới kế thừa nhóm hdperm_team.
Setgid không tự cấp quyền ghi cho nhóm.

Với tệp thường được tạo bằng chuyển hướng của shell trong demo,
mode yêu cầu ban đầu là 0666. Khi không có default ACL,
quyền được tính bằng phép loại bỏ các bit do umask che:

mode = 0666 & ~umask

| Umask | Mode quan sát | Group | Nhóm có quyền ghi |
| --- | --- | --- | --- |
| 0002 | 0664 | hdperm_team | Có |
| 0022 | 0644 | hdperm_team | Không |

Umask áp dụng khi tạo mới; không thay đổi mode của tệp đã tồn tại.
Ứng dụng có thể yêu cầu mode chặt hơn 0666 khi tạo tệp.

## 7. Giải thích các ca P/G

| Ca | Kết quả đã quan sát | Giải thích |
| --- | --- | --- |
| P01 | Alice đọc/ghi thành công | Alice là owner, có rw ở mode 0600 |
| P02 | Bob đọc/ghi bị từ chối; hash không đổi | Mode 0600 không cấp quyền cho Bob; thư mục cha vẫn đi qua được |
| P03 | Bob đọc thành công | Tệp 0640 thuộc hdperm_team; Bob thuộc nhóm |
| P04 | Bob ghi bị từ chối; hash không đổi | Quyền nhóm của 0640 chỉ có r |
| G01 | Bob đọc/ghi thành công | Report 0660 và project 2770 cho nhóm quyền cần thiết |
| G02 | Outside cd/đọc bị từ chối | Outside không thuộc team; project không cấp quyền other |
| G03 | Bob tạo tệp 0664 thuộc hdperm_team | Setgid giữ nhóm; umask 0002 cho phép group-write |

Permission denied đúng kỳ vọng là kết quả đạt của ca từ chối.
Cần đối chiếu exit code, danh tính, quyền và trạng thái tệp;
không kết luận chỉ từ thông báo lỗi.

## 8. Bằng chứng và bàn giao

Hướng dẫn:
- demos/private/manual.md
- demos/group-share/manual.md

Bằng chứng thực nghiệm:
- results/raw/van-viet/20261021-195700-environment-r01/
- results/raw/van-viet/20261021-200856-private-r01/
- results/raw/van-viet/20261021-202557-group-share-r01/

Verifier môi trường đã trả 0; ba tài khoản được kiểm tra không có sudo.
Verifier chỉ kiểm tra nền; kết quả P/G được ghi riêng trong log scenario.

Phạm vi hoàn thành thực nghiệm: P01–P04 và G01–G03.
Các ca D thuộc phần của Phong, không được kết luận từ các log này.
Chờ Minh Quyền review và Đại Vương đối chiếu bằng chứng.
