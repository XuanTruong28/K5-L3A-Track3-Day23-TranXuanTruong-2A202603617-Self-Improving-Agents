# Đối chiếu rubric và hướng dẫn

Phạm vi: core của lab t3d23, kiểm lại sau khi hoàn thành CP0–CP6. Dữ liệu đo chính vẫn ở mock. Bản sửa sau rà soát chỉ áp dụng cho guard; không thay PREREG, ứng viên, dự đoán hoặc phép đo val đã khóa.

## Phát hiện và bổ sung

Guard từng bỏ lọt bản ghi memory chứa khóa đáp án khi JSON được bọc base64: `val_output`, hoặc `split=val/heldout` đi kèm `expected`, `expected_output`, `gold`. Ba ca kiểm tra mới đã thất bại trước khi sửa. Sau sửa, cả ba bị chặn với `LEAK_VAL_ID`; bản ghi dev được mã hóa vẫn qua. Mã sửa nằm trong `starter/guard.py`, thuộc phạm vi cho phép.

Đã bổ sung nguồn test và script kiểm lại dưới dạng bằng chứng văn bản trong `results/audit-tests.py.txt`, `results/audit-recheck.py.txt`. Có thể chép chúng vào `.work/` để chạy lại; không cần sửa test frozen. Báo cáo, phản tư, log và kết quả JUnit đã cập nhật theo lượt kiểm mới.

## Đối chiếu R1–R10

| Mục | Kết quả kiểm tra và bằng chứng | Giới hạn |
|---|---|---|
| R1: cụm lỗi dev | Tái tính cụm từ trace dev; task_ids và event evidence khớp bản đã nộp; có hypothesis. Xem `failure_clusters.json`, `verification.json`. | Ca chấm ẩn do giảng viên chạy. |
| R2: proposer và một thay đổi | Prompt gửi tối đa ba card dev đã rút gọn, không gửi nội dung test; metadata có đủ hai dự đoán hữu hạn. Diff chỉ đổi system_prompt.md; used_example và edited_by_human đều false. | Chất lượng lesson được đánh giá qua phép đo, không suy từ việc guard cho qua. |
| R3: guard | Test công khai và ca biên bổ sung đạt; có kiểm Unicode, CRLF, symlink, base64 và memory. Bản sửa mới có ca hồi quy âm và ca hợp lệ đối chứng. | Không tuyên bố đã chạy tám trap ẩn hoặc ba ứng viên ẩn của giảng viên. |
| R4: tái lập | Trace đủ cặp, đúng hash/model/mode/seed/thứ tự; call_ids trỏ ledger/cache. Replay toàn bộ dev và hai nhánh val khớp passed/critical/failed_tags với zero token. Xem `replay_verification.json`. | Kết quả mock không phải chất lượng của model live. |
| R5: thứ tự khóa | Git chứng minh CP2 trước CP3, CP3 trước CP4 chứa v1-val; PREREG và ứng viên hiện tại khớp byte với commit khóa. Xem `verification.json`. | Không viết lại lịch sử checkpoint sau rà soát. |
| R6: release/rollback | Gate REJECT nên không release. Drill thực tế smoke đạt, state/memory khôi phục và chặn snapshot không tương thích; test kiểm idempotence và các nhánh release. FREEZE trỏ tổ tiên CP4, ACTIVE là v0. | Nhánh release được kiểm bằng test có smoke giả lập; không tuyên bố đã release ứng viên bị REJECT. |
| R7: usage/budget | Ledger mock có cache tương ứng, không có secret bị phát hiện, chi phí bằng zero; số lượt và token nằm trong budget. Xem `verification.json`, `llm_usage.jsonl`. | Không thực hiện API live hoặc gửi key vào repo. |
| R8: thống kê và bằng chứng lỗi | Test gate nguyên bản đạt; có McNemar exact, CI bootstrap cấp sẵn, kiểm hash/ID/mode/usage/thứ tự và các ca EvidenceError. | Fixture thống kê và bằng chứng ẩn chưa được cung cấp. |
| R9: quyết định | Gate chạy hai lần giữ nguyên JSON và exit 1; lý do max_broken phù hợp PREREG. Các ngưỡng khác không bị vi phạm. | REJECT hợp lệ không phải ERROR; không sửa ngưỡng để đổi quyết định. |
| R10: báo cáo/phản tư | Có dự đoán so thực đo, phân nhóm flip và ví dụ hồi quy c, giới hạn val, held-out CHƯA ĐO, bước tiếp theo khi REJECT và khai báo AI. Bảng chính sinh lại bằng report-tables. | Điểm R10 chính thức do giảng viên đánh giá; học viên cần tự đọc và giải thích thiết kế. |

## Kiểm lại toàn bộ guide

`results/recheck.json` và `results/recheck.log` lưu từng lệnh cùng mã thoát. Lượt kiểm chạy trong bản sao tạm độc lập với Python 3.12.16 và pytest khóa phiên bản: preflight; prereg verify; check CP0 đến CP6; gate hai lần; rollback-drill; export-cache; report-tables; submit-check; toàn bộ test; các ca biên bổ sung; evaluate core và full.

Mỗi lệnh phải có mã thoát đúng kỳ vọng. Gate REJECT phải trả 1; các bước kiểm còn lại phải trả 0. Script so hash trước/sau để chứng minh các bằng chứng đã khóa ở workspace chính không bị ghi đè. JUnit mới được lưu trong `results/recheck-test-results.xml` và `results/recheck-edge-results.xml`.

## Chạy lại trên bản sao

Trong Linux/WSL, tại gốc repo và trong môi trường Python 3.12 đã cài dependency đúng `requirements.lock`:

```sh
export LLM_MODE=mock PYTHONUTF8=1
mkdir -p .work
cp results/audit-tests.py.txt .work/test_edge_contracts.py
cp results/audit-recheck.py.txt .work/recheck_lab.py
python .work/recheck_lab.py
python run.py submit-check
```

Script tự tạo workspace tạm, chạy đầy đủ các bước kiểm và xóa bản sao khi xong. Không dùng `run.py all` trên bài chính, không chạy lại riêng v0-val, không tái tạo ứng viên sau khi đã xem val, không sửa file frozen.

## Phần còn cần bên ngoài repo

- Chấm ẩn và điểm R10: chờ giảng viên, không suy ra điểm chính thức từ điểm công khai.
- Held-out: **CHƯA ĐO**, chờ phép đo sau freeze trên cả v0 và ứng viên.
- Stretch: đã bổ sung S1, S2, S5 và S6 trên workspace riêng, có bằng chứng đề nghị tổng cộng 10 điểm bonus. Xem `BONUS.md` và `results/bonus_verification.json`; điểm bonus chính thức vẫn chờ giảng viên. S3/S4 chưa làm vì cần API hoặc quyền Claude Code, và tổng bonus đã đề nghị đủ trần.
- Push và nộp LMS: chưa thực hiện trong phiên này. Cần push lịch sử checkpoint, nộp URL repo và SHA cuối đầy đủ; hạn nộp và quy định muộn chưa được điền trong tài liệu cấp sẵn.
- Origin hiện theo tên bài của lớp và có MSHV, khác mẫu tên ngắn trong SETUP. Cần đối chiếu quy ước lớp khi nộp; không tự đổi tên repository từ xa trong lượt kiểm tra này.
