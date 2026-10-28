# Quyền thư mục và sticky bit

Người phụ trách: Thế Phong.

## 1. Phân biệt quyền tệp và thư mục

| Quyền | Tệp thông thường | Thư mục |
|---|---|---|
| r | Đọc nội dung | Đọc danh sách tên |
| w | Ghi nội dung | Thay đổi các mục trong thư mục |
| x | Cho phép thực thi nếu định dạng phù hợp | Đi qua/tìm kiếm mục theo tên |

Tạo, xóa và đổi tên mục trong thư mục thông thường cần w+x.
Truy cập một tệp theo đường dẫn cần x trên các thư mục cha,
đồng thời cần quyền phù hợp trên chính tệp.

## 2. D01: vì sao tệp 0644 vẫn không đọc được?

readme.txt có mode 0644 nên Bob có quyền đọc nội dung.
Nhưng traversal mode 0760 cho nhóm rw mà thiếu x.
Bob vì vậy không truy cập được tệp dù biết chính xác tên.
Đổi traversal sang 0770 bổ sung x; Bob đọc được mà không đổi quyền tệp.

## 3. D02: vì sao Bob xóa được tệp Alice?

Xóa tệp là gỡ một tên khỏi thư mục chứa nó.
Trong demo, shared thuộc root:hdperm_team, mode 0770.
Bob thuộc nhóm nên có w+x trên shared và xóa được alice.txt.

Quyền 0644 của alice.txt không cho Bob ghi nội dung,
nhưng không tự bảo vệ tên tệp khỏi bị xóa khỏi thư mục.

rm có thể hỏi xác nhận khi tệp không cho người gọi ghi.
rm -f bỏ câu hỏi này, không cấp thêm quyền.
Phải kiểm tra tệp đã mất; rm trả 0 chưa đủ chứng minh đã xóa.

## 4. D03: tác dụng của sticky bit

Đổi shared từ 0770 sang 1770 bổ sung sticky bit.
Trên Linux, ngoài quyền thư mục thông thường, xóa/đổi tên mục
còn xét chủ tệp, chủ thư mục hoặc đặc quyền phù hợp.

Trong demo:
- shared thuộc root.
- alice.txt thuộc Alice.
- Bob không sở hữu tệp hoặc thư mục và không có đặc quyền.

Vì vậy Bob bị chặn xóa/đổi tên alice.txt.
Cần kiểm tra tệp gốc còn, tên mới không có và SHA-256 không đổi.

Mode 1770 thường hiển thị drwxrwx--T.
T viết hoa vì others không có x; sticky vẫn đang bật.

## 5. D04 và giới hạn

Bob sở hữu bob.txt nên vẫn đổi tên/xóa được tệp này khi có w+x
trên shared. Sticky không cấm mọi thao tác trong thư mục.

Sticky không tự ngăn sửa nội dung tệp: nếu quyền tệp cho Bob ghi,
Bob vẫn có thể sửa nội dung dù không được xóa/đổi tên.

Chủ thư mục hoặc tiến trình có đặc quyền phù hợp có thể thao tác
với tệp người khác. Vì vậy shared phải thuộc root và các phép thử
phải chạy bằng user thường; không thử dưới danh tính root.

Shell nologin chặn đăng nhập shell thông thường, không cản quản trị viên
chạy lệnh chỉ định bằng sudo -u USER -- command.

## 6. Lưu ý tái hiện

- D03 phải tạo lại alice.txt sau khi D02 xóa.
- Không ghi đè fixture chưa rõ nguồn gốc.
- Không dùng chmod -R 777 để sửa lỗi.
- Không chạy thử trên thư mục Windows chia sẻ.
- Ghi id, quyền/chủ sở hữu, lệnh, exit code và trạng thái sau thao tác.
- Các kết quả bị từ chối đúng dự kiến là PASS nếu trạng thái tệp đúng.
- Log lần đầu và lần chạy lại được giữ nguyên, giải thích trong notes.md.

Hướng dẫn tái hiện: demos/shared-dir/manual.md.
Bằng chứng: results/raw/the-phong/20261021-130044-shared-dir-r01/.
