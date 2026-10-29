# Kiểm thử W2-W — Vương

## Trạng thái bàn giao ngày 29/10/2026

Đã nghiệm thu 11/11 ca trên nguồn tích hợp `9bf372426aa0d9455bad01308d2e48f2c3cdbca6`:
launcher private/group-share, hai lượt all và reset lặp. Xem
[bảng tuần 2](../../results/summary/week-2.md) và
[collector tích hợp](integration/README.md). Collector riêng không thêm lệnh
`run_all.sh --execute all`. Lỗi thiếu archive trong snapshot collector r01 đã
được xử lý bằng capture dẫn xuất và package-r02; log gốc giữ nguyên, không cần
chạy lại VM. Collector r02 có 17 test lịch sử đã đạt; checkout chuẩn bị PR ngày
28/10 đã đạt 32 helper/guard + 19 test tích hợp, không SKIP. Fixture D/P-G/manifest có
sẵn trong repo và được kiểm SHA256 trước khi đọc ở test tích hợp; không cần
archive tại đường dẫn home riêng của Vương.

[PR #24](https://github.com/NeyuQ3306/btl-hdh-linux-permissions/pull/24) đã được
Việt/Phong approve và merge ngày 29/10, head cuối `59202f5`, main `3f7b877`.
[Đối chiếu sau merge](../../results/summary/w2-postmerge-audit-20261029.md)
xác nhận 1.035/1.037 blob/mode giữ nguyên so với bản W2-W `c99c800`; chỉ README
gốc và kế hoạch tuần 2 khác. Cả 31 blob/mode trong scripts/demos khớp nguồn VM
`9bf3724`; fixture, bằng chứng và dependency đã kiểm vẫn nguyên vẹn. Không chạy
lại test suite/VM trong đối chiếu này; 51 test và 29 kết quả của 11 mã ca giữ
nguyên nguồn/ngày thực hiện, không phải PASS mới trên main `3f7b877`.

[Danh sách PR](handoff/W2-W-FILES.md), [mô tả dự thảo](handoff/W2-W-PR.md) và
hồ sơ chuẩn bị giữ trạng thái lịch sử lúc soạn. Các phần dưới mô tả giai đoạn
export D/P/G trước tích hợp, giữ nguyên nguồn và phạm vi kết quả theo thời điểm đó.
Chưa xác nhận đã gửi bàn giao cho Khanh hoặc chốt tuần 2; xem bảng tuần 2 về
giới hạn một VM; #27 đã merge tại 0137ae2 theo quyết định Quyền ngày 29/10/2026 bỏ tiêu chí VM thứ hai. Không coi tiêu chí đã bỏ là kết quả kiểm chứng hai máy.

Ma trận 11 ca: [MATRIX.md](MATRIX.md), bản máy đọc [matrix.json](matrix.json).
D dùng JSON/state/syscall tại PR20 `d938e82`; P/G dùng hợp đồng đã review tại
PR22 `93c086542e4dbf161b3ce0374dabd395a41d7482`. Dependency environment.py
là blob `da916a1` tại `05127aa`, khớp snapshot nguồn trong bằng chứng Việt.
Không sửa scenario, setup/reset hoặc launcher của chủ phần.

Phần 1 đã đạt ngày 27/10/2026: 7 P/G PASS mới trong lượt
`20261027-201043-789551-w2-automated-r01`; 4 D PASS giữ từ bằng chứng cũ.
Chi tiết: [kết luận P/G](../../results/raw/dai-vuong/20261027-pg-review-r01/assessment.md).
Không cần chạy lại chỉ để có kết quả tổng hợp mới; launcher/nguồn tích hợp thuộc phần sau.

## Chạy mới P/G trên VM

Từ Terminal VM Ubuntu bằng tài khoản thường có sudo, sau khi có snapshot VM:

```bash
bash tests/automated/run_all.sh --execute pg \
  --source-root "$PWD/results/raw/dai-vuong/20261027-pg-review-r01/vm-source" \
  --evidence results/raw/dai-vuong/20261027-201043-789551-w2-automated-r01/input-evidence.tar.gz
```

Nhập mật khẩu sudo tại Terminal. Runner kiểm VM và UID mapping đầy đủ, đối chiếu
SHA256/Git blob của cả engine, hai wrapper và dependency trước thực thi. Source-root
là export nguyên byte đã review, nằm riêng trong bằng chứng Vương; không thay checkout
hoặc scenario của Việt. SOURCE-PROVENANCE.json ghi SHA từng nguồn; SHA/dirty-state mà
scenario ghi là checkout chứa export, không gọi đó là commit tích hợp P/G.

Chỉ gọi `demos/private/run.sh` và `demos/group-share/run.sh` một lần mỗi CLI.
Không setup/reset/launcher/all hoặc chạy D. `--evidence` chỉ đọc lại D đã đạt.
Collector độc lập `pg_capture.py` đọc account/team/manifest, owner/group/mode thư mục
và checksum/inode fixture shared trước/sau. Actor trong log phải khớp tên tài khoản
đã thu; metadata thư mục/shared và manifest trước/sau phải giữ nguyên.

Kết quả mới ở `results/raw/dai-vuong/*-w2-automated-r01/`, có pg-execution.json,
anchor-before/after.json, archive nguyên log và nguồn, result.csv và SHA256SUMS.
Log scenario mới do CLI tạo dưới source-root/results/raw/van-viet và được giữ nguyên.
CLI lỗi hoặc verifier từ chối không tạo PASS; ca đã báo lỗi giữ FAIL, ca chưa có
kết quả được chấp nhận giữ NOT_RUN với actual/exit_code/evidence_path trống.
Runner chỉ trả 0 khi đủ 11 ca đạt và không có lỗi đầu vào/thực thi.

## Đọc lại bằng chứng — không chạy scenario

```bash
# Giữ kết quả D; P/G vẫn NOT_RUN khi chưa cấp bằng chứng P/G:
bash tests/automated/run_all.sh --evidence results/raw/dai-vuong/20261027-201043-789551-w2-automated-r01/input-evidence.tar.gz

# Chỉ kiểm chứng lại đầu vào lịch sử Việt đã bàn giao, không phải lượt VM mới:
bash tests/automated/run_all.sh \
  --pg-evidence results/raw/dai-vuong/20261027-pg-review-r01/pr22-historical-evidence.tar.gz
```

`--pg-evidence` lặp được; không kết hợp với `--execute pg` để tránh kết quả cũ che
lượt chạy mới. `--evidence` nhận archive D cũ, kết hợp được với `--execute pg`.
Không tham số: đủ 11 NOT_RUN, exit 1, không sudo. Các đầu vào đọc lại luôn ghi rõ
`reused VM evidence`; không biến bằng chứng Việt thành lượt thực thi mới của Vương.

Verifier P/G đối chiếu checksum toàn gói/từng run, Git blob và nguồn thực thi,
argv chứa đúng actor code nguyên trạng, UID/GID/groups, errno/exit, thứ tự syscall,
CSV/result/transcript, nội dung/hash/inode/device/nlink, state trước/giữa/sau.
P01 kiểm tệp rỗng rồi ghi đúng nội dung; P03 đổi group/mode trên cùng inode;
G03 kiểm owner Bob, group team, umask0002/0022 và snapshot giữa hai lần tạo.
Log cũ chưa có collector độc lập: danh tính tên tài khoản và owner thư mục dựa thêm
preflight của mã đã pin, không tuyên bố đã thu lại anchor trên VM cũ.

Archive đọc giới hạn dung lượng, không giải nén, từ chối traversal/link/special file,
member trùng hoặc manifest thiếu. Bằng chứng mới có .gitattributes riêng bảo toàn byte
trong Git; không sửa hoặc chuẩn hóa log/checksum lịch sử.

## Kiểm tra helper cô lập

```bash
PYTHONDONTWRITEBYTECODE=1 \
W2_TEST_EVIDENCE="$PWD/results/raw/dai-vuong/20261027-201043-789551-w2-automated-r01/input-evidence.tar.gz" \
W2_TEST_PG_EVIDENCE=results/raw/dai-vuong/20261027-pg-review-r01/pr22-historical-evidence.tar.gz \
  python3 -m unittest discover -s tests/automated -p 'test_*.py' -v

# Chạy riêng; unittest discover phía trên không đệ quy vào integration/:
PYTHONDONTWRITEBYTECODE=1 python3 tests/automated/integration/test_integration.py -v
```

27 kiểm tra helper đã đạt ngày 27/10; không chạy scenario, sudo hoặc sửa /srv.
Các mutation chỉ trong bộ nhớ/tar tạm, gồm sai actor/groups/errno/exit, nguồn,
checksum/newline, nội dung/quyền/umask, anchor tên tài khoản và snapshot trung gian.
Không cấp các biến evidence thì test dữ liệu VM SKIP, không phải PASS nghiệm thu.
Chi tiết: [VALIDATION.md](VALIDATION.md).

Checkout chuẩn bị PR đã chạy hai lệnh cô lập: 32 helper/guard và 19 test tích hợp,
0 SKIP. Test tích hợp mặc định dùng fixture repo; có thể đặt W2_TEST_EVIDENCE
và W2_TEST_INTEGRATION_PG_EVIDENCE để đổi vị trí, nhưng bytes vẫn phải đúng pin
SHA256. Thiếu fixture hoặc sai hash là ERROR, không SKIP. Lượt tích hợp đã kiểm
không cấp các biến override, không truy cập archive ở home Vương. Chi tiết tại
[hồ sơ chuẩn bị nhánh](../../results/raw/dai-vuong/20261028-w2-branch-preparation-r01/assessment.md).

Đường D `--execute shared-dir --source-root ...` vẫn được giữ nguyên, không dùng lại
cho phần 1 vì D đã đạt. Launcher và nguồn tích hợp chung thuộc các phần sau.
