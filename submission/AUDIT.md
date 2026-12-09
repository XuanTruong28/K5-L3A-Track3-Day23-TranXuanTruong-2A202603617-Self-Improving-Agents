# Đối chiếu yêu cầu và bằng chứng

## Phạm vi

Bản đối chiếu bao gồm core CP0–CP6 và bốn thí nghiệm mở rộng S1, S2, S5, S6. Các lượt đo core chạy ở mode mock. Bản sửa sau rà soát chỉ áp dụng cho guard; PREREG, dự đoán, lesson, ứng viên và phép đo val đã khóa được bảo toàn.

## Rà soát nội dung và tuân thủ

Số liệu được đối chiếu với trace, metadata và gate report; các bảng được sinh từ JSON. Phạm vi kiểm tra bao gồm nguồn lesson dev, hash khóa, thứ tự commit, khai báo AI và việc tách dữ liệu core khỏi các thí nghiệm mở rộng. Held-out chính thức có trạng thái CHƯA ĐO.

Kiểm tra checksum không ghi nhận thay đổi file frozen. Không có secret bị phát hiện trong phạm vi kiểm tra của submit-check. Các file môi trường, venv, cache tạm và workspace tạm không thuộc danh sách file được Git theo dõi. Cache dùng làm bằng chứng nằm riêng tại results/llm_cache và results/stretch.

## Đối chiếu rubric

| Mục | Bằng chứng và kết quả | Giới hạn |
|---|---|---|
| R1: cụm lỗi dev | Cụm được tái tính từ trace dev; task_ids và event evidence khớp bản nộp, có hypothesis. | Ca chấm ẩn chưa được cung cấp. |
| R2: proposer | Tối đa ba card dev đã rút gọn; metadata có hai dự đoán hữu hạn; diff đổi một file prompt. used_example và edited_by_human đều false. | Hiệu quả của lesson được xác định bằng phép đo, không phải kết quả guard. |
| R3: guard | Test công khai và ca biên đạt; có kiểm Unicode, CRLF, symlink, base64 và memory. Lỗi JSON memory bọc base64 có ca hồi quy và ca hợp lệ đối chứng. | Trap và ứng viên ẩn của giảng viên chưa được cung cấp. |
| R4: tái lập | Trace đủ cặp, đúng hash/model/mode/seed/thứ tự; call_ids khớp ledger/cache. Replay toàn bộ dev và hai nhánh val khớp passed/critical/failed_tags với zero token. | Kết quả mock không đo chất lượng model live. |
| R5: khóa và lịch sử | CP2 trước CP3; CP3 trước CP4 chứa v1-val. PREREG và ứng viên khớp byte với commit khóa. | Các checkpoint được giữ nguyên lịch sử. |
| R6: registry | Gate REJECT, không release; drill smoke 3/3, khôi phục state/memory và chặn snapshot không tương thích. FREEZE trỏ tổ tiên CP4, ACTIVE=v0. | Nhánh release được kiểm bằng test có smoke giả lập; rollback được chạy thực tế. |
| R7: usage/budget | Ledger mock có cache tương ứng, chi phí zero, số lượt và token nằm trong budget; không phát hiện secret. | Không có phép đo API live. |
| R8: thống kê | Test gate nguyên bản đạt; có McNemar exact, CI bootstrap và các ca EvidenceError cho bằng chứng lỗi. | Fixture thống kê và bằng chứng ẩn chưa được cung cấp. |
| R9: quyết định | Hai lần gate giữ nguyên JSON và exit 1; max_broken vi phạm, các ngưỡng còn lại đạt. | Quyết định dựa trên PREREG đã khóa. |
| R10: báo cáo | Có dự đoán so thực đo, phân nhóm flip và ví dụ hồi quy, giới hạn val, held-out CHƯA ĐO, kế hoạch khi REJECT và khai báo AI. | Điểm đánh giá chính thức chưa được công bố. |

## Kết quả kiểm tra

results/recheck.json và results/recheck.log lưu từng lệnh cùng mã thoát của lượt kiểm độc lập. Phạm vi gồm preflight, prereg verify, check CP0–CP6, hai lần gate, rollback-drill, export-cache, report-tables, submit-check, toàn bộ test, các ca biên và hai profile evaluate. Gate trả 1 theo quyết định REJECT; các bước còn lại trả 0.

Nguồn ca kiểm bổ sung và script kiểm lại được lưu dưới dạng văn bản trong results/audit-tests.py.txt và results/audit-recheck.py.txt. Kết quả JUnit nằm trong results/recheck-test-results.xml và results/recheck-edge-results.xml. Các phép kiểm được thực hiện trên bản sao tạm nhằm bảo toàn dữ liệu đo chính.

results/verification.json ghi kiểm tra frozen, lịch sử commit, hash khóa, cụm dev, trace–ledger–cache, quyết định và rollback. results/bonus_verification.json ghi kiểm tra S1/S2/S5/S6; results/stretch/core-preservation.json lưu checksum bảo toàn core. Báo cáo thí nghiệm mở rộng nằm trong BONUS.md.

## Trạng thái đánh giá

Trình chấm công khai ghi 85/85 điểm D, không có rule_violations. Điểm R10, điểm phần mở rộng và kết quả chấm ẩn chưa được công bố. Held-out chính thức chưa được đo. S3 và S4 nằm ngoài phạm vi thực nghiệm đã nộp.
