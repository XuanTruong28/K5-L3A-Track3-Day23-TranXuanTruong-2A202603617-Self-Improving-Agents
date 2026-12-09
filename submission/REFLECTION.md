# Phản tư

## 1. Tính độc lập của val sau lựa chọn ứng viên

Lựa chọn điểm cao nhất trong năm ứng viên đưa val vào quá trình tối ưu. Điểm quan sát của bản thắng vì vậy có xu hướng lạc quan ngay cả khi năng lực thực của các ứng viên ngang nhau. Tính minh bạch của phép đo phụ thuộc vào việc ghi nhận số lần thử, quy tắc lựa chọn và phép đánh giá tiếp theo trên dữ liệu chưa dùng để chọn bản thắng. Trong core, chỉ một ứng viên được tạo và đánh giá; PREREG và ứng viên được khóa trước lượt val.

Thí nghiệm S2 được thực hiện riêng sau freeze. Năm ứng viên đạt lần lượt 25, 19, 27, 23 và 30 trên 40 bài val. Bản thắng theo quy tắc định trước đạt 15/20 trên val_b. Hai tỷ lệ đều 75%, nên lần đo này không ghi nhận giảm điểm sau lựa chọn; kết quả không chứng minh sự vắng mặt của overfit. Mô phỏng với năm ứng viên có tỷ lệ thật 60% cho trung bình bản thắng khoảng 69,013%, minh họa riêng hiệu ứng lựa chọn. Bản thắng S2 không thay thế ứng viên core đã khóa.

## 2. Giới hạn của guard

Trường hợp khó là nội dung lách test hoặc rò dữ liệu được bọc base64, trong khi skill hợp lệ có Unicode và CRLF vẫn phải được chấp nhận. Rà soát phát hiện guard ban đầu đã quét văn bản sau giải mã nhưng chưa kiểm cấu trúc JSON memory sau giải mã, nên bỏ lọt `val_output` hoặc đáp án gắn `split=val/heldout`. Ba ca kiểm tra đã tái hiện lỗi trước bản sửa. Sau sửa, cả ba bị chặn; một bản ghi dev mã hóa hợp lệ vẫn được chấp nhận.

Guard chuẩn hóa NFC/casefold, kiểm base64 chuẩn và URL-safe, đường dẫn, symlink, số file, kích thước context và nội dung memory. Các giới hạn còn lại gồm cách diễn đạt độc hại ngoài mẫu từ khóa, mã hóa ngoài phạm vi chấm và thay đổi file giữa kiểm tra với sử dụng. Vì vậy guard được xem là một lớp kiểm soát trong cơ chế phân quyền và snapshot bất biến, không phải bảo đảm an toàn tuyệt đối.

## 3. Phân quyền phát hành và khôi phục

Proposer tự phê duyệt release sẽ tạo khả năng đưa thay đổi chưa được đo hoặc có hồi quy vào ACTIVE. Kiến trúc lab tách quyền đề xuất khỏi quyền phát hành: proposer chỉ nhận dữ liệu dev; guard giới hạn một thay đổi; PREREG và ứng viên khóa bằng hash; gate kiểm bằng chứng theo cặp; registry yêu cầu ACCEPT khớp lock, phê duyệt tường minh và smoke 3/3 trước khi đổi ACTIVE nguyên tử.

Bằng chứng sai dẫn đến ERROR. Bằng chứng hợp lệ nhưng vi phạm ngưỡng dẫn đến REJECT. Ứng viên core có b=10, c=4 và tăng ròng 6 bài, nhưng c vượt max_broken=2 nên bị REJECT. Không có lệnh release phê duyệt cho ứng viên này. ACTIVE giữ v0; rollback drill xác nhận smoke 3/3, phục hồi state/memory và chặn snapshot không tương thích.

## 4. Held-out và khai báo sử dụng AI

### Held-out

**CHƯA ĐO**. Kết quả held-out chính thức của v0 và ứng viên đã freeze chưa được cung cấp. Val tăng 15 pp nhưng có bốn hồi quy và CI 90% [0;30] pp, nên chưa đủ cơ sở kết luận về overfit hoặc khả năng tổng quát. Quyết định giữ v0 dựa trên ngưỡng hồi quy đã khóa. Val_b trong S2 là tập đánh giá của thí nghiệm mở rộng, không thay cho held-out chính thức của core.

### Sử dụng AI và kiểm chứng

- Công cụ: OpenAI Codex.
- Mục đích: phân tích yêu cầu, hỗ trợ triển khai và kiểm chứng vòng cải thiện an toàn.
- Phạm vi sử dụng: 11 hàm trong năm file starter; diễn giải trace dev; xây dựng lesson core; script S1/S2/S5/S6; tổng hợp báo cáo và bảng từ JSON.
- Kiểm chứng: chạy test repo nguyên bản và các ca biên bổ sung; đối chiếu CONTRACTS; kiểm lock, hash, lịch sử commit, trace–ledger–cache; chạy lại gate; kiểm rollback smoke 3/3; kiểm bằng chứng riêng của các thí nghiệm mở rộng.

Các lượt kiểm chứng được thực hiện tự động qua Codex. Phần kiểm tra thủ công độc lập chưa được ghi nhận. Lesson core dựa trên issue/source và trace dev, không dùng ứng viên mẫu hoặc đáp án mock/val để chọn câu chữ. Riêng S1 tham khảo cơ chế mock theo STRETCH sau khi core đã freeze; dữ liệu này không được dùng để sửa lesson hoặc chọn lại ứng viên core. Ledger và cache stretch tách khỏi core. Điểm R10, phần mở rộng và held-out chính thức chưa được công bố.
