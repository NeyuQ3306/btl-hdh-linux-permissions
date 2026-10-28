# W1-W — Đối chiếu nguồn tích hợp cuối ngày 25/10/2026

**Xác nhận tính liên tục của nguồn tại main `af9a505d2c0c9ae5b6f3486034de9c5584ff881d`.**
Không phát hiện thay đổi hành vi cần thêm lượt VM. Không chạy scenario mới,
không tạo PASS thực nghiệm mới, không tuyên bố tuần 1 cả nhóm hoàn tất.

## Nguồn và phương pháp

- [Main ghim](https://github.com/NeyuQ3306/btl-hdh-linux-permissions/commit/af9a505d2c0c9ae5b6f3486034de9c5584ff881d).
  [merge-status.json](merge-status.json) xác nhận #15, #10, #17 đã merge;
  [compare-dccdee4.json](compare-dccdee4.json) ghi đầy đủ 3 commit/53 tệp thay đổi
  sau nguồn guard. Không có thay đổi demos/, scripts/ hoặc docs/interface.md.
- [main-tree.json](main-tree.json) lưu path/mode/blob SHA của 254 tệp trên main,
  lấy qua connector GitHub với SHA ghim, recursive tree không bị cắt.
  Dựng bản nguồn riêng bằng Git blob local; tải blob thiếu qua connector và xác minh
  lại Git SHA-1 theo header blob cùng byte nội dung, không dựa vào HEAD local.
- [metadata.json](metadata.json) ghi thời điểm, HEAD/status local và phương thức.
  Git HTTPS thiếu credentials; không gọi HEAD local là main đã kiểm chứng.
  Bản nguồn 254 blob đã được kiểm tra trước sửa tài liệu W1-W; khi tái lập,
  audit kiểm tra 252 blob và bỏ qua hai tài liệu bàn giao sống được PR này sửa.

## Đối chiếu và quyết định chạy lại

| Phạm vi | Kết quả / quyết định |
|---|---|
| Private, shared-dir | Nguyên byte nguồn 11 ca 21/10; không có phần thay đổi để chạy lại |
| Group-share | Nguyên byte manual lượt guard 24/10; chỉ chuyển lệnh ghi vào khối root so với nguồn 11 ca; G01–G03 không đổi |
| Setup, verifier | Nguyên byte nguồn W1-Q 2d91c39 |
| Interface | Chỉ câu tiến độ cuối thay đổi; hợp đồng user/group/path/mode/manifest không đổi |
| evidence.py, fixtures.py, peer_state.py, replay_handoffs.py | Nguyên byte execution-source lượt 11 ca |
| verify_main_report.py | Nguyên byte runner của lượt guard 4 ca |
| Tài liệu #10/#15 | Không đổi nguồn thực thi; tiến độ thuộc Quyền còn mô tả trạng thái trước merge, cần Quyền cập nhật |

[audit.json](audit.json) ghi blob từng cặp và output 14 kiểm thử helper;
[interface.diff](interface.diff), [group-share-vs-historical.diff](group-share-vs-historical.diff)
ghi chênh lệch đầy đủ. 26 Bash block manual, 3 tệp Bash, 7 tệp Python đều đạt kiểm tra
cú pháp; 6 manifest checksum lịch sử khớp. Không thay thế bằng chứng quyền trên VM.

Nguồn 11 PASS: W1-Q `2d91c39`, Việt `4a56506`, Phong `79c3309`, HEAD local
`4d91643` dirty; run [21/10](../20261021-231610-manual-r01/README.md).
Nguồn 4 PASS guard: main `dccdee4`, HEAD local `2eceba3` dirty;
run [24/10](../20261024-094838-main-report-r01/result.csv), manual blob
`5c2c07d5497a44a200248e226e2beb10a7b38e45`.
Không gọi đây là 15 ca hoặc lượt 11 ca mới trên af9a505. Không cần chạy lại setup,
xóa report.txt, hoặc chạy helper replay snapshot cũ để xác nhận main mới.

## Tái lập kiểm tra nguồn

Từ gốc checkout PR này, chạy lệnh sau; chỉ đọc nguồn, chạy kiểm thử helper/cú pháp
và ghi audit.json/interface.diff vào thư mục mới, không gọi sudo/scenario:

```bash
python3 results/raw/dai-vuong/20261025-main-integration-audit-r01/audit.py --output /tmp/w1-source-audit-rerun-01
```

Nếu lưu lại output tái lập, dùng thư mục mới và giữ nguyên bằng chứng đã bàn giao.
Thay đổi main sau SHA ghim phải được đối chiếu lại; kết luận không tự mở rộng sang SHA mới.

## Lời xác nhận để Vương gửi Quyền

> Quyền ơi, mình đã đối chiếu nguồn main af9a505d2c0c9ae5b6f3486034de9c5584ff881d
> sau khi merge #10/#15/#17. Manual private/shared-dir, setup/verifier và helper
> giữ nguyên nguồn đã kiểm chứng; group-share khớp manual của lượt 4 ca guard ngày
> 24/10. Không có thay đổi hành vi cần thêm lượt VM. 11 PASS ngày 21/10 và 4 PASS
> guard ngày 24/10 giữ đúng nguồn và dirty-state lịch sử, không phải lượt chạy mới
> trên main cuối. Mình đã bổ sung kết luận/bằng chứng đối chiếu để Việt/Phong review;
> sau khi PR đủ review và tích hợp, nhờ Quyền cập nhật tài liệu tiến độ cùng biên bản
> chốt theo điều kiện của nhóm. Đây là xác nhận nguồn phần W1-W, chưa thay kết luận
> chốt tuần 1 của cả nhóm.

Đây là bản soạn sẵn, chưa gửi tin nhắn cho Quyền. Việt/Phong review kết luận và
phạm vi nguồn; Quyền tích hợp và cập nhật tài liệu mình phụ trách; Khanh trích đúng
nguồn bằng chứng. Log/snapshot/checksum lịch sử được giữ nguyên.
