# Ma trận W2-W — 11 ca

Nguồn tiêu chí: tests/manual/acceptance.md và bàn giao W2-V tại PR22 93c0865. Root chỉ chuẩn bị; thao tác quyền dùng actor trong tiến trình mới.

| ID | Actor | Trạng thái đầu | Đối chiếu bắt buộc | Adapter |
|---|---|---|---|---|
| P01 | hdperm_alice | private0755; empty secret.txt Alice:Alice-primary0600 | Fresh Alice read0 empty; write0 exact SECRET bytes; same inode/device/owner/group/mode, final content/hash checked | viet-json-events-v1@93c0865 |
| P02 | hdperm_bob | Same0600 baseline; fresh Bob UID differs Alice; parent traversal allowed | Alice read0 control; Bob read/write EACCES13 rc1; no missing path; original content/hash/inode unchanged | viet-json-events-v1@93c0865 |
| P03 | hdperm_bob | secret.txt Alice:team0640; Bob supplementary team; private0755 | Bob read0 and content correct; file/group/mode and traversal unchanged | viet-json-events-v1@93c0865 |
| P04 | hdperm_bob | Same0640 baseline; Bob read control succeeds | Bob read0 control correct content; Bob write EACCES13 rc1; content/hash/inode unchanged | viet-json-events-v1@93c0865 |
| G01 | hdperm_bob | project root:team2770; report Alice:team0660; Bob in team | Bob read0/write0; actual intended content change; uid/gid/groups and directory mode checked | viet-json-events-v1@93c0865 |
| G02 | hdperm_outside | Same project2770; Outside not in team; Bob report-read control succeeds | Bob report-read0 correct content; Outside list/enter/read EACCES13 rc1; report and directory unchanged | viet-json-events-v1@93c0865 |
| G03 | hdperm_bob | project2770; target absent; ordinary create0666 with umask0002; repeat counterexample umask0022 | Bob creates0 with umask0002: uidBob/gidteam/mode0664; umask0022 counterexample0644 proves setgid does not grant write; preserve separate snapshots | viet-json-events-v1@93c0865 |
| D01 | hdperm_bob | readme Alice0644; shared0770; traversal0760 then0770; fresh Bob in team | read EACCES13 rc1 then read0 content correct; snapshot without-x0760 and with-x0770; readme metadata/content identical | phong-json-events-v1 |
| D02 | hdperm_bob | shared0770; Alice0644 known content; Bob not owner | unlink0; before ownerAlice mode0644 and shared0770; after Alice absent | phong-json-events-v1 |
| D03 | hdperm_bob | Recreate Alice0644; shared1770; rename target absent; protected_regular2 recorded | unlink/rename EPERM1; write0644 EACCES13; write0664 groupteam succeeds; unlink still EPERM1; sticky throughout; restore original Alice uid/gid/mode/hash/inode | phong-json-events-v1 |
| D04 | hdperm_bob | shared1770; Bob names absent; restored Alice0644 original content | create/rename/delete0; fresh Bob matches owner after create and before delete; rename keeps metadata/inode/content; both names absent; Alice unchanged | phong-json-events-v1 |

P01 theo CLI bàn giao: tệp rỗng 0600, primary group Alice, đọc rỗng rồi ghi đúng nội dung; không giả định append hoặc group team trước P03. P04 dùng Bob đọc đối chứng; G02 dùng Bob đọc report đối chứng, Outside phải bị từ chối cả list/enter/read. Đây là cập nhật tiêu chí kiểm thử của Vương theo hợp đồng thực tế, không đổi scenario.

D04 bắt buộc snapshot trước xóa. Denial phải đúng errno/UID/GID/groups và trạng thái, không chỉ chuỗi Permission denied. G03 đối chiếu umask0002/0022, owner Bob và group team, snapshot sau lần tạo thứ nhất. Lượt P/G mới thu thêm account/team/manifest và owner/group/mode thư mục trước/sau; giữ nguyên fixture D.
