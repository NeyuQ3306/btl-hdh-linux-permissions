# W1-W — Đối chiếu bàn giao ngày 21/10/2026

Đại Vương kiểm tra nội dung tại các SHA cố định dưới đây. Phần đầu ghi nhận lúc đọc
bàn giao trước khi chạy; cập nhật cuối tệp xác nhận lượt VM Vương đủ 11 PASS.
Xem [bàn giao hiện tại](HANDOFF.md). Chưa gửi GitHub review hoặc tự merge PR.

| Nguồn | Phiên bản | Kết quả đọc |
|---|---|---|
| W1-Q trên main | `2d91c396c0ab66223d7beb37845cacc458e89130` | #8/#9 đã merge; có setup thủ công có guard và verifier nền |
| [PR #11 của Phong](https://github.com/NeyuQ3306/btl-hdh-linux-permissions/pull/11) | `79c33095b4e608f51cbd40ff6cab3d97b1606d2d` | Có manual, giải thích, log/trạng thái/notes và result D01–D04 |
| [PR #12 của Việt](https://github.com/NeyuQ3306/btl-hdh-linux-permissions/pull/12) | `4a56506272227d3475416d0d8248981f411f9657` | Có manual private/group-share, giải thích, log/trạng thái/result P/G |

## Nhận xét về bằng chứng bàn giao

- Việt: terminal.log ghi P01 read/write 0; P02 Bob read/write 1 và hash không đổi;
  P03 read 0; P04 write 1 và hash không đổi. G01 read/write 0;
  G02 Outside cd/read 1 và hash không đổi; G03 tạo 0664 group team;
  đối chiếu umask 0022 tạo 0644 vẫn group team.
- Metadata scenario của Việt chỉ ghi SHA nền và tham chiếu môi trường; dirty status
  khi chạy riêng scenario chưa được ghi. Việt đã nêu hạn chế này; không tự bổ sung
  hoặc suy diễn dữ liệu thiếu. Lượt chạy độc lập của Vương phải ghi metadata riêng.
- Phong: notes nêu rõ D01 ban đầu thiếu fixture và D02 ban đầu rm hỏi xác nhận.
  Không coi các lần đó là đạt. Log lượt chạy lại ghi D01 thiếu x bị chặn/có x đọc được,
  D02 xóa và xác nhận absent, D03 rm/mv đều 1 và hash không đổi,
  D04 create/rename/delete 0 và Alice giữ nguyên nội dung.
- `rm -f` trong manual Phong chỉ đủ chứng minh xóa khi trước đó đã có tệp và sau đó
  absent; `mv -n` cần đích chưa tồn tại. Bản chạy lại kiểm tra tên fixture không có
  trước lượt chạy và chụp trạng thái qua từng block để loại trừ thành công giả.

Những quan sát trên là review tài liệu/log được giao, chưa phải kết quả thực nghiệm
của Vương. Quyền là reviewer W1-V; Vương chưa gửi review W1-P hoặc W1-Q lên GitHub.

## Bản chạy lại đã chuẩn bị

`handoffs/` giữ bản sao nguyên blob của 29 tệp bàn giao/đặc tả/log.
[sources.json](handoffs/sources.json) ghi commit, blob SHA, SHA-256 và đường dẫn mỗi tệp.
Không sửa tệp do Quyền/Việt/Phong sở hữu; các bản sao chỉ để truy vết/replay của W1-W.

`replay_handoffs.py` kiểm tra hash rồi trích đúng các Bash block setup/manual đã đọc.
Không dùng fixture tự soạn trước đây của Vương để giả làm phần triển khai đã bàn giao.
Thao tác kiểm thử giữ `sudo -u USER -- ...`; root chỉ chuẩn bị, verifier và snapshot.
Giữ nguyên cả bước đổi tên tệp Bob ở D04 và đối chiếu umask 0022 ngoài 11 ca cơ bản.

Trên Terminal của **VM Vương** chạy bằng user vuong:

```bash
cd /home/vuong/btl-hdh-cgroups-v2
python3 tests/manual/replay_handoffs.py
```

Chỉ yêu cầu nhập mật khẩu tại `sudo -v`, trước lúc ghi transcript.
Bản chạy dùng chính controlling TTY đó, không mở PTY mới làm mất sudo timestamp.
Trong lượt ghi log, sudo dùng `-n` để lỗi quyền được ghi lại thay vì hỏi mật khẩu.
Nếu trùng sandbox/account, setup W1-Q dừng; không tự xóa hoặc nhận account có sẵn.

Lượt mới tự có metadata/terminal/states/result, snapshots JSON trước/sau, script đã chạy
và refs nguồn. CSV khởi tạo là mẫu chờ review, chưa là kết luận nghiệm thu;
sau khi chạy gửi lại đường dẫn cuối màn hình để đối chiếu và điền PASS/FAIL/NOT_RUN
theo kết quả thật. Lượt lỗi cũng giữ nguyên, không chạy đè hoặc xóa.

Hiện sudo không tương tác vẫn yêu cầu mật khẩu trên VM. Không gửi mật khẩu qua chat.
Không cần bật NOPASSWD hoặc đổi cấu hình sudo để thực hiện bước này.

## Tiếp tục sau lượt 23:11

Lượt `20261021-231133-manual-r01` đã chuẩn bị nền và verifier đạt, nhưng dừng
trước P01 do replay cũ giả định sai rc của thông báo `sudo -l -U` denial.
Đã sửa kiểm tra theo đầy đủ thông báo đúng account, không lấy rc đơn lẻ làm kết luận.
Để dùng nền vừa tạo, chạy lệnh sau thay cho lệnh mặc định ở trên:

```bash
python3 tests/manual/replay_handoffs.py --existing-env
```

Mode này vẫn kiểm tra verifier, manifest, UID/GID/mode, sudo policy và mọi tên fixture.
Không tạo lại account, không xóa sandbox hoặc log. Nó tạo run mới để giữ nguyên lượt lỗi.


## Hoàn tất kiểm chứng bước 3

Lượt `20261021-231610-manual-r01` đã chạy xong trên VM Vương, replay exit 0.
Sau đối chiếu transcript và 41 snapshot: **11 PASS, 0 FAIL, 0 NOT_RUN**.
Xem [bảng tuần 1](../../results/summary/week-1.md). Nguồn và dirty status lúc chạy
được giữ đúng trong metadata; bản nguồn khớp hash lưu trong execution-source/ của run.
Lượt 23:11 lỗi helper giữ riêng, không ghi đè. Còn review của Việt/Phong và bàn giao PR ở bước 4;
không cần chạy thêm lệnh sudo để hoàn tất bước 3 này.
