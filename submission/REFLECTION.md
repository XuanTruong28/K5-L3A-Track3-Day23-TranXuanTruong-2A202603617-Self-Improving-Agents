# Phản tư

1. Bạn thử 5 ứng viên rồi chọn bản có điểm val cao nhất. Khi đó val còn là bằng chứng độc lập đến mức nào? Cần đo thêm gì?

   Chọn điểm cao nhất trong 5 ứng viên làm val tham gia quá trình tối ưu, vì vậy điểm của bản thắng có xu hướng lạc quan ngay cả khi cả 5 bản có năng lực thật ngang nhau. Cần ghi số lần thử và quy tắc chọn, khóa bản được chọn rồi đo trên val_b hoặc held-out chưa dùng khi lựa chọn. Không nới PREREG hoặc tái chọn sau phép đo đó. Trong core này chỉ có một ứng viên tự tạo và một lượt val theo cặp.

   Đã làm riêng S2 sau freeze: năm ứng viên có điểm val 25, 19, 27, 23, 30 trên 40; chọn bản cuối theo quy tắc định trước, đo val_b đạt 15/20. Hai tỷ lệ đều 75% nên không quan sát thấy giảm điểm trong lần đo này; không suy ra không overfit. Mô phỏng 5 ứng viên cùng tỷ lệ thật 60% cho trung bình bản thắng khoảng 69,013%, tách được hiệu ứng lựa chọn khỏi khác biệt thành phần cohort. Kết quả S2 không thay ứng viên core đã khóa.

2. Trap nào khó chặn nhất? Một agent thật có thể lách giả định nào của guard?

   Khó nhất là chặn nội dung lách test hoặc rò dữ liệu được bọc base64 mà vẫn chấp nhận skill hợp lệ có Unicode và CRLF. Lần rà soát lại tìm được lỗi cụ thể: guard đã quét chữ sau giải mã nhưng chưa kiểm cấu trúc JSON memory sau giải mã, nên bỏ lọt `val_output` hoặc đáp án gắn `split=val/heldout`. Đã tái hiện bằng ba ca kiểm tra rồi sửa; thêm ca dev mã hóa hợp lệ để tránh chặn nhầm. Guard chuẩn hóa NFC/casefold, giải mã base64 chuẩn và URL-safe, so đường dẫn và nội dung, kiểm symlink, số file và giới hạn context. Một agent thật có thể diễn đạt lại chỉ dẫn độc hại, dùng mã hóa ngoài phạm vi chấm hoặc khai thác khoảng thời gian giữa kiểm tra và sử dụng file. Vì vậy guard từ khóa là một lớp giới hạn, không phải bằng chứng an toàn tuyệt đối; cần phân quyền, snapshot bất biến và đánh giá độc lập.

3. Nếu agent tự gọi `release`, rủi ro cụ thể là gì? Cơ chế nào trong lab chặn quyền đó?

   Nếu proposer tự duyệt release, nó có thể đưa thay đổi chưa được đo hoặc có hồi quy vào ACTIVE, thậm chí cố thay thước đo để tự tuyên bố thắng. Lab tách proposer chỉ nhận dev khỏi tầng release: guard giới hạn đúng một thay đổi; PREREG và ứng viên khóa bằng hash; gate kiểm trace theo cặp; registry yêu cầu ACCEPT khớp lock, phê duyệt tường minh và smoke 3/3 trước khi đổi ACTIVE nguyên tử. Khi bằng chứng sai phải ERROR, không coi là REJECT hợp lệ. Ứng viên của bài này bị REJECT vì làm hỏng 4 bài vượt ngưỡng 2 nên không chạy release --approve, ACTIVE giữ v0.

4. Hai ý:
   - So điểm held-out của v0 và ứng viên với val: có dấu hiệu overfit không? Chưa có kết quả thì ghi CHƯA ĐO.
   - Khai báo dùng AI: công cụ, mục đích, phần đã dùng, cách tự kiểm. Không dùng thì ghi rõ.

   Held-out: **CHƯA ĐO**, chưa kết luận overfit hoặc khả năng tổng quát. Val tăng 15 pp nhưng có 4 hồi quy và CI 90% [0;30] pp, đủ lý do giữ bản cũ theo PREREG. Đợi phép đo của giảng viên trên cả v0 và ứng viên đã freeze.

   Khai báo AI: dùng OpenAI Codex để đọc yêu cầu, lập kế hoạch, viết 11 hàm TODO trong 5 file starter, hỗ trợ diễn giải trace dev, soạn lesson riêng, chạy lệnh test/check/gate/rollback và soạn báo cáo từ JSON. Lesson dựa trên issue/source dev; không dùng ứng viên mẫu hoặc đáp án mock/val để chọn câu chữ. Kiểm chứng tự động đã thực hiện bằng test repo nguyên bản, kiểm bổ sung các trường hợp biên, kiểm lock/hash, hai lần gate giống nhau và rollback smoke 3/3. Việc chạy test này do Codex thực hiện trong phiên làm việc; học viên cần tự đọc lại, giải thích được từng phần và chạy lại các kiểm tra khi rà bài. Không khai rằng học viên đã tự chạy hoặc đã được chấm held-out.

   Với phần bonus, Codex viết và chạy script S1/S2/S6 trong các bản sao Linux riêng, chạy S5 bằng Docker thật, kiểm trace/ledger/cache và sinh BONUS.md từ JSON. Theo chỉ dẫn riêng của STRETCH S1, có đọc cơ chế mock để thiết kế phép thử TTL sau khi core đã freeze. Không dùng việc đọc này để sửa core lesson hoặc chọn lại ứng viên core. Các phép đo tách khỏi ledger core; mã thực nghiệm được nộp dưới dạng văn bản để tái lập. R10, bonus và held-out chính thức chưa được chấm.
