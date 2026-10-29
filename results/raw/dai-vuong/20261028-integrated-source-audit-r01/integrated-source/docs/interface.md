# Giao diện và môi trường thống nhất v1
Chủ phần: Minh Quyền. Việt, Phong, Vương cùng xác nhận trước khi code.

## Vùng demo
- VM Ubuntu 24.04 LTS; Bash/coreutils, sudo, id/getent và công cụ quản lý user/group.
- Gốc: `/srv/hdh-permissions-demo`, root sở hữu, mode 0755; không dùng thư mục chia sẻ Windows.
- User: `hdperm_alice`, `hdperm_bob`, `hdperm_outside`; tài khoản thí nghiệm khóa mật khẩu, không cấp sudo.
- Nhóm `hdperm_team`: Alice và Bob; Outside không thuộc nhóm.
- Dùng tên, không hardcode UID/GID. Mọi thư mục cha phải cho user thử nghiệm đi qua khi ca yêu cầu.

## Ba scenario
1. `private`: private/secret.txt, Alice sở hữu; cha có quyền đi qua để kiểm tra chính quyền tệp. Mode 0600: Alice đọc/sửa, Bob bị từ chối; đổi 0640 và group hdperm_team: Bob đọc, không sửa. Không chứa dữ liệu thật.
2. `group-share`: project/ root:hdperm_team mode 2770; report.txt Alice:hdperm_team 0660. Alice/Bob đọc, sửa và tạo tệp; Outside bị chặn. Setgid giữ group cho tệp mới; tạo với umask 0002 để có group-write, vì setgid không tự cấp quyền ghi.
3. `shared-dir`: shared/ root:hdperm_team. Bắt đầu 0770 không sticky; Bob xóa được tệp 0644 của Alice. Tạo lại cùng dữ liệu rồi đặt 1770: Bob không xóa/đổi tên tệp Alice, vẫn tạo/xóa tệp của mình. Root/chủ thư mục là ngoại lệ; sticky không cấm sửa nội dung nếu mode tệp cho ghi. Phong thêm ca thiếu x của thư mục để minh họa traversal.

## CLI tuần 2 (W2-Q có bản chờ review; scenario/test runner còn phụ thuộc bàn giao)
- `sudo bash scripts/setup.sh`: kiểm tra va chạm tài khoản/đường dẫn, tạo sandbox và manifest an toàn.
- `sudo bash scripts/reset.sh`: đưa fixture đã nhận diện về trạng thái vắng và khôi phục mode nền; scenario tự tạo fixture, không xóa log hoặc tài khoản.
- `bash scripts/run_demo.sh private|group-share|shared-dir|all`: điều phối quyền chuẩn bị riêng, thao tác kiểm chứng dưới user thường.
- `bash tests/automated/run_all.sh`: trả 0 khi tất cả kỳ vọng đúng, khác 0 nếu lỗi; ghi rõ failed case.
Scenario script của Việt/Phong nhận môi trường theo giao diện; không tự tạo/xóa user, không tự đổi nhóm.
Quyền duy trì helper chuyển user; Vương thống nhất capture exit code và log với các chủ scenario.

## Bổ sung triển khai W1-Q ngày 19/10/2026
- private/ nền: root:root 0755. Việt tạo secret.txt theo scenario.
- project/ nền: root:hdperm_team 2770; shared/ nền: root:hdperm_team 0770.
- User dùng private primary group cùng tên; Alice/Bob có supplementary group hdperm_team.
- Shell /usr/sbin/nologin, không tạo home; thao tác qua sudo -u USER -- COMMAND.
- Manifest thủ công: .hdperm-manifest, root:root 0600; header manual-v1, dòng group và ba dòng user với UID/GID, cuối là complete. Không source manifest như shell.
- Hướng dẫn: [setup tuần 1](../scripts/common/week1-setup.md). Đã có VM evidence ngày 19/10 trong results/raw/minh-quyen/20261019-194935-environment-r01/; Vương đã review W1-Q, Việt/Phong đã có log dùng cùng giao diện và Vương có bộ kiểm thử 11 ca tại PR #13; không thay đổi hợp đồng các ca P/G/D.

## Bàn giao W2-Q ngày 25/10/2026 — chờ các bên xác nhận

Giữ nguyên hợp đồng W1 và manifest manual-v1. Có bằng chứng VM setup mới trên clone, adopt/helper/reset lặp và launcher shared-dir; chờ Vương kết luận W2-Q và kiểm thử tích hợp đủ ba scenario.
Chi tiết bắt buộc về reset fixture về trạng thái vắng, catalog nội dung, khóa gốc/shared, sudo/errno và thứ tự bàn giao: [thứ tự công việc tuần 2](plan/thu-tu-cong-viec-tuan-2.md).
Scenario không gọi reset.sh lồng trong launcher đang giữ khóa. Phong/Vương xác nhận adapter trước tích hợp #20; Việt báo danh sách fixture mới trước khi mở rộng reset.
