# W2-W — Đối chiếu main sau merge PR #24, ngày 29/10/2026

**Kết luận:** main `3f7b877f2111ff1996b447b30c31ee6f05c67f4a` giữ nguyên mã thực thi của nguồn VM `9bf372426aa0d9455bad01308d2e48f2c3cdbca6` trong 31 tệp scripts/demos. Phần kiểm thử, fixture và bằng chứng W2-W giữ nguyên blob/mode so với bản đã review `c99c800ba54437a0f524fba7f81b994a22a65e66`. Không có delta hành vi cần chạy lại VM trong phạm vi đối chiếu này. Đây là kiểm tra nguồn và tính toàn vẹn ngày 29/10, không phải lượt thực thi VM hay PASS mới trên main sau merge.

## Mốc GitHub và review

- [PR #24](https://github.com/NeyuQ3306/btl-hdh-linux-permissions/pull/24) merge lúc **07:38:59 ngày 29/10/2026 (UTC+7)** tại [3f7b877](https://github.com/NeyuQ3306/btl-hdh-linux-permissions/commit/3f7b877f2111ff1996b447b30c31ee6f05c67f4a); head cuối `59202f5ab7a5e14e5117ab5716f9601e0c2c0e2f`.
- [Việt approve P/G/helper](https://github.com/NeyuQ3306/btl-hdh-linux-permissions/pull/24#pullrequestreview-5691390651), [Phong approve D/collector liên quan](https://github.com/NeyuQ3306/btl-hdh-linux-permissions/pull/24#pullrequestreview-5685266168). Hai review được GitHub gắn với head `59202f5`; nội dung đều ghim phạm vi kỹ thuật tại `c99c800`. Không suy rộng review theo phần thành tự chạy VM mới.
- Hai check syntax tại head cuối đều success: [push](https://github.com/NeyuQ3306/btl-hdh-linux-permissions/actions/runs/40795351363/job/123190385204), [PR](https://github.com/NeyuQ3306/btl-hdh-linux-permissions/actions/runs/40795357928/job/123190407692). CI cú pháp không chứng minh hành vi quyền truy cập.
- [Syntax trên main sau merge](https://github.com/NeyuQ3306/btl-hdh-linux-permissions/actions/runs/40795432163/job/123190650393) cũng success. Mốc đối chiếu ngày 29/10 khoảng 07:55 (UTC+7), không cam kết main không đổi sau đó.

## Đối chiếu blob, mode và dependency

Dùng GitHub connector đọc `git/trees/<SHA>?recursive=1` tại ba SHA đầy đủ trên; cả ba response đều `truncated=false`. So sánh theo path, type, Git blob SHA và Git mode; không dùng trạng thái working tree cũ làm nguồn main.

| So sánh | Kết quả |
|---|---|
| `c99c800` → `3f7b877` | Cùng 1.037 blob; 1.035 giữ nguyên blob/mode/type. Chỉ `README.md` và `docs/plan/thu-tu-cong-viec-tuan-2.md` khác nội dung, mode vẫn 100644. Không thêm/xóa tệp. |
| 376 blob nguồn VM `9bf3724` → `3f7b877` | 373 giữ nguyên; ba tài liệu đổi là hai tệp trên và `tests/automated/README.md`. Không mất tệp nguồn VM. Main bổ sung 661 blob ngoài tập 376 tệp nguồn này. |
| Mã scripts/demos từ nguồn VM | Đủ 31/31 blob/mode/type khớp; gồm setup/reset/verify/launcher, helper và ba scenario. |
| tests/automated và results/raw đã có ở `c99c800` | Tất cả giữ nguyên blob/mode/type trên main, kể cả archive, fixture, manifest/checksum và cache lịch sử đã thuộc manifest. Không chỉnh sửa hay loại target. |

Đọc các bản byte có sẵn cục bộ chỉ sau khi tính Git blob SHA khớp entry của main đã ghim. File text tải qua connector cũng được kiểm blob trước dùng; không coi nội dung export cũ trong workspace là nguồn main khi chưa đối chiếu. Chuẩn bị tài liệu trong thư mục riêng; không sửa workspace gốc. Git CLI không có xác thực repo nên dùng connector cho dữ liệu GitHub và công bố PR; không lưu bản tải API hoặc cây nguồn vào PR này.

Kiểm SHA256 theo manifest hiện hữu, không sửa manifest: **27/27** target trong `20261028-integrated-launcher-verification-r01/SHA256SUMS`, **10/10** trong `package-r02/PACKAGE-SHA256SUMS`, **411/411** trong `20261028-integrated-source-audit-r01/SHA256SUMS`, **39/39** trong `20261027-201043-789551-w2-automated-r01/SHA256SUMS`. Mọi target được kiểm đều tồn tại trên main và byte đọc khớp blob Git trước khi kiểm SHA256. Đây là phạm vi bốn manifest nêu tên, không phải kiểm lại mọi manifest toàn repo.

Ba fixture mặc định của `integration/test_integration.py` đủ đầu vào và khớp pin:

| Fixture dưới results/raw/dai-vuong/ | SHA256 |
|---|---|
| `20261027-201043-789551-w2-automated-r01/input-evidence.tar.gz` | `64b7d4c58b3d66892c9401977e2826ee384931d393fc11c6656488c398d37747` |
| `20261027-201043-789551-w2-automated-r01/executed-pg-evidence.tar.gz` | `28f10371528f60b7af2344e88ef0b1da40957a173da154956c4e69bc894a2533` |
| `20261028-integrated-source-audit-r01/export-manifest.json` | `06fe524a7c6644dab0f497660423201fa7285ddc05fd1114cbdd27a35b082284` |

Manifest nguồn có 376 entry khớp blob/mode của `9bf3724`; 31 tệp scripts/demos trong export cũng khớp SHA256. Hai archive fixture qua reader kiểm toàn vẹn `Archive` nguyên trạng của main, gồm outer/nested manifest; không chạy các test mutation hoặc scenario.

Trong [gói nghiệm thu](../raw/dai-vuong/20261028-integrated-launcher-verification-r01/assessment.md): capture gốc có 117 file member, outer manifest khớp. Capture dẫn xuất có 119 file member, qua `Archive` kiểm cả outer/nested manifest và dependency. So sánh trực tiếp xác nhận **116 member gốc ngoài outer manifest giữ nguyên byte**; archive nguồn được bổ sung khớp chính xác byte và SHA256 `46397680830b512df8918e6c6914a4a7bc14fe49ca9ddd53b8f7e180c568e517`. Không sửa lỗi thiếu dependency đã biết trong capture gốc hoặc gọi bản dẫn xuất là lần chạy mới. Capture dẫn xuất giữ SHA256 `2033dd2f9fd2befc0a9fc4481598d92d54e5ed1dda8aa39a5ee0378e889a2417`.

Các link tương đối trước cập nhật đều có target trên cây main: 20 link trong `week-2.md`, 9 link trong README kiểm thử. Link thêm ở PR này chỉ tới hồ sơ này và các nguồn GitHub đã đọc; kiểm lại target khi chuẩn bị diff.

## Cách kiểm và giới hạn kết luận

Môi trường đối chiếu: Linux 7.0.0-38-generic x86_64, Python 3.12.3; GitHub connector GET theo SHA. Phép kiểm cục bộ dùng `hashlib` (Git blob SHA1 và SHA256), inventory tree, AST đọc pin fixture, reader `Archive` không giải nén và so sánh member bằng byte. Không gọi sudo, setup, reset, launcher hoặc scenario; không chạy lại 32 helper/guard + 19 test tích hợp đã đạt ở checkout chuẩn bị PR. Không chạy lại đầy đủ verifier hành vi hoặc đọc lại mọi raw log chỉ để tổng hợp.

Khi có checkout Git đầy đủ, có thể tái đối chiếu bằng các lệnh chỉ đọc sau (thay ref bằng SHA đầy đủ ở đầu hồ sơ nếu ref viết tắt không phân giải được):

```bash
git diff --raw --no-abbrev c99c800 3f7b877
git diff --raw --no-abbrev 9bf3724 3f7b877 -- scripts/ demos/
# Chạy trong từng thư mục chứa bốn manifest đã nêu:
sha256sum -c SHA256SUMS
# Riêng dependency collector, trong package-r02/:
sha256sum -c PACKAGE-SHA256SUMS
```

Đối chiếu này xác nhận bảo toàn nguồn/bằng chứng trong phạm vi trên; kết quả VM **29 kết quả của 11 mã ca**, reset lặp, 9 source check/15 snapshot và 1.143 tệp lịch sử vẫn thuộc lượt ngày 28/10 trên `9bf3724` và môi trường đã ghi ở [bảng tuần 2](week-2.md). Không gán thành đã thực thi trên `3f7b877`, không suy rộng bảo toàn mọi dữ liệu VM hoặc mọi checksum repo.

Chưa thực hiện fresh setup/adopt, mount/ancestor, tạo/restore snapshot hoặc VM thứ hai mới; không thay giới hạn của bằng chứng cũ. Quyền đã thống nhất bỏ tiêu chí VM thứ hai ngày 29/10/2026; #27 đã merge tại 0137ae2. Chỉ nghiệm thu trong phạm vi một VM đã ghi, không coi việc bỏ tiêu chí là đã kiểm chứng hai máy. Chưa xác nhận gửi số liệu cho Khanh, chưa duyệt báo cáo/slide PR #23 và chưa chốt tuần 2. Bước tiếp theo: chuẩn bị nội dung bàn giao số liệu đã xác nhận cho Khanh, ghim cả nguồn VM và mốc main sau đối chiếu.
