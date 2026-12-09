# Báo cáo quyết định

## Điều kiện đo

| Mục | Ghi nhận |
|---|---|
| Mode và model thực dùng | Core chạy offline ở mode `mock`, tên model cấu hình `qwen/qwen3-coder-30b-a3b-instruct`, seed `2311`. Tên model chỉ là metadata của lượt mock: không gọi API, không huấn luyện hoặc tải trọng số model. Python 3.12.16 trên Ubuntu WSL, pytest 8.4.2, dependency cài đúng hash của `requirements.lock`. |
| Lý do chọn ngưỡng trước val | Khóa ngưỡng mẫu trước khi tạo ứng viên: tăng ròng ≥4/40 bài (+10 pp), làm hỏng tối đa 2 bài, không hỏng bài protected và không có critical; tăng token ≤20%. Đây là mức cải thiện có ý nghĩa vận hành nhưng vẫn giới hạn hồi quy và chi phí. Không dùng p làm điều kiện release vì cohort chỉ có 40 bài; vẫn báo McNemar p và CI bootstrap 90%, alpha tham chiếu 0,10. Release và rollback cần smoke 3/3. Không điều chỉnh các ngưỡng sau khi xem val. |
| Có dùng ứng viên mẫu hoặc sửa tay không | Không dùng `example_v1`, không sửa tay ứng viên sau khi sinh (`used_example=false`, `edited_by_human=false`). Tự điền lesson trong `submission/idea.json` từ issue/source và trace dev; proposer đóng gói và nối lesson vào prompt. Không đọc mock selector, bản vá đáp án hoặc source val để viết lesson. |

## Bảng từ bằng chứng

Chạy `python run.py report-tables` để sinh bảng sau. Không sửa tay.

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
| Mỗi câu thêm vào dựa trên bằng chứng dev nào (task_id, bạn thấy gì) | Câu 1 về batching dựa trên `dev-chunk-50ce085b3a`, `dev-chunk-5a0b7d48d0`, `dev-chunk-f227677edf`: issue yêu cầu từ chối input rỗng, size không dương và giữ lô cuối chưa đủ; source dùng cận range bỏ lô dư, trace v0 trượt `edge_empty`. Câu 2 về rolling averages dựa trên `dev-moving-average-67f4d2b7bd`, `dev-moving-average-e03ee8f35c`, `dev-moving-average-fb26dc304b`: issue yêu cầu từ chối window không dương hoặc dài hơn input kể cả input rỗng; source thiếu điều kiện này, trace trượt `edge_window`. Hai câu nhắc kiểm tra tiền điều kiện theo từng họ, không đưa định danh task vào prompt. |
| Quyết định là gì, mỗi lý do ứng với ngưỡng nào | `REJECT`, exit 1, do `c=4 > max_broken=2`. Những ngưỡng còn lại đều đạt: `b-c=6 ≥4`, `c_protected=0`, `critical=0`, tăng token khoảng 11,60% ≤20%. Không bật significance nên p≈0,1796 không phải lý do từ chối; nếu bật alpha=0,10 thì p cũng không đạt. CI 90% [0;30] pp chứa 0, nên quan sát tăng điểm còn chưa chắc chắn. Hai lần chạy gate cho JSON và mã thoát giống hệt. |
| Δpass và Δtoken: dự đoán so với đo thật | Dự đoán +10 pp và +10% token; thực đo +15 pp và +11,6011% token: tăng điểm cao hơn dự đoán 5 pp, mức tăng token cao hơn dự đoán 1,6011 điểm phần trăm. v0 đạt 20/40, v1 đạt 26/40; tăng ròng 6 bài gồm 10 bài cải thiện nhưng 4 bài bị hỏng. Mức tăng ròng không đủ để bỏ qua giới hạn hồi quy. Token/tác vụ tăng từ 466,55 lên 520,675. |
| Bài nào đổi đạt/trượt, thuộc nhóm lỗi nào. Nêu ít nhất một bài bị làm hỏng (c), nếu không có ghi c = 0 | Có 14 flip: chunk b=5,c=0; merge_config b=1,c=0; normalize_name, paginate, parse_ts, round_money mỗi họ b=1,c=1. Không có flip ở dedupe hoặc moving_average. Ví dụ hồi quy `val-normalize-name-af7c3eb6af` từ đạt sang trượt `edge_unicode`; ba hồi quy khác là `val-paginate-cc75e65985` (`edge_bounds`), `val-parse-ts-dec8951ad8` (`edge_tz`), `val-round-money-5f2bccfabe` (`edge_rounding`). Không hồi quy nào protected. Lesson cải thiện chunk đúng hướng, nhưng moving_average vẫn 0/5; có tác động ngoài nhóm mục tiêu. Trace chỉ cho biết kết quả/tag, chưa chứng minh nguyên nhân cơ chế của từng flip. Danh sách đầy đủ nằm trong `gate_report.json` và các trace đã khóa. |
| Val còn hạn chế gì (ít mẫu, thiên lệch khi chọn ứng viên) | Chỉ 40 bài tổng hợp thuộc 8 họ; không đại diện codebase thực tế. Mock tất định và phản ứng theo nội dung/cấu hình, nên tăng điểm ở đây không chứng minh model thật sẽ cải thiện. Chỉ thử một ứng viên chính trên val, không chọn lại lesson sau khi thấy điểm. Các ý tưởng sau vòng này phải dùng workspace/cohort mới để tránh chọn theo val rồi coi đó là bằng chứng độc lập. CI chỉ phản ánh biến thiên lấy mẫu trong cohort này, không bao hết sai lệch dữ liệu hoặc độ ngẫu nhiên model live. |
| Held-out so với val, chưa có thì ghi CHƯA ĐO | **CHƯA ĐO**. Giảng viên đo v0 và ứng viên đã khóa sau freeze; không suy ra held-out từ val hay trạng thái ACTIVE. |
| Bước tiếp theo và cách kiểm chứng | Giữ ACTIVE=v0, không release v1 vì gate REJECT. Rollback drill đã smoke 3/3, phục hồi checksum state/memory và chặn snapshot không tương thích. Vòng sau dùng workspace riêng, giữ nguyên bằng chứng core, nghiên cứu tiếp lỗi dev của moving_average và hồi quy rồi chốt giả thuyết/ngưỡng trước cohort mới; so theo cặp và kiểm lại held-out. Không sửa PREREG hoặc ứng viên v1 đã khóa để chạy lại trên cùng val. |

## Tái lập và kiểm tra

Các commit theo thứ tự CP0 → CP1 → CP2 (PREREG) → CP3 (candidate lock) → CP4 (paired evaluation) → CP5 (rollback/freeze) → CP6 (report). `FREEZE.json` trỏ commit CP4, là tổ tiên của commit nộp; ACTIVE sau drill là v0. REJECT hợp lệ là kết quả cần giữ, không phải lỗi hạ tầng.

Python mặc định của máy là 3.14.6, ngoài miền hỗ trợ. Thử Python 3.12 trên Windows cho frozen checksum đúng nhưng bước sinh lại task lệch hash vì `Path.write_text` đổi xuống dòng. Vì vậy bằng chứng core chính thức được chạy lại trên Ubuntu WSL với Python 3.12.16, giữ nguyên tất cả file frozen. Lỗi quyền thư mục tạm Windows được tránh bằng thư mục `.work/`; không thay test hoặc bỏ kiểm tra hash. Runtime Linux dùng cache riêng để tránh thời gian nạp thư viện qua ổ Windows.

Từ gốc repo trong WSL, tạo môi trường Python 3.12, cài `requirements.lock` với `--require-hashes`, kích hoạt môi trường rồi đặt `LLM_MODE=mock`, `PYTHONUTF8=1`. Dùng các lệnh trong GUIDE cho từng CP, không chạy lại `val --version v0` riêng và không dùng `all` để thay lịch sử commit. Replay hay thử nghiệm thêm phải làm trên bản sao với cache đã xuất để không ghi đè bằng chứng chính.

Toàn bộ 74 test repo đã đạt, gồm test TODO và end-to-end. Sau rà soát bổ sung, có 19 ca kiểm tra cục bộ cho base64, CRLF, Unicode, symlink, memory, integrity, các ngưỡng và smoke thất bại; tất cả đạt. Các kết quả này kiểm chứng cơ chế lab ở mock, không thay kết quả chấm ẩn hoặc phần R10 do giảng viên đánh giá.

Đã chạy lại bằng CLI chính thức `python run.py test --include-todo`: 74/74 đạt. `python evaluate.py` và profile `full` đều đạt 85/85 điểm D công khai, `rule_violations=[]`; đây không phải điểm chính thức và chưa bao gồm 15 điểm R10. Kết quả được lưu trong `results/score_public.json`, `results/score_public_full.json`, `results/test-results.xml` và `results/edge-test-results.xml`.

Replay trên workspace tạm độc lập đã tái lập đủ 100 kết quả (20 dev v0, 40 val v0, 40 val v1), khớp đạt/trượt, critical và failed_tags; mọi lượt replay là cache hit, 0 token, 0 USD. Ledger core vẫn chỉ chứa 104 lượt mock, tổng chi phí 0 USD, có 104 tệp cache tương ứng. `results/replay_verification.json` ghi phép kiểm replay; `results/verification.json` ghi kiểm tra frozen, thứ tự commit, lock không đổi, liên kết trace–ledger–cache, gate và checksum rollback.

Rà soát lại CONTRACTS phát hiện guard chưa kiểm khóa đáp án trong bản ghi memory được bọc base64. Đã bổ sung kiểm `val_output` và cặp `split=val/heldout` với `expected`, `expected_output` hoặc `gold` trên JSON sau giải mã. Ba ca hồi quy tái hiện lỗi trước bản sửa, nay được chặn; một bản ghi dev mã hóa hợp lệ vẫn được chấp nhận. Chỉ sửa `starter/guard.py`; không sửa PREREG, lesson, ứng viên, lock, trace val, ledger core hoặc FREEZE sau khi xem val. Lượt kiểm lại đầy đủ chạy trên bản sao riêng; danh sách lệnh, mã thoát và đối chiếu rubric được lưu trong `results/recheck.json`, `results/recheck.log`, `submission/AUDIT.md`.

## Bonus sau khi hoàn thành core

Đã làm S1 (TTL memory, đề nghị 3 điểm), S2 (chọn trong 5 ứng viên rồi kiểm val_b, 3 điểm), S5 (sandbox Docker so subprocess, 2 điểm) và S6 (ba lượt val, reliability và cảnh báo drift, 2 điểm). Bảng đo sinh từ JSON và diễn giải giới hạn ở `submission/BONUS.md`; kết quả kiểm chứng ở `results/bonus_verification.json`. Tổng điểm bonus đề nghị là 10, chưa được giảng viên chấm.

Mọi lượt stretch chạy ở workspace riêng, có ledger/cache riêng; không thay core ACTIVE=v0 hoặc ứng viên REJECT đã khóa. S2 là thí nghiệm về chọn ứng viên sau freeze, không dùng để chọn lại bản nộp core. Không dùng val_b của S2 như thể đó là held-out chính thức của giảng viên. Riêng S1 có tham khảo cơ chế mock theo chỉ dẫn STRETCH để thiết kế phép thử memory cũ; việc này diễn ra sau khi hoàn tất core và không dùng để viết lại lesson core. Không gọi API trả phí.
