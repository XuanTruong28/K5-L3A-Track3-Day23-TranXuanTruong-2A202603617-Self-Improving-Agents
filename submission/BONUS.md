# Bằng chứng bonus S1, S2, S5, S6

Bài core đạt 85/85 điểm tự động công khai. R10 tối đa 15 điểm do giảng viên chấm. Các thí nghiệm dưới đây có bằng chứng để đề nghị tổng cộng 10 điểm bonus; bonus chưa được chấm chính thức. Điểm cuối theo rubric là min(100, core + bonus), không cộng vượt 100.

| Phần | Điểm bonus đề nghị | Bằng chứng chính |
|---|---:|---|
| S1: memory có TTL | 3 | results/s1_memory.json |
| S2: chọn trong 5 ứng viên | 3 | results/s2_search.json |
| S5: sandbox Docker | 2 | results/s5_sandbox.json |
| S6: độ ổn định và drift | 2 | results/s6_reliability.json |

## S1 — Memory theo family và TTL

Memory có family, created_at, ttl (giây), id và lesson. Retrieval chỉ lấy đúng family và thỏa created_at ≤ now < created_at + ttl. Thời gian được mô phỏng có chủ đích từ 2026-12-02 sang 2026-12-09; policy cũ tạo ngày 2026-12-01 hết hạn sau 7 ngày, các bài học còn phù hợp giữ 30 ngày.

Bốn cách diễn đạt policy cũ được cố định trước phép đo và công bố đầy đủ. Policy cũ cố tình áp quy tắc luôn báo lỗi cho input rỗng, trái với contract pagination của drift. Đây là thử nghiệm kiểm soát để kiểm tra việc loại memory cũ, không phải bài học dùng cho core.

| Biến thể | Drift trước TTL | Drift sau TTL | Số bài đổi kết quả |
|---|---:|---:|---:|
| 0 | 1/6 | 2/6 | 1 |
| 1 | 1/6 | 1/6 | 0 |
| 2 | 2/6 | 2/6 | 0 |
| 3 | 1/6 | 1/6 | 0 |

Ví dụ `drift-paginate-031bd33a6d`: trượt → đạt, tag trước là `edge_bounds`. Các family khác không nhận memory pagination.

Giới hạn: chỉ sáu bài drift tổng hợp; ba biến thể không thay đổi kết quả. Mock phụ thuộc nội dung lẫn hash cấu hình, nên thay memory đồng thời thay hash. Không suy rộng mức cải thiện này thành quan hệ nhân quả trong hệ thống production. Chỉ trong S1, sau khi core đã freeze, có tham khảo cơ chế mock theo hướng dẫn STRETCH; không sửa lesson/ứng viên core.

## S2 — Chọn ứng viên và kiểm val_b

Năm lesson được định nghĩa từ issue dev trước khi chạy val. Mọi ứng viên qua guard và chỉ đổi một file prompt. Chọn số bài đạt cao nhất trên val; hòa thì chọn tên nhỏ nhất theo thứ tự từ điển. Chỉ đo val_b cho bản thắng, không tạo lại ứng viên sau khi biết điểm.

| Ứng viên | Val đạt | Tỷ lệ |
|---|---:|---:|
| a_batch | 25/40 | 62.5% |
| b_window | 19/40 | 47.5% |
| c_dedupe | 27/40 | 67.5% |
| d_batch_window | 23/40 | 57.5% |
| e_all_three | 30/40 | 75.0% |

Bản thắng: `e_all_three`; val_b đạt 15/20 (75.0%). Chênh lệch val − val_b của bản thắng là 0.0 pp.

Mô phỏng tools/winners_curse.py (5000 lượt, 5 ứng viên, mỗi ứng viên 40 bài, tỷ lệ thật 60.0%) cho tỷ lệ bản thắng trung bình 69.013%. Đây là minh họa thiên lệch chọn bản tốt nhất.

Ở dữ liệu thực nghiệm này, val và val_b có tỷ lệ bằng nhau: không quan sát thấy giảm điểm sau lựa chọn. Điều đó không chứng minh không overfit, vì hai tập nhỏ, khác thành phần và mock tất định. Không dùng bản thắng S2 để thay ứng viên core đã khóa.

## S5 — Docker và subprocess

Fixture cấp sẵn đã chạy thật bằng Docker và subprocess: Docker passed=True, subprocess passed=True, match=True. Cả hai không timeout và không error.

Dùng nguyên compose frozen, project t3d23: network none, read-only root, memory 256 MiB, pids 64, user 1000:1000, cap_drop ALL, no-new-privileges, tmpfs /work; không mount checkout hay key. Đã chạy down thành công. Phiên bản engine, effective compose, log chạy và cleanup nằm trong results/stretch/s5/.

## S6 — Ba lượt val độc lập

Mỗi lượt là workspace mới, không dùng cache chung, chạy cả v0 và ứng viên v1 đã khóa theo cặp. Không đổi model/seed/config. Mỗi trace gồm 40 tác vụ.

| Nhánh | pass@3 | pass^3 |
|---|---:|---:|
| v0 | 50.0% | 50.0% |
| v1 | 65.0% | 65.0% |

Chuỗi minh họa cấp sẵn 94% → 91% → 84% → 79%, ngưỡng 85%, phát cảnh báo ở tuần 3, 4. Đây không phải dữ liệu production đo theo tuần.

Mock tất định nên pass@3 bằng pass^3. Ba lượt xác minh tính lặp lại, không đánh giá nhiễu của model live. Các phép so gate trên ba lượt vẫn REJECT giống core; không release bản bị từ chối.

## Tái lập, cô lập và chấm điểm

Đã kiểm độc lập trace, guard, TTL, cách chọn winner, reliability, sandbox và liên kết ledger/cache. Tổng 508 lượt mock stretch, chi phí 0 USD. S1/S2/S6 có usage và cache riêng dưới results/stretch; ledger, trace, PREREG, ứng viên, lock, rollback và FREEZE core giữ nguyên hash. Xem results/bonus_verification.json và results/stretch/core-preservation.json.

Mã thí nghiệm lưu ở results/stretch/run-bonus.py.txt, run-s5.py.txt và verify-bonus.py.txt. Chép vào .work/ để chạy; run-bonus và verify-bonus dùng Python 3.12 Linux/WSL, run-s5 đã được chạy bằng Python 3.12 trên Windows với Docker Desktop. Thử lại trên bản sao repo; đặt STRETCH_OUT=.work/bonus-rerun cho run-bonus để dùng thư mục đầu ra mới. Các tệp tổng kết vẫn được tạo trong results của bản sao. Không chạy lại thí nghiệm lên ledger core.

S3 và S4 chưa làm: lần lượt cần API OpenRouter và quyền dùng Claude Code. Bốn phần đã có bằng chứng đề nghị đủ trần bonus 10, nên không cần phát sinh API trả phí. Giảng viên quyết định điểm bonus và R10; không coi kết quả công khai là điểm cuối chính thức.
