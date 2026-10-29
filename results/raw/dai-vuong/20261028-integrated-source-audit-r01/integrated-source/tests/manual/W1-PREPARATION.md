# Chuẩn bị W1-W — Đại Vương

Cập nhật theo trạng thái GitHub đọc ngày 19/10/2026 (UTC+07:00).
Hạn tuần 1: 23/10/2026; dự kiến kiểm thử độc lập ngày 21–22/10.
Đây là lịch sử chuẩn bị ngày 19/10; các mục trạng thái bên dưới phản ánh thời điểm ghi nhận.
Hiện đã kiểm chứng đủ 11 PASS; xem [bàn giao mới nhất](HANDOFF.md) và cập nhật cuối tệp.
Chưa có xác nhận review của Việt/Phong hoặc review gửi GitHub thay người dùng.

## Nguồn và nhánh làm việc

- [Phân công](../../docs/plan/phan-cong-3-tuan.md), [quy tắc](../../CONTRIBUTING.md),
  [interface](../../docs/interface.md), [ma trận](acceptance.md),
  [quy ước bằng chứng](../../docs/evidence-format.md).
- [PR #8](https://github.com/NeyuQ3306/btl-hdh-linux-permissions/pull/8)
  còn mở, chưa merge; head `4d916432bc58f948e1053be40fbcf0246cee3ebd`.
- Nhánh `test/vuong-w1-cases` được tạo từ đúng head trên; phụ thuộc PR #8.
  Không coi bộ khung này là nội dung đã có trên main.
- `git fetch origin` chưa dùng được vì Git HTTPS cục bộ thiếu thông tin đăng nhập.
  Bộ khung được lấy qua kết nối GitHub của ứng dụng, đối chiếu SHA blob/tree/commit
  trước khi nhập vào Git cục bộ. Không đổi remote hoặc lịch sử main.
- Nhánh cgroups `feat/vuong-week1-metrics` giữ nguyên tại
  `f4ff8aba8beff952f3b3923ab1b45708e3e4dc9b`; không đưa code/log cũ vào W1-W.
- Sau khi #8 merge, đọc lại main và các tài liệu thay đổi, cập nhật nhánh theo
  CONTRIBUTING rồi kiểm tra lại diff trước khi mở PR vào main. Nếu có PR phụ thuộc
  khác được tích hợp, đối chiếu giao diện trước khi chạy; không merge nhánh cgroups.

## Đầu vào hiện có và phần cần nhận

| Chủ phần | Đã đọc được trên GitHub | Còn cần trước khi nghiệm thu W1-W |
|---|---|---|
| Quyền / W1-Q | PR #9 có setup thủ công, verifier chỉ đọc, bổ sung interface và 5 tệp bằng chứng môi trường | Review độc lập; môi trường được chuẩn bị trên VM thực hiện kiểm thử của Vương |
| Việt / W1-V | README phân công private/group-share và khung giải thích kỹ thuật trong #8 | `demos/private/manual.md`, `demos/group-share/manual.md`, fixture, lệnh và log P01–P04/G01–G03 |
| Phong / W1-P | README shared-dir và khung giải thích kỹ thuật trong #8 | `demos/shared-dir/manual.md`, fixture, lệnh traversal/sticky và log D01–D04 |

Danh sách nhánh/PR đang công bố tại thời điểm đọc chưa có nhánh mới W1-V/W1-P.
Không suy ra rằng Việt/Phong chưa làm trên máy riêng; cần nhận commit/PR bàn giao.
Không tự viết thay phần scenario rồi ghi nhận như đã kiểm chứng phần bàn giao.

## W1-Q đã có bản bàn giao riêng ở PR #9

[PR #9](https://github.com/NeyuQ3306/btl-hdh-linux-permissions/pull/9)
đang hướng vào nhánh chuyển đề tài, chưa nhập vào nhánh W1-W này.
Đã đọc hướng dẫn, verifier, interface và cả 5 tệp bằng chứng tại head
`d951cc3916edc9a270960e40869e3ae54ebe301d`:

- [Hướng dẫn setup thủ công](https://github.com/NeyuQ3306/btl-hdh-linux-permissions/blob/d951cc3916edc9a270960e40869e3ae54ebe301d/scripts/common/week1-setup.md).
- [Verifier nền](https://github.com/NeyuQ3306/btl-hdh-linux-permissions/blob/d951cc3916edc9a270960e40869e3ae54ebe301d/scripts/common/verify-week1-env.sh).
- [Bộ bằng chứng của Quyền](https://github.com/NeyuQ3306/btl-hdh-linux-permissions/tree/d951cc3916edc9a270960e40869e3ae54ebe301d/results/raw/minh-quyen/20261019-194935-environment-r01).

Theo log được bàn giao: code chạy `4815ffe9e0332d130f88279a58b58c9d7630a4fa`,
Ubuntu 24.04.5 LTS, kernel 7.0.0-38-generic, ext4; verifier exit 0.
Log ghi Alice/Bob thuộc team, Outside ngoài team, account khóa mật khẩu/nologin;
sudo-policy ghi cả ba không được chạy sudo. Đây là kết quả do Quyền cung cấp,
chưa phải lượt chạy độc lập hoặc xác nhận nghiệm thu của Vương.
Không suy ra P/G/D PASS từ verifier môi trường.

## Môi trường hiện tại của Vương — mới kiểm tra chỉ đọc

Quan sát trong phiên chuẩn bị: Ubuntu 24.04.4 LTS, filesystem ext4,
`systemd-detect-virt` trả `oracle` (VirtualBox), có sudo và SSH.
`getent passwd` chưa tìm thấy ba account demo; chưa có `/srv/hdh-permissions-demo`.
Chưa chạy setup, chưa tạo user/group hoặc thay quyền hệ thống.
Các quan sát này chỉ phục vụ chuẩn bị, không thay metadata của lượt kiểm thử thật.

Ngày 19/10, 20:40 đã kiểm tra lại ngoài sandbox công cụ và lưu
[preflight thật](../../results/raw/dai-vuong/20261019-204030-preflight-r01/README.md).
User vuong thực tế thuộc nhóm sudo, nhưng `sudo -n` yêu cầu mật khẩu;
không nhầm nhóm/sudo bị giới hạn trong sandbox công cụ với cấu hình VM.
User đã chọn dùng VM Vương và sẽ gửi phần bàn giao Việt/Phong.
Lượt này chỉ đọc môi trường; tất cả P/G/D vẫn NOT_RUN, chưa chuẩn bị account/fixture.

## Những việc có thể làm ngay

- [x] Đọc phân công/giao diện/ma trận/quy ước log và kiểm tra trạng thái bàn giao.
- [x] Chuẩn bị nhánh riêng dựa trên #8, giữ nguyên nhánh cgroups và main.
- [x] Lập [bảng tuần 1 nháp](../../results/summary/week-1.md), mọi ca `NOT_RUN`.
- [x] Chuẩn bị [mẫu CSV](templates/week1-result.csv), chưa có actual/exit code/log.
- [x] Hoàn thiện acceptance thành hướng dẫn từng ca: precondition, actor, lệnh,
  expected, exit code, stat/nội dung trước sau và phục hồi fixture.
- [x] Thêm helper ghi từng lệnh và chuẩn bị fixture kiểm thử cố định; kiểm tra helper
  bằng dữ liệu giả lập trong thư mục tạm, chưa chạy P/G/D trên VM.
- [ ] Đối chiếu manual của Việt/Phong với interface; thống nhất tên fixture D
  và cách phục hồi giữa D02/D03 trước khi chạy.
- [ ] Chuẩn bị môi trường W1-Q trên VM kiểm thử theo hướng dẫn đã review.
- [ ] Chạy P/G/D độc lập, lưu lỗi có lệnh tái hiện; chạy lại ca sau khi chủ phần sửa.
- [ ] Việt/Phong review phần kiểm thử, chuyển bảng đã xác nhận cho Khanh.

## Điều kiện vào lượt kiểm thử thật

1. Chốt SHA và trạng thái dirty; có manual/fixture đúng phiên bản cần kiểm chứng.
2. Xác nhận sandbox `/srv/hdh-permissions-demo`, user `hdperm_alice`, `hdperm_bob`,
   `hdperm_outside`, nhóm `hdperm_team` đúng interface. Không hardcode UID/GID.
3. Dùng tiến trình mới qua `sudo -u USER -- ...`, ghi `id`; phép thử không chạy root.
4. Ghi trạng thái cha/tệp trước sau. Nếu denial, loại trừ sai user, sai đường dẫn,
   thiếu tệp và thiếu traversal ngoài điều kiện cố ý của ca D01.
5. D02 xóa fixture thì tạo lại cùng dữ liệu trước D03. Ghi riêng kết quả xóa và
   đổi tên trong D03; chỉ PASS khi cả hai đúng và tệp vẫn giữ tên/nội dung dự kiến.
6. Mỗi lượt thật tạo thư mục mới `results/raw/dai-vuong/<YYYYMMDD-HHMMSS>-<scenario>-rNN/`
   với `metadata.txt`, `terminal.log`, `states.txt`, `result.csv` theo quy ước chung.
   Không ghi đè lượt lỗi. Mẫu CSV trong tests chỉ là mẫu; chưa đặt nó vào raw.

## Bàn giao dự kiến

`W1-W → SHA/PR → case_id → expected/actual/exit code → raw/run-id → lỗi còn mở`.
Việt/Phong nhận lỗi và review ca kỹ thuật; Khanh nhận bảng đã xác nhận.
Chưa gửi review, bình luận, tin nhắn hoặc push thay đổi trong bước chuẩn bị này.

## Cập nhật bàn giao ngày 21/10

#8/#9 đã merge trên GitHub. Đã nhận PR #11 của Phong và #12 của Việt;
các mục “chưa tìm thấy” ở ghi nhận 19/10 bên trên là lịch sử tại thời điểm đó.
Xem [đối chiếu và cách chạy một lệnh](HANDOFF-REVIEW-20261021.md).
Đã có manual/log, không còn chờ thành viên công bố; còn xác thực sudo trực tiếp
trên VM Vương để chuẩn bị môi trường và thu kết quả chạy độc lập.


## Hoàn tất kiểm chứng bước 3

Lượt `20261021-231610-manual-r01` đã chạy xong trên VM Vương, replay exit 0.
Sau đối chiếu transcript và 41 snapshot: **11 PASS, 0 FAIL, 0 NOT_RUN**.
Xem [bảng tuần 1](../../results/summary/week-1.md). Nguồn và dirty status lúc chạy
được giữ đúng trong metadata; bản nguồn khớp hash lưu trong execution-source/ của run.
Lượt 23:11 lỗi helper giữ riêng, không ghi đè. Còn review của Việt/Phong và bàn giao PR ở bước 4;
không cần chạy thêm lệnh sudo để hoàn tất bước 3 này.
