# Review #15 và kiểm chứng main mới — 24/10/2026

Kết luận: **tài liệu #15 đạt review; guard report.txt trên main dccdee4 đạt 4/4**.
Không merge PR, không chốt tuần 1, không gán 11 PASS lịch sử cho main mới.

## Nguồn

- Main: `dccdee4278d360dcb2d866e557d87e09c409b77d`.
- #15 head: `3e4c4382254bbbc66a962af5f1918f91beb9d182`; 5 tệp tài liệu.
- #10 còn open tại `0c1107632c824806c3dc81cd42585527f2b8e7f0`;
  Phong đã xác nhận D, Quyền approve lại, còn Việt review P/G.
- Lấy nguồn ghim bằng GitHub connector vì git fetch HTTPS không có credentials.
  `source/main/` và `source/pr15/` giữ nội dung đã đọc. 5 blob nguồn main đã đối chiếu
  SHA-1 theo định dạng Git blob; không chỉ dựa vào tên nhánh.
- Manual private `ce47b013e3b68bf9ddb866b050790b85a2bce8bd`, shared-dir
  `78adf34b76e79b09c83eaf7d56cf53f5650ffe21` khớp snapshot lịch sử.
  Group-share mới `5c2c07d5497a44a200248e226e2beb10a7b38e45` đưa cả lệnh ghi
  vào khối root đã có guard; vì vậy cần kiểm chứng hai nhánh trên nguồn mới.

## Review tài liệu

Đã đọc toàn bộ diff/nội dung 5 tệp; trạng thái #14 merge, review #10, nguồn 11 PASS
và điều kiện chưa chốt khớp dữ liệu GitHub. 20 link tương đối có đích trong các tree
nguồn/local sẵn có; workflow Syntax check run 39983082956 success.
26 Bash block của ba manual kiểm tra cú pháp đạt; 14 kiểm thử helper hiện có đạt.
Các kiểm tra cú pháp/helper không được dùng thay bằng chứng VM.

[Đã approve #15](https://github.com/NeyuQ3306/btl-hdh-linux-permissions/pull/15#pullrequestreview-5636478823)
tại đúng head 3e4c438, chỉ trong phạm vi tài liệu. Nội dung và kết quả gửi review
lưu trong review-submitted.json. Review được gửi trước khi đối chiếu lượt VM thành công.

## Bằng chứng VM mới

[Run thành công 09:48:38](../20261024-094838-main-report-r01/):
Ubuntu 24.04.4, kernel 7.0.0-38-generic, ext4 `/dev/sda2`; user điều phối vuong.
Người dùng thực thi helper trên Terminal VM, Codex đối chiếu log/snapshot/checksum.
HEAD local `2eceba337e647582fbccd973890711f36cd43978` **dirty**; không phải SHA
main được kiểm chứng. Nguồn thực thi là snapshot group-share được kiểm tra blob hash.

Helper kiểm tra fixture trong mount namespace riêng bằng nguyên khối Bash của main.
Project thử nghiệm root:hdperm_team 2770 được bind vào đúng đường dẫn; account/group
vẫn của VM, root chuẩn bị, Alice ghi qua sudo -u. Không sửa manual hoặc fixture gốc.

| Ca | Expected / actual | Kết luận |
|---|---|---|
| REPORT_EXISTING | Bob:Bob 0640, nội dung sentinel; exit 1, toàn bộ byte/hash/quyền/inode/timestamps giữ nguyên | PASS |
| REPORT_NEW | absent -> exit 0, `Bao cao cua nhom` + LF, 17 byte, Alice:team 0660; SHA-256 eb436f4a2cec29ff8de55418b392f4a848aa6bae046b1a8603c46e1e06186680 | PASS |
| REPORT_REPEAT | Chạy lại trên fixture vừa tạo; exit 1, toàn bộ trạng thái giữ nguyên | PASS |
| REPORT_SYMLINK | Symlink treo bị chặn, exit 1, link/inode không đổi và không tạo đích | PASS |

Worker exit 0. File gốc sau unmount vẫn inode 812115, 33 byte, Alice:team 0660,
SHA-256 `2d18f69000b85c7822ac2381fca4041a54e03072ab558c822d1ff0e4f61d1c5b`.
Before/after gồm nội dung/hash/owner/group/mode/inode/mtime/ctime, không so atime.
CSV, JSON snapshot, terminal.log, metadata, runner và manual snapshot đã đối chiếu;
SHA256SUMS của cả hai run khớp byte đã lưu.

[Lượt lỗi 09:47:33](../20261024-094733-main-report-r01/) giữ nguyên: 4 NOT_RUN.
Helper tra findmnt bằng report.txt khi tệp thử chưa tồn tại, dừng trước ca đầu;
sửa thành thư mục project tồn tại. Không ghi lỗi helper thành lỗi scenario.
Tệp gốc được xác nhận nguyên trạng ở cả hai run.

## Giới hạn và bàn giao

Kết luận xác nhận phần guard thay đổi trên nguồn main dccdee4 và đối chiếu blob
private/shared-dir không đổi; không phải chạy lại P01–P04/G01–G03/D01–D04.
11 PASS ngày 21/10 vẫn thuộc refs/dirty-state lịch sử, không gộp với 4 ca guard.
[Bảng tổng kết](../../../summary/week-1.md) và [HANDOFF](../../../../tests/manual/HANDOFF.md)
được đồng bộ. Việt/Phong review gói bằng chứng/helper mới; Quyền tích hợp #15 và
#10 khi đủ review/CI; Vương đối chiếu main cuối và kiểm tra lại phần bị ảnh hưởng
nếu có thay đổi hành vi/giao diện. Quyền cập nhật tài liệu thuộc phần mình và chốt biên bản.
