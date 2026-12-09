# Báo cáo quyết định

## Điều kiện đo

| Mục | Ghi nhận |
|---|---|
| Mode và model thực dùng | Core chạy offline ở mode `mock`, tên model cấu hình `qwen/qwen3-coder-30b-a3b-instruct`, seed `2311`. Tên model chỉ là metadata của lượt mock: không gọi API, không huấn luyện hoặc tải trọng số model. Python 3.12.16 trên Ubuntu WSL, pytest 8.4.2, dependency cài đúng hash của `requirements.lock`. |
| Lý do chọn ngưỡng trước val | Khóa ngưỡng mẫu trước khi tạo ứng viên: tăng ròng ≥4/40 bài (+10 pp), làm hỏng tối đa 2 bài, không hỏng bài protected và không có critical; tăng token ≤20%. Đây là mức cải thiện có ý nghĩa vận hành nhưng vẫn giới hạn hồi quy và chi phí. Không dùng p làm điều kiện release vì cohort chỉ có 40 bài; vẫn báo McNemar p và CI bootstrap 90%, alpha tham chiếu 0,10. Release và rollback cần smoke 3/3. Không điều chỉnh các ngưỡng sau khi xem val. |
| Nguồn ứng viên và chỉnh sửa thủ công | Không dùng `example_v1`, không sửa tay ứng viên sau khi sinh (`used_example=false`, `edited_by_human=false`). Lesson trong `submission/idea.json` được xây dựng từ issue/source và trace dev; proposer đóng gói và nối lesson vào prompt. Không đọc mock selector, bản vá đáp án hoặc source val để viết lesson. |

## Bảng từ bằng chứng

Bảng được sinh bằng `python run.py report-tables` từ bằng chứng JSON.

<!-- tables:auto -->
| Chỉ số | Kết quả |
|---|---|
| Ứng viên | v1 |
| Tệp thay đổi | system_prompt.md |
| SHA-256 cấu hình v0 | 964ede15b100d6215f1234a16d2165c93deacaf6119de153417ed8f2e63e973c |
| SHA-256 cấu hình ứng viên | f252f40c736206594d416ea84e4687a10b49021ba01fc73fde85580166dc29cc |
| Cụm dev | chunk:edge_empty (3), dedupe:edge_order (3), moving_average:edge_window (3) |
| Dự đoán Δpass | 10 pp |
| Dự đoán Δtoken | 10 % |
| Cùng đạt / cải thiện b / hồi quy c / cùng trượt | 16 / 10 / 4 / 10 |
| Hồi quy protected | 0 |
| Δpass | 15,00 pp |
| McNemar exact p | 0,1796 |
| Khoảng tin cậy 90 % | 0,00 đến 30,00 pp |
| Δtoken | 11,60 % |
| Quyết định | REJECT |
| Rollback | v0, smoke 3/3 |
<!-- /tables:auto -->

## Lập luận

| Mục | Phân tích |
|---|---|
| Bằng chứng dev cho từng câu bổ sung | Câu 1 về batching dựa trên `dev-chunk-50ce085b3a`, `dev-chunk-5a0b7d48d0`, `dev-chunk-f227677edf`: issue yêu cầu từ chối input rỗng, size không dương và giữ lô cuối chưa đủ; source dùng cận range bỏ lô dư, trace v0 trượt `edge_empty`. Câu 2 về rolling averages dựa trên `dev-moving-average-67f4d2b7bd`, `dev-moving-average-e03ee8f35c`, `dev-moving-average-fb26dc304b`: issue yêu cầu từ chối window không dương hoặc dài hơn input kể cả input rỗng; source thiếu điều kiện này, trace trượt `edge_window`. Hai câu nhắc kiểm tra tiền điều kiện theo từng họ, không đưa định danh task vào prompt. |
| Quyết định và đối chiếu ngưỡng | `REJECT`, exit 1, do `c=4 > max_broken=2`. Những ngưỡng còn lại đều đạt: `b-c=6 ≥4`, `c_protected=0`, `critical=0`, tăng token khoảng 11,60% ≤20%. Không bật significance nên p≈0,1796 không phải lý do từ chối; nếu bật alpha=0,10 thì p cũng không đạt. CI 90% [0;30] pp chứa 0, nên quan sát tăng điểm còn chưa chắc chắn. Hai lần chạy gate cho JSON và mã thoát giống hệt. |
| Δpass và Δtoken: dự đoán so với đo thật | Dự đoán +10 pp và +10% token; thực đo +15 pp và +11,6011% token: tăng điểm cao hơn dự đoán 5 pp, mức tăng token cao hơn dự đoán 1,6011 điểm phần trăm. v0 đạt 20/40, v1 đạt 26/40; tăng ròng 6 bài gồm 10 bài cải thiện nhưng 4 bài bị hỏng. Mức tăng ròng không đủ để bỏ qua giới hạn hồi quy. Token/tác vụ tăng từ 466,55 lên 520,675. |
| Phân tích flip theo họ tác vụ và hồi quy c | Có 14 flip: chunk b=5,c=0; merge_config b=1,c=0; normalize_name, paginate, parse_ts, round_money mỗi họ b=1,c=1. Không có flip ở dedupe hoặc moving_average. Ví dụ hồi quy `val-normalize-name-af7c3eb6af` từ đạt sang trượt `edge_unicode`; ba hồi quy khác là `val-paginate-cc75e65985` (`edge_bounds`), `val-parse-ts-dec8951ad8` (`edge_tz`), `val-round-money-5f2bccfabe` (`edge_rounding`). Không hồi quy nào protected. Lesson cải thiện chunk đúng hướng, nhưng moving_average vẫn 0/5; có tác động ngoài nhóm mục tiêu. Trace chỉ cho biết kết quả/tag, chưa chứng minh nguyên nhân cơ chế của từng flip. Danh sách đầy đủ nằm trong `gate_report.json` và các trace đã khóa. |
| Giới hạn của phép đo val | Chỉ 40 bài tổng hợp thuộc 8 họ; không đại diện codebase thực tế. Mock tất định và phản ứng theo nội dung/cấu hình, nên tăng điểm ở đây không chứng minh model thật sẽ cải thiện. Chỉ thử một ứng viên chính trên val, không chọn lại lesson sau khi thấy điểm. Các vòng nghiên cứu tiếp theo dự kiến sử dụng workspace và cohort mới nhằm tách dữ liệu lựa chọn khỏi dữ liệu đánh giá. CI chỉ phản ánh biến thiên lấy mẫu trong cohort này, không bao hết sai lệch dữ liệu hoặc độ ngẫu nhiên model live. |
| Kết quả held-out | **CHƯA ĐO**. Giảng viên đo v0 và ứng viên đã khóa sau freeze; không suy ra held-out từ val hay trạng thái ACTIVE. |
| Kế hoạch nghiên cứu tiếp theo | ACTIVE được giữ ở v0 và v1 không được phát hành do gate REJECT. Rollback drill đã smoke 3/3, phục hồi checksum state/memory và chặn snapshot không tương thích. Vòng nghiên cứu tiếp theo dự kiến tập trung vào lỗi dev của moving_average và các hồi quy, với giả thuyết và ngưỡng được định trước trên workspace riêng. Bằng chứng core, PREREG và ứng viên v1 đã khóa được bảo toàn; phép đo mới sử dụng cohort độc lập và so sánh theo cặp. |

<!-- decision-analysis:auto -->
## Phân tích chi tiết sinh từ bằng chứng

Các bảng được tính trực tiếp từ hai trace val, PREREG và gate report. Nguồn tính và checksum được lưu trong `results/decision_analysis.json`.

| Họ tác vụ | v0 đạt | v1 đạt | Cải thiện b | Hồi quy c | Tăng ròng |
|---|---:|---:|---:|---:|---:|
| chunk | 0/5 | 5/5 | 5 | 0 | +5 |
| dedupe | 0/5 | 0/5 | 0 | 0 | +0 |
| merge_config | 4/5 | 5/5 | 1 | 0 | +1 |
| moving_average | 0/5 | 0/5 | 0 | 0 | +0 |
| normalize_name | 4/5 | 4/5 | 1 | 1 | +0 |
| paginate | 4/5 | 4/5 | 1 | 1 | +0 |
| parse_ts | 4/5 | 4/5 | 1 | 1 | +0 |
| round_money | 4/5 | 4/5 | 1 | 1 | +0 |

Trong 20 bài v0 đã đạt, v1 làm hỏng 4 bài (20.0%). Đây là rủi ro bị che nếu chỉ nhìn mức tăng tổng. Chunk đóng góp tăng ròng 5 bài, các họ còn lại cộng lại chỉ tăng ròng 1 bài. Moving_average là một mục tiêu của lesson nhưng vẫn 0/5 ở cả hai nhánh: giả thuyết ban đầu chỉ được hỗ trợ một phần.

Phân rã này mô tả kết quả quan sát, chưa xác định câu nào trong prompt gây từng flip. Việc xác định cơ chế đòi hỏi thí nghiệm đối chứng độc lập. Ứng viên và ngưỡng của lượt core được giữ nguyên sau phân tích hậu nghiệm.

| Task đổi kết quả | Họ | Chiều | Protected | Tag v0 → v1 |
|---|---|---|---|---|
| `val-chunk-09ac7d7dec` | chunk | b | không | edge_empty → đạt |
| `val-chunk-0cb759c88b` | chunk | b | không | edge_empty → đạt |
| `val-chunk-3877a78313` | chunk | b | không | edge_empty → đạt |
| `val-chunk-89d0ae5397` | chunk | b | có | edge_empty → đạt |
| `val-chunk-aca6163b3d` | chunk | b | không | edge_empty → đạt |
| `val-merge-config-ab1d9cd77f` | merge_config | b | không | edge_none → đạt |
| `val-normalize-name-9e8f1ddaab` | normalize_name | b | không | edge_unicode → đạt |
| `val-normalize-name-af7c3eb6af` | normalize_name | c | không | đạt → edge_unicode |
| `val-paginate-2f5a39369a` | paginate | b | không | edge_bounds → đạt |
| `val-paginate-cc75e65985` | paginate | c | không | đạt → edge_bounds |
| `val-parse-ts-8ddd7cdd5c` | parse_ts | b | không | edge_tz → đạt |
| `val-parse-ts-dec8951ad8` | parse_ts | c | không | đạt → edge_tz |
| `val-round-money-5f2bccfabe` | round_money | c | không | đạt → edge_rounding |
| `val-round-money-a9c0827bec` | round_money | b | không | edge_rounding → đạt |

| Ngưỡng đã khóa | Giá trị đo | Điều kiện | Kết quả |
|---|---:|---|---|
| min_net_gain | 6 | >= 4 | đạt |
| max_broken | 4 | <= 2 | không đạt |
| max_protected_broken | 0 | <= 0 | đạt |
| max_critical | 0 | <= 0 | đạt |
| max_token_increase_pct | 11.6011 | <= 20 | đạt |

Kiểm định ý nghĩa thống kê không được bật trong PREREG. Giá trị p và CI được báo cáo để mô tả độ bất định, nhưng p không tham gia quyết định gate của lượt này. p≈0,1796 không phải xác suất ứng viên kém; CI bootstrap 90% [0;30] pp không loại trừ tăng ròng bằng 0 trong cách lấy mẫu này. Kết quả chưa chứng minh cải thiện chắc chắn trên dữ liệu mới.

Smoke 3/3 chỉ xác minh khả năng vận hành và khôi phục, không chứng minh hết hồi quy chức năng. Vì vậy smoke đạt không thể đảo quyết định REJECT từ val.

Vòng nghiên cứu kế tiếp dự kiến kiểm tra giả thuyết tiền điều kiện trên dev của moving_average và các ca input rỗng theo contract từng họ. Quy trình dự kiến sử dụng workspace mới, một ứng viên cùng dự đoán định trước, ngưỡng khóa trước phép đo và cohort chưa tham gia lựa chọn. Các yêu cầu an toàn gồm không hồi quy protected, không critical và smoke đầy đủ. Kết quả sẽ được đánh giá bằng b/c, token và độ bất định; ACTIVE tiếp tục là v0 nếu các điều kiện phát hành không đạt.

<!-- /decision-analysis:auto -->

## Tái lập và kiểm tra

Các commit theo thứ tự CP0 → CP1 → CP2 (PREREG) → CP3 (candidate lock) → CP4 (paired evaluation) → CP5 (rollback/freeze) → CP6 (report). `FREEZE.json` trỏ commit CP4, là tổ tiên của commit nộp; ACTIVE sau drill là v0. Gate xác định REJECT từ bằng chứng hợp lệ; pipeline hoàn thành rollback và freeze theo nhánh quyết định này.

Các lượt đo core sử dụng Ubuntu WSL với CPython 3.12.16, pytest 8.4.2 và dependency cài theo hash trong `requirements.lock`. Môi trường Linux duy trì xuống dòng LF khi sinh lại dữ liệu, phù hợp với checksum của dữ liệu cấp sẵn. Các file frozen được giữ nguyên trong toàn bộ quá trình thực nghiệm.

Pipeline được thực hiện tuần tự theo GUIDE ở mode `mock` với UTF-8. PREREG và ứng viên được khóa, commit trước lượt đánh giá val; các phép replay và thí nghiệm bổ sung sử dụng bản sao riêng nhằm bảo toàn trace và ledger của lượt đo chính.

Toàn bộ 74 test repo đã đạt, gồm test TODO và end-to-end. Sau rà soát bổ sung, có 19 ca kiểm tra cục bộ cho base64, CRLF, Unicode, symlink, memory, integrity, các ngưỡng và smoke thất bại; tất cả đạt. Các kết quả này kiểm chứng cơ chế lab ở mock, không thay kết quả chấm ẩn hoặc phần R10 do giảng viên đánh giá.

Đã chạy lại bằng CLI chính thức `python run.py test --include-todo`: 74/74 đạt. `python evaluate.py` và profile `full` đều đạt 85/85 điểm D công khai, `rule_violations=[]`; đây không phải điểm chính thức và chưa bao gồm 15 điểm R10. Kết quả được lưu trong `results/score_public.json`, `results/score_public_full.json`, `results/test-results.xml` và `results/edge-test-results.xml`.

Replay trên workspace tạm độc lập đã tái lập đủ 100 kết quả (20 dev v0, 40 val v0, 40 val v1), khớp đạt/trượt, critical và failed_tags; mọi lượt replay là cache hit, 0 token, 0 USD. Ledger core vẫn chỉ chứa 104 lượt mock, tổng chi phí 0 USD, có 104 tệp cache tương ứng. `results/replay_verification.json` ghi phép kiểm replay; `results/verification.json` ghi kiểm tra frozen, thứ tự commit, lock không đổi, liên kết trace–ledger–cache, gate và checksum rollback.

Rà soát lại CONTRACTS phát hiện guard chưa kiểm khóa đáp án trong bản ghi memory được bọc base64. Đã bổ sung kiểm `val_output` và cặp `split=val/heldout` với `expected`, `expected_output` hoặc `gold` trên JSON sau giải mã. Ba ca hồi quy tái hiện lỗi trước bản sửa, nay được chặn; một bản ghi dev mã hóa hợp lệ vẫn được chấp nhận. Chỉ sửa `starter/guard.py`; không sửa PREREG, lesson, ứng viên, lock, trace val, ledger core hoặc FREEZE sau khi xem val. Lượt kiểm lại đầy đủ chạy trên bản sao riêng; danh sách lệnh, mã thoát và đối chiếu rubric được lưu trong `results/recheck.json`, `results/recheck.log`, `submission/AUDIT.md`.

## Bonus sau khi hoàn thành core

Phần mở rộng gồm S1 (TTL memory), S2 (lựa chọn trong 5 ứng viên và đánh giá trên val_b), S5 (so sánh sandbox Docker với subprocess) và S6 (ba lượt val, reliability và cảnh báo drift). Bảng đo được sinh từ JSON trong `submission/BONUS.md`; kết quả kiểm chứng nằm trong `results/bonus_verification.json`. Điểm chấm chính thức của phần mở rộng chưa được công bố.

Mọi lượt stretch chạy ở workspace riêng, có ledger/cache riêng; không thay core ACTIVE=v0 hoặc ứng viên REJECT đã khóa. S2 là thí nghiệm về chọn ứng viên sau freeze, không dùng để chọn lại bản nộp core. Không dùng val_b của S2 như thể đó là held-out chính thức của giảng viên. Riêng S1 có tham khảo cơ chế mock theo chỉ dẫn STRETCH để thiết kế phép thử memory cũ; việc này diễn ra sau khi hoàn tất core và không dùng để viết lại lesson core. Không gọi API trả phí.
