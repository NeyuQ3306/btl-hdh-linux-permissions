Review bổ sung W2-Q — trợ lý Vương, head 9fbf3f0636ac4bc8d5f984614e78568f09339a01; chỉ đối chiếu delta từ df0099e58e01c55998c04b26d249b24551ee784e.

Kết luận: COMMENT, chưa APPROVE. Chưa thấy lỗi mã thực thi mới; phần bằng chứng setup tạo mới vẫn thiếu đầu vào để nghiệm thu.

Đã xác minh:
- Delta đúng 2 tệp: .gitattributes và docs/plan/w2-q-setup-clone-provenance.md. Không thay mã, test hoặc 5 tệp raw/checksum của lượt clone r02.
- Lấy nguyên byte qua Contents API base64 tại đúng head, đối chiếu 14 Git blob (7 tệp tài liệu/bằng chứng và 7 tệp nguồn). Bảy blob setup/reset/verify/launcher/helper/environment/week1-setup khớp nguồn 05127aa đã review; cả 4/4 SHA256SUMS r02 vẫn khớp. result.txt khớp nhãn trong setup-test.log.
- Thử .gitattributes trong repo tạm: CSV CRLF giữ nguyên byte trong index; script vẫn text/eol=lf. Không stage/renormalize repo hoặc sửa bằng chứng lịch sử.
- Tài liệu bổ sung giải thích rõ test ! -e và test ! -L dưới set -e, getent passwd/group lấy rc ngay sau lệnh, run_check giữ rc của setup/verify; setup không có --adopt-w1. Output cũ phù hợp khối lệnh được chép lại. Đây là giải thích bổ sung từ hội thoại, không phải script/hash/xtrace được máy ghi cùng lượt.

Điểm chưa đủ để approve:
docs/plan/w2-q-setup-clone-provenance.md:67–70 xác nhận không có argv/xtrace và không có findmnt/id trong gói r02. metadata.txt cũng chưa ghi filesystem hoặc danh tính coordinator/root context cùng lượt. Nhãn setup_fresh_exit=0 và verify exit0 không thay các bản ghi đó. Prompt hoặc findmnt được nhắc từ một thời điểm khác không được gán lại thành metadata của r02.

Đầu vào cần Quyền bổ sung:
1. Nếu còn bản ghi gốc đủ truy vết của r02, thêm tệp mới chỉ rõ xuất xứ, thời điểm và liên hệ với lượt r02; giữ nguyên raw/checksum.
2. Nếu không còn, bổ sung đúng một lượt tập trung setup tạo mới và verify trên clone/snapshot cô lập: lưu collector trước khi chạy và hash nguồn; ghi argv/cwd/output/stderr/exit trực tiếp, predicate sandbox vắng kể cả symlink, getent passwd/group, setup không --adopt-w1, id thường/root, OS/kernel/VM/filesystem, manifest và owner/group/mode thư mục sau setup. Giữ cả lượt lỗi. Không xóa account/sandbox trên VM W1 đang dùng, không dựng transcript rồi gọi là bản ghi cũ.

Đã chuẩn bị gói collector mới phía Vương, có guard từ chối sandbox/account/group đã tồn tại và không có bước cleanup/adopt/reset/scenario; 5 kiểm tra guard cô lập đạt, chưa chạy trên clone VM. Hiện chưa có đường truy cập clone sạch được xác nhận, nên không ghi PASS bổ sung. Các test này không phải bằng chứng setup VM.

Giữ nguyên kết quả mount/ancestor, adopt/verify/helper actor thật, reset lặp và launcher shared-dir đã được xác nhận tại 05127aa; không chạy lại vì mã không đổi. Gói r02 là Full Clone đã dọn riêng môi trường demo, không phải Ubuntu cài mới. P/G mới của Vương đã đạt ở nguồn export riêng nhưng không thay bằng chứng setup hoặc nghiệm thu launcher all/nguồn tích hợp. Không merge; các phần tích hợp và bàn giao tiếp theo nằm ngoài lượt review này.
