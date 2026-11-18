# Bàn giao W3 của Quyền cho Khanh

## Phạm vi và nguồn

- Candidate đã được Vương kiểm: `2d8a6e7b27c13ebca79266b730fd53e378a14763`.
- PR tích hợp: [#31](https://github.com/NeyuQ3306/btl-hdh-linux-permissions/pull/31). Tra SHA head hiện hành ở PR; chưa dùng head PR làm SHA main cuối.
- Bản sửa cache đặt `sys.dont_write_bytecode = True` trước import environment.py tại private/scenario.py; group-share dùng chung phần này.
- Cập nhật hiện tại chỉ đồng bộ tài liệu, không đổi scripts/demos hoặc tạo thêm kết quả PASS.
- [Bằng chứng Vương](https://github.com/NeyuQ3306/btl-hdh-linux-permissions/pull/31#issuecomment-6789348059), [review Phong](https://github.com/NeyuQ3306/btl-hdh-linux-permissions/pull/31#pullrequestreview-5855109300), [review P/G được giao](https://github.com/NeyuQ3306/btl-hdh-linux-permissions/pull/31#pullrequestreview-5867851872).
- Ngày 18/11/2026, Quyền xác nhận slide hoàn tất và chỉ định merge PR #31, không chờ Vương xác nhận thêm. SHA demo được chốt là SHA commit squash merge PR #31; giá trị đầy đủ được ghi ở mô tả PR sau merge.
- Slide chính thức: [PPTX W3-20261118-r01](../slides/SLIDE_BTL_HDH_6_PHUT.pptx), gồm 7 slide chính và 2 phụ lục.

## Phân công buổi báo cáo

Trình bày 6 phút, tiếp theo vấn đáp 4 phút. Quyền làm slide, không cần DOCX. Vương giới thiệu, giải thích lệnh dùng chung và nói demo 1. Quyền nói demo 2–3 và kết luận. Khanh chạy toàn bộ lệnh trên máy/VM của Khanh, chờ output và giữ màn hình cho người nói.

Không yêu cầu kiểm máy thứ hai, ba lượt tổng duyệt hoặc kiểm VM dự phòng/restore. Không cần chạy lại toàn bộ regression chỉ để hoàn thiện đóng gói.

## Lấy đúng bản sau merge

Quyền lấy SHA main thực tế sau squash merge từ trang PR, đối chiếu nguồn scripts/demos với candidate rồi gửi Khanh. Không dùng `main` đang thay đổi thay cho SHA đã bàn giao.

Trên máy Khanh, thực hiện trong repo đã có remote đúng. Thay giá trị SHA trước khi chạy:

```bash
W3_FINAL_SHA='THAY_BANG_SHA_MAIN_DA_CHOT'
git fetch origin
git show --no-patch --format=fuller "$W3_FINAL_SHA"
git worktree add --detach ../hdh-demo-final "$W3_FINAL_SHA"
cd ../hdh-demo-final
git rev-parse HEAD
git status --short
```

Nếu đường dẫn worktree đã tồn tại, giữ lại và chọn đường dẫn mới. Không dọn bằng reset --hard hoặc xóa log cũ.

## Chuẩn bị máy Khanh trước giờ trình bày

Dùng tài khoản quản trị thường và dữ liệu trên đĩa Linux. Chưa có môi trường demo thì setup theo README; đã có account/sandbox thì đọc hướng dẫn adopt, không chạy setup mới tùy tiện.

```bash
bash scripts/check.sh
sudo bash scripts/verify.sh
sudo -v
sudo -n -v
```

Verify xác nhận môi trường, không thay kết quả scenario. Chỉ tiếp tục khi các bước chuẩn bị thành công. Xác thực sudo trong chính Terminal chạy demo; nếu hết phiên, xác thực lại trước lượt tiếp theo.

## Lệnh demo và điểm giữ output

Chạy launcher bằng user điều phối thường, không thêm sudo trước run_demo.sh:

```bash
bash scripts/run_demo.sh private
bash scripts/run_demo.sh group-share
bash scripts/run_demo.sh shared-dir
```

Chạy từng lệnh theo tín hiệu người nói và chờ kết thúc trước lệnh tiếp theo. Private giữ P01–P04; group-share giữ G01–G03; shared-dir giữ D01–D04. [Kịch bản](../demo-script.md) mô tả output cần giải thích. Ứng dụng thực tế chỉ nói nếu còn thời gian trong 6 phút.

Sau lượt chạy, khi không còn demo hoạt động:

```bash
sudo bash scripts/reset.sh
sudo bash scripts/verify.sh
```

Giữ log mỗi lượt. Nếu lỗi, ghi nguyên lệnh, output/stderr, SHA và đường dẫn log; gửi Vương xem phần bị ảnh hưởng. Không chạy sender hoặc công cụ fault injection trong buổi báo cáo.

## Các đầu ra còn cần điền trước nộp

| Đầu ra | Trạng thái |
|---|---|
| SHA bàn giao | Dùng SHA commit squash merge PR #31, được ghi ở mô tả PR sau merge |
| Slide W3 của Quyền | W3-20261118-r01, Quyền xác nhận hoàn tất ngày 18/11/2026 |
| Demo/video Khanh | Chờ đối chiếu cùng SHA và link có quyền xem |
| Kết luận toàn W3 | Chưa suy ra từ chốt slide/tích hợp; VM Khanh và video vẫn cần bàn giao |

Không yêu cầu tạo DOCX. Các bản PDF/ZIP slide cũ không tự trở thành bản W3 mới chỉ vì cập nhật kế hoạch.
