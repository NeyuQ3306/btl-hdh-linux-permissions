# Chốt nguồn tích hợp W2-W — 28/10/2026

Kết luận: READY_SOURCE. Nguồn tích hợp đã sẵn sàng cho bước chuẩn bị và kiểm chứng runner/launcher trên VM. Không có delta mã/mode trong các phần thực thi đã review. Đây là kiểm tra nguồn tĩnh, chưa nghiệm thu VM, launcher all hoặc 11 ca trên nguồn tích hợp.

## Nguồn và tích hợp

- Repository: https://github.com/NeyuQ3306/btl-hdh-linux-permissions
- Main được kiểm tra qua kết nối GitHub, xác nhận lại cuối lượt lúc 21:13 ngày 28/10/2026 (UTC+7): `9bf372426aa0d9455bad01308d2e48f2c3cdbca6`.
- Root Git tree xác minh độc lập: `fd96a32b471fd51f1da2b9fb09c974f059c8b22f`.
- PR #21 merged: `5bdb03ed7e311fd012adbcdc979fab9111e6764f`, 14:27:02 ngày 28/10 (UTC+7).
- PR #20 merged: `7a668f347acd9cad3a098dce0b5469c64b34e8a8`, 14:52:21.
- PR #22 merged: `9bf372426aa0d9455bad01308d2e48f2c3cdbca6`, 14:53:16.
- Compare #21 merge → main: ahead 2, behind 0, merge-base chính là merge #21. Base PR #22 là merge #20; parent main là merge #20. Các snapshot API và compare được lưu trong `github-snapshots.json`, `github-deltas.json`, `main-final-check.json`.

| Thành phần | Nguồn đã review | So với main (Git blob và mode) |
|---|---|---|
| Phong, toàn bộ demos/shared-dir/ | d938e82b15cfe7d5c1f9540bf88786efb649fe69 | 9/9 tệp giống |
| Quyền, toàn bộ scripts/ | 75e1edc1b07f351da5b4b1f9321e107a29a28989 | 12/12 tệp giống |
| Mốc mã môi trường, toàn bộ scripts/ | 05127aa05a11112d49a1611579036af27d4831b6 | 12/12 tệp giống |
| Việt, toàn bộ demos/private/ và demos/group-share/ | 93c086542e4dbf161b3ce0374dabd395a41d7482 | 10/10 tệp giống |

Các số đếm bao gồm tài liệu/test trong từng thư mục, không chỉ mã chạy. Chi tiết từng path/blob/mode nằm trong `pr20-comparison.json`, `pr21-comparison.json`, `env-comparison.json`, `pr22-comparison.json`. Các helper môi trường và scenario thực thi do đó giữ nguyên byte, gồm environment.py blob da916a1ec723c257e7e1ddac39969174e18518c8, D engine 6020b91807bf0d329fc6dc05900c45ed764d5070, P/G engine 24738b14e05d0f15955d30ef3312f79e6608b079.

## Phân biệt delta đồng bộ và hành vi

- Head #20 hiện là 9ec42d37240d2886ceda94685662a276fdafef21, ahead 2 từ d938e82. Compare bổ sung môi trường Quyền, tài liệu và bằng chứng phụ thuộc; phần Phong vẫn 9/9 tệp giống bản được review.
- Head #22 hiện là 9df2e8d614c8d9ecb6042199a2d03eab134a5460, ahead 3 từ 93c0865. Compare bổ sung môi trường và shared-dir cùng tài liệu/bằng chứng; phần Việt vẫn 10/10 tệp giống.
- Head #21 vẫn là 75e1edc đã approve; main scripts/ cũng giống mốc mã 05127aa. Việc squash/tích hợp đổi SHA commit không làm thay byte các thành phần trên.
- Không phát hiện thay đổi hành vi do delta mã trong phạm vi này. Luồng mới cần kiểm chứng là ba thành phần cùng tồn tại và được launcher điều phối trên một checkout chung: trạng thái, khóa, actor, reset, chuỗi private → group-share → shared-dir và mã thoát/bằng chứng từng phần. Đối chiếu blob không chứng minh luồng đó đã chạy thành công.

## Bản nguồn chuẩn bị và dirty-state

- Workspace gốc giữ HEAD `88d378f24c4ae7f331e9d8c852bfc4520c69a553`, nhánh `test/vuong-main-report-review-20261024`, có thay đổi chưa commit. Không dùng HEAD này làm SHA tích hợp.
- `git fetch origin main` thất bại lần đầu do .git chỉ đọc trong sandbox; lần được cấp quyền thất bại do thiếu đăng nhập HTTPS. Không có lần fetch thành công; origin/main trong workspace vẫn cũ. Không reset, clean, checkout hoặc stash workspace.
- Dùng kết nối GitHub đọc main/tree/blob. `integrated-source/` là export đủ 376 tệp tracked tại main. 334 tệp lấy từ bytes/Git objects cục bộ có hash khớp, 42 path còn lại (36 blob riêng biệt) lấy qua kết nối GitHub. Tất cả 376 Git blob và mode được kiểm tra, cây root tính lại khớp API.
- Snapshot export có các log lịch sử thuộc main, chỉ sao chép nguyên byte; không xem các log này là lượt chạy mới. Chi tiết nguồn tải/SHA256 mỗi path trong `export-manifest.json`.
- Để Git metadata khi chạy VM có thể báo đúng SHA, đã dựng checkout độc lập sạch trong `/tmp/vuong-w2-integrated-9bf3724-00cvooof`. Đây là shallow checkout một commit: tái dựng đúng đối tượng commit có chữ ký gốc và xác minh hash trùng main; không tạo commit giả. `git fsck --full` exit 0; `git status --porcelain` trống. Không có lịch sử parent trong checkout; ancestry kiểm tra qua GitHub, không dùng checkout này cho phân tích lịch sử.
- `checkout.json` ghi đường dẫn, SHA, trạng thái sạch và kết quả fsck. `integrated-main-9bf3724.tar.gz` chứa checkout này cùng .git để dùng trên VM; kiểm tra SHA256SUMS trước khi giải nén vào thư mục riêng. Không chạy bản export lồng trong workspace nếu muốn git metadata chỉ đúng nguồn tích hợp, vì Git có thể dò lên checkout cha cũ.
- Không có overlay mã thực thi. Runner W2-W chưa nằm trong main; chỉ chụp riêng nguyên byte vào `runner-snapshot/tests/automated/`, không chèn vào checkout. Thêm runner/collector ở bước sau phải ghi rõ overlay, hash và dirty-state mới.

## Phần còn cần kiểm chứng

1. Chuẩn bị adapter/collector trong phạm vi kiểm thử Vương để chạy launcher nguồn chung. Runner hiện tại chỉ có `--execute shared-dir|pg`, yêu cầu SOURCE-PROVENANCE.json cho export. P/G validator chỉ nhận đúng 4 path đã pin; không truyền manifest toàn bộ 376 tệp cho adapter này. Chưa có chế độ launcher all, không tự bịa lệnh --execute all.
2. Trên VM Ubuntu đã có snapshot, xác minh nguồn archive/checkout; thu OS/kernel/VM/filesystem, coordinator UID, actor UID/GID/groups, SHA/status và lệnh/output/exit. Dùng coordinator thường có sudo; thao tác quyền dưới actor thật.
3. Kiểm chứng launcher private và group-share, rồi launcher all trên cùng nguồn; kết hợp reset → reset → chạy lại để quan sát trạng thái và tính lặp. Tổ chức lượt có mục đích chung, tránh chạy riêng thêm D/P/G chỉ để tổng hợp. Giữ nguyên setup/reset/launcher/scenario của chủ phần.
4. Đối chiếu đủ 11 ca ở lượt all qua bằng chứng danh tính/errno/trạng thái/CSV/checksum và nguồn chung; không lấy exit 0 của launcher làm đủ bằng chứng. Thu anchor/bảo toàn trong phạm vi đo rõ ràng; giữ log cả lượt thất bại.
5. D/P/G và guard đã đạt tiếp tục được dẫn là bằng chứng lịch sử từ nguồn đã review. Không chạy lại toàn bộ unit/regression, setup fresh hoặc mount/ancestor nếu không có thay đổi liên quan. Không thêm VM thứ hai vào phạm vi hiện tại.

Trạng thái kiểm chứng tích hợp hiện tại: **NOT_RUN** cho launcher private, group-share, all, reset/chạy lặp trên SHA chung và nghiệm thu 11 ca nguồn chung. Chưa ghi actual/exit_code/evidence_path cho các ca này. Kết quả cũ D/P/G không bị sửa hay gán lại SHA.

## Bảo toàn và kiểm tra hồ sơ

`workspace-before.json` ghi HEAD/nhánh/status cùng SHA256 và mode của 560 tệp tracked/untracked không bị ignore có mặt trước thao tác. `workspace-preservation.json` kiểm tra lại chúng và xác nhận chỉ thêm thư mục hồ sơ này. Phạm vi bảo toàn không bao gồm mọi tệp ignored trên máy. `verification.json` ghi kiểm tra toàn bộ export/checkout, root tree, SHA/dirty-state và hash runner snapshot; `SHA256SUMS` phủ các tệp hồ sơ trừ chính nó. Không thực thi setup/reset/scenario, không push hoặc mở PR.

## Câu lệnh cho bước tiếp theo

Hãy thực hiện bước 2 — kiểm chứng runner/launcher W2-W trên VM, dựa trên /home/vuong/btl-hdh-cgroups-v2/results/raw/dai-vuong/20261028-integrated-source-audit-r01/assessment.md. Dùng nguồn tích hợp đã chốt 9bf372426aa0d9455bad01308d2e48f2c3cdbca6 và archive integrated-main-9bf3724.tar.gz trong cùng hồ sơ; xác minh checksum, SHA, blob và dirty-state trước chạy. Chỉ bổ sung adapter/collector cần thiết trong phần kiểm thử của Vương để hỗ trợ launcher private/group-share/all và reset → chạy lặp; runner hiện chưa có --execute all, không sửa mã của Quyền/Việt/Phong. Giữ runner overlay riêng và ghi provenance/hash chính xác. Tận dụng lượt launcher all để đối chiếu đủ 11 ca nguồn chung, giữ kết quả D/P/G và guard cũ với nhãn tái sử dụng, không chạy lại toàn bộ review/kiểm thử đã đạt. Chạy trên VM có snapshot bằng coordinator thường và actor thật, thu đầy đủ identity/errno/state/CSV/checksum; chưa chạy hoặc thiếu bằng chứng giữ NOT_RUN. Nếu phiên này chưa truy cập được VM hoặc sudo tương tác, hoàn thiện và kiểm tra gói chạy trước, rồi cung cấp đúng lệnh để tôi chạy trên VM và chờ log; không giả lập PASS. Bảo toàn workspace/log cũ, chưa push hoặc mở PR. Cuối báo cáo viết sẵn câu lệnh cho bước tiếp theo phù hợp với kết quả thực tế.
