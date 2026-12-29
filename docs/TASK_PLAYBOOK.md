# Theo dõi và bàn giao công việc

Sheet **Tasks** trong tracker dùng chung ghi trạng thái hiện tại. **Members** đối chiếu mã M1–M5 với thành viên. Hai bản baseline CSV và JSON lưu kế hoạch ban đầu để tra mã task, yêu cầu và quan hệ phụ thuộc.

## Đọc một dòng task

- **Dep 1–5** liệt kê các task đầu vào. **Ready** được tính từ trạng thái của chúng.
- **Downstream** liệt kê các task sử dụng trực tiếp kết quả. Khi đầu vào thay đổi, người phụ trách lần theo các task này để xác định kết quả cần chạy lại.
- **Status** thể hiện tiến độ. *Not started* là chưa bắt đầu, *In progress* là đang thực hiện, *Blocked* cần ghi nguyên nhân, *In review* là đã có bằng chứng để kiểm tra và *Done* là đã được reviewer chấp thuận.

## Bàn giao và nghiệm thu

Trong pull request, người thực hiện ghi mã task, đầu vào và phiên bản, các file bàn giao, lệnh kiểm tra và kết quả quan sát được. Reviewer đối chiếu từng tiêu chí với bằng chứng và ghi quyết định vào tracker. Nếu có thay đổi schema, ngưỡng hoặc phạm vi, phần bàn giao dẫn tới quyết định tương ứng và liệt kê các task chịu ảnh hưởng.

Ví dụ, khi thay đổi đơn vị diện tích ở bước xử lý đặc trưng, cần kiểm tra cả dự đoán offline lẫn dự đoán qua API với cùng căn nhà. Khi thiếu giá phản hồi, báo cáo monitoring vẫn tính được drift đầu vào. MAE và RMSE chỉ có giá trị khi đủ số nhãn đã ghép theo quy định.

## Các trường hợp cần quyết định

Task bị chặn khi thiếu đầu vào hoặc phiên bản cần kiểm tra. Nếu một hạng mục tùy chọn được bỏ qua, nhóm ghi quyết định trong tracker. Thay đổi yêu cầu bắt buộc cần được giảng viên duyệt. Khi kết quả thấp hơn ngưỡng đề xuất, nhóm ghi nhận sai lệch và phân tích trên tập huấn luyện hoặc CV. Quy định về tác giả và phạm vi hỗ trợ công cụ áp dụng theo *Project Announcement* §6 và thỏa thuận làm việc của nhóm.
