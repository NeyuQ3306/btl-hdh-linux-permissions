# Kiểm chứng launcher trên nguồn tích hợp W2-W

Nguồn cố định: main `9bf372426aa0d9455bad01308d2e48f2c3cdbca6`.
Collector nằm ngoài checkout nguồn; không sửa setup/reset/launcher hoặc scenario.
Đây là đường tích hợp riêng, không thêm hay giả lập `run_all.sh --execute all`.

Gói chạy hoàn chỉnh được lưu trong
`results/raw/dai-vuong/20261028-integrated-launcher-verification-r01/package-r02/`.
Đứng ở repo gốc trên Terminal VM Ubuntu 24.04 bằng tài khoản thường có sudo,
tạo snapshot VM trước, rồi chạy:

```bash
bash results/raw/dai-vuong/20261028-integrated-launcher-verification-r01/package-r02/run.sh \
  --snapshot-confirmed --history-root "$PWD/results/raw"
```

Nhập mật khẩu sudo trực tiếp ở Terminal. Snapshot-confirmed xác nhận snapshot đã
tồn tại trước khi launcher/reset thay đổi fixture. Gói không tạo snapshot thay bạn,
không chạy setup/adopt và không tự sửa sysctl. Sandbox đang có phải qua verify;
nếu không đạt, dừng và giữ log, không tự sửa dữ liệu để tiếp tục.

Luồng: verify → launcher private → launcher group-share → launcher all lần 1 →
reset lần 1 → reset lần 2 → launcher all lần 2 → verify. Mỗi launcher tự reset theo
mã Quyền đã chốt. Hai lượt all dùng để kiểm chứng đủ 11 ca và khả năng chạy lại;
không chạy riêng thêm D hoặc toàn bộ regression đã đạt.

Mỗi lệnh có argv/cwd/start/end/output/exit; trước/sau có snapshot root chỉ đọc:
account database hashes, account UID/GID/groups, manifest, inventory fixture,
owner/group/mode/inode/device và sentinel ngoài sandbox. Các log lịch sử ở nguồn
và `--history-root` được hash trước/sau. Phạm vi này không chứng minh mọi dữ liệu
ngoài sandbox được bảo toàn. Lần reset 1 và 2 phải cho snapshot giống nhau.

Chỉ nhận các thư mục log mới sinh trong từng lệnh. Các adapter D/P/G hiện có
đối chiếu syscall/actor/errno/state/CSV/checksum; adapter tích hợp siết thêm SHA
nguồn chung, coordinator/named actor, đủ log con, không dùng lại log giữa lượt,
bảo toàn lịch sử và trạng thái reset. Không áp điều kiện toàn fixture trước/sau
launcher giống nhau vì reset chủ động xóa fixture.

Gói nguồn có Git metadata gốc và đủ 376 tệp, giải nén vào thư mục mới dưới home.
Nguồn đã pin phải giữ byte/mode và HEAD; dirty-state sau chạy chỉ chấp nhận log mới
của Việt/Phong. Mọi collector/hash được giữ riêng trong capture, không có overlay
lên mã nguồn thực thi. Không thay SHA nguồn bằng SHA workspace gốc.

Khi kết thúc, lệnh in `Raw capture: /home/.../capture.tar.gz`. Gửi archive đó để
đối chiếu tiếp, kể cả khi lệnh lỗi. Nguồn/lượt lỗi giữ nguyên trong thư mục
`~/w2-integrated-*`; không chạy lại trong cùng thư mục. Khi đã tạo capture,
collector cố đóng archive cả khi dừng do lỗi. Lỗi trước xác thực sudo/preflight
đầu tiên có thể chưa tạo capture; giữ nguyên output Terminal khi đó.

`capture/result.csv` là trạng thái chờ nghiệm thu, 11 NOT_RUN với actual/exit/path
trống, được đóng trước verification. Chỉ khi mọi điều kiện và cả hai lượt all
đều được verifier chấp nhận mới tạo `verified-results.json`, `verified-result.csv`
bên cạnh archive và trả exit 0. Mọi lỗi trả exit khác 0 và giữ raw evidence;
không có PASS tổng hợp dựa riêng vào exit launcher. Gửi raw archive là đủ để
kiểm tra độc lập lại, không cần tin bảng verified ở máy chạy.

Kiểm tra adapter cô lập (dùng bằng chứng lịch sử làm fixture trong RAM/thư mục
tạm; không tạo bằng chứng VM mới, không sudo/setup/reset/scenario):

```bash
python3 tests/automated/integration/test_integration.py -v
```

Test dùng archive và hồ sơ nguồn đã chốt có trong repo, kiểm SHA256 trước đọc.
Fixture D mặc định là `results/raw/dai-vuong/20261027-201043-789551-w2-automated-r01/input-evidence.tar.gz`; P/G là executed-pg-evidence.tar.gz cùng thư mục.
Có thể override bằng W2_TEST_EVIDENCE và W2_TEST_INTEGRATION_PG_EVIDENCE nhưng
vẫn phải đúng pin. Thiếu/sai hash báo ERROR, không SKIP. Checkout chuẩn bị PR
đã chạy 19 test (17 hợp đồng và 2 kiểm fixture pin), không dùng archive ở home.
Không yêu cầu người dùng chạy lại VM cho thay đổi cấu hình fixture này.

Bản r02 sửa lỗi snapshot collector bỏ archive nguồn nhưng giữ manifest tham
chiếu nó. Snapshot mới giữ đủ mọi dependency và kiểm hash ngay sau sao chép.
Lượt VM ngày 28/10 tại `~/w2-integrated-rf1ingqr` đã được kiểm chứng bằng gói
dẫn xuất bổ sung đúng archive nguồn; không cần chạy lại lượt đó. Log gốc và
package r01 được giữ nguyên để truy vết.
