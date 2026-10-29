# W2-W phần 1 — kiểm thử P/G ngày 27/10/2026

Đã hoàn tất review đầu vào, adapter, kiểm tra từ chối log sai và lượt VM mới của Vương.
Không sửa scenario của Việt, setup/reset/launcher của Quyền hoặc mã D của Phong.

## Đầu vào và nguồn

PR22 còn mở tại head `93c086542e4dbf161b3ce0374dabd395a41d7482` khi kiểm tra.
Review Quyền đã APPROVE bản sửa CSV. Đối chiếu riêng từ b277c5f: chỉ 6 CSV và
.gitattributes; không đổi engine, wrappers, tests, log, snapshot nguồn hoặc manifest.
Đã lấy bytes base64 từ GitHub, kiểm Git blob cho 65 tệp nguồn/bằng chứng tải về và
đối chiếu lại **54/54 checksum** trong sáu lượt cũ. CSV private giữ 5 CRLF, group 4.
`github-snapshot.json` lưu head, review, delta và SHA/blob/URL từng tệp tải về.
`pr22-historical-evidence.tar.gz` giữ nguyên các run cũ; không phải lượt VM Vương.

Nguồn mới là export P/G nguyên byte từ head trên, dependency `scripts/common/environment.py`
blob `da916a1ec723c257e7e1ddac39969174e18518c8` tại `05127aa05a11112d49a1611579036af27d4831b6`.
Chi tiết ở `vm-source/SOURCE-PROVENANCE.json`. Checkout nền ghi trong log là
`88d378f24c4ae7f331e9d8c852bfc4520c69a553`, dirty-state được giữ nguyên.
Đây là nguồn kết hợp có provenance, chưa phải commit tích hợp chung.

## Review và adapter

Vương đã cho phép 1 subagent review chỉ đọc: actor cùng tiến trình UID/GID/groups/syscall,
EACCES/exit, shared flock tương thích reset/launcher, kiểm toàn bộ catalog trước xóa,
chặn symlink/hardlink/mount khác/dữ liệu lạ. Chưa thấy lỗi chặn trong phạm vi này.

Adapter của Vương kiểm độc lập nguồn/checksum, argv/code actor nguyên trạng, identity,
errno/exit và thứ tự sự kiện, nội dung/hash/inode/device/nlink, mode/group/owner,
CSV/result/transcript và snapshot trước/giữa/sau. Matrix đã đồng bộ P01 tệp rỗng rồi
write, P04 Bob đọc đối chứng, G02 Bob đọc report và Outside list/enter/read bị chặn.
Không sửa scenario để khớp matrix cũ. W2-W tự tạo NOT_RUN với ba trường kết quả trống,
không sao chép nhãn/đường dẫn NOT_RUN của CSV chủ phần.

Collector mới thu named account/team/manifest và owner/group/mode/inode thư mục,
fixture shared trước/sau. Log cũ thiếu anchor này nên chỉ gọi là tái sử dụng trên
preflight đã pin; không gọi đó là collector mới đã chạy trên VM cũ.

27 kiểm tra helper đạt, 0 SKIP: 7 D giữ nguyên và 20 P/G, toàn bộ cô lập không sudo.
`helper-tests.log` giữ kết quả; `helper-test-command.txt` giữ lệnh và exit code.
Cú pháp Python/Bash và whitespace đạt. Không dùng kiểm tra helper làm PASS VM.

## Lượt VM mới của Vương

Vương chạy command trong Terminal VM và nhập sudo ở đó. Lượt kết quả:
`../20261027-201043-789551-w2-automated-r01/`.

VM Ubuntu24.04.4, kernel7.0.0-38-generic, VirtualBox/oracle, ext4, coordinator UID1000.
Account map: Alice1001/1002, Bob1002/1003, Outside1003/1004; team GID1001.
Mọi record actor khớp account/groups collector. Metadata và raw output giữ trong lượt.

| Ca | Kết quả mới | Đối chiếu chính |
|---|---|---|
| P01 | PASS | Alice đọc rỗng và ghi đúng SECRET, giữ inode/owner/group/mode0600 |
| P02 | PASS | Bob đi qua private được; Alice đọc đối chứng; Bob read/write EACCES, tệp không đổi |
| P03 | PASS | Cùng inode đổi team/0640; Bob thuộc team đọc đúng nội dung, tệp không đổi |
| P04 | PASS | Bob đọc đối chứng, ghi EACCES; nội dung và metadata không đổi |
| G01 | PASS | Bob đọc/thêm đúng UPDATE; report0660 giữ inode/owner/group |
| G02 | PASS | Bob đọc đối chứng; Outside list/enter/read EACCES; report không đổi |
| G03 | PASS | Bob tạo với umask0002/0022:0664/0644, owner Bob và group team; có snapshot giữa |

Hai CLI exit0. Raw runs mới:
- `20261027-201045-904172-private-auto-r01`
- `20261027-201046-709214-group-share-auto-r01`

`executed-pg-evidence.tar.gz` và `input-pg-1.tar.gz` giữ log/nguồn mới. Đã đọc lại
bằng verifier hiện tại, mọi checksum ngoài/trong khớp. Các named account/groups,
manifest, metadata thư mục và fixture shared đã thu trước/sau giống nhau.
Không suy rộng thành xác minh toàn bộ account database hoặc dữ liệu ngoài sandbox.

Result.csv tổng hợp có 7 P/G PASS mới và 4 D PASS tái sử dụng từ oc7Rstkk;
metadata complete=true. Không chạy lại D hoặc reset/launcher/all. Không gọi đây là
nghiệm thu bộ 11 ca trên cùng nguồn tích hợp.

## Thay đổi sau lượt chạy và giới hạn

Chỉ có thay đổi code runner thêm .gitattributes cho run tương lai sau lượt VM;
không đổi adapter/actor/collector. `executed-runner-reconstructed.py` được tái dựng
bằng cách bỏ đúng delta đóng gói đó, SHA256 khớp helper_hashes của metadata lúc chạy.
Đây là tệp tái dựng có đối chiếu hash, không phải bản source đã được thu lúc chạy.
Tài liệu cuối khác hash README/VALIDATION tại thời điểm chạy là cập nhật kết quả.
Không sửa log/checksum của lượt đã chạy hoặc các lượt lịch sử.

Phần 1 không còn việc chặn. Các phần 2–4 (approve #21, launcher/nguồn tích hợp chung,
bảng tuần2, PR/review/tích hợp main) chưa thực hiện theo phạm vi yêu cầu.
