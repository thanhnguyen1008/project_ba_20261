# HomeValue Analytics

Đồ án Nhập môn Phân tích kinh doanh về dự đoán giá bán nhà tại Ames, Iowa. Dự án kết hợp dữ liệu giao dịch lịch sử với các biến ngữ cảnh mô phỏng, so sánh các mô hình hồi quy và triển khai công cụ định giá qua web. Kết quả thể hiện bằng USD và phản ánh dữ liệu giai đoạn 2006–2010.

Học phần IT4063E, Trường Đại học Bách khoa Hà Nội. Giảng viên hướng dẫn là Dr. Bui Quoc Trung.

| Thành viên nhóm 7 | Mã số sinh viên |
|---|---|
| Nguyen Hoang Gia Minh | 20235532 |
| Nguyen Tat Thanh | 20235560 |
| Nguyen Tuan Minh | 20235534 |
| Nguyen Vu Thuy | 20235562 |
| Vu Thuy Linh | 20235521 |

## Xem ứng dụng

- [Báo cáo cuối kỳ (PDF)](final_report.pdf)
- [Giao diện định giá](https://projectba20261-hpl8mddzujoq4tw5k5rkzf.streamlit.app/)
- [Tài liệu và thử API](https://ames-house-price-api-auvb.onrender.com/docs)
- [Phân tích thị trường](reports/insights.md) và [báo cáo giám sát mô hình](reports/monitoring_report.md)

Ứng dụng cho phép nhập đặc điểm căn nhà, chọn đơn vị diện tích và xem giá ước tính cùng khoảng dự đoán. Các giá trị khoảng cách và lãi suất mặc định là dữ liệu mô phỏng. Dịch vụ miễn phí có thể cần thời gian khởi động ở lần truy cập đầu.

## Dữ liệu và phương pháp

Dự án sử dụng bộ [House Prices — Advanced Regression Techniques](https://www.kaggle.com/competitions/house-prices-advanced-regression-techniques/data) của Kaggle và dữ liệu ngữ cảnh sinh bằng Python. Quy trình gồm khám phá dữ liệu, xử lý giá trị thiếu và ngoại lệ, tạo đặc trưng, huấn luyện, đánh giá và triển khai. Các tập train, calibration, test và replay được phân chia riêng. Xử lý dữ liệu và lựa chọn đặc trưng được fit trong từng fold khi so sánh mô hình.

Các mô hình được so sánh bằng cross-validation 5-fold trên 874 giao dịch huấn luyện. XGBoost được chọn theo RMSE trung bình và hiệu chỉnh khoảng dự đoán trên 187 giao dịch calibration. [Từ điển dữ liệu](docs/data_dictionary.md) · [Lựa chọn mô hình](docs/model_selection.md)

## Kết quả đánh giá

Trên tập test gồm 187 giao dịch, mô hình XGBoost đạt:

| Chỉ số | Kết quả |
|---|---:|
| MAE | 16.777,63 USD |
| RMSE | 23.417,19 USD |
| MAPE | 9,13% |
| R² | 0,8995 |
| Dự đoán trong sai số ±15% | 81,28% |
| Độ bao phủ khoảng dự đoán | 93,58% |

Độ bao phủ mục tiêu là 90%. Giá trị trên được tính trên mẫu test lịch sử và không bảo đảm độ chính xác cho từng căn nhà. Nhãn của các tập giữ lại từng có thể truy cập qua bảng ghép nguồn. [Báo cáo đánh giá và phân tích sai số](reports/final_evaluation.md)

Phần monitoring so sánh dữ liệu đầu vào với tập huấn luyện, tính sai số rolling trên các dự đoán có giá thực tế và áp dụng ngưỡng cảnh báo. Báo cáo hiện sử dụng replay lịch sử với thời điểm phản hồi giả lập.

## Clone và chạy dự án

Cần Git và Python 3.14.6. Mở terminal và chạy:

```bash
git clone https://github.com/thanhnguyen1008/project_ba_20261.git
cd project_ba_20261
python -m venv .venv
```

Kích hoạt môi trường ảo:

```powershell
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
```

```bash
# macOS / Linux
source .venv/bin/activate
```

Cài thư viện và chạy API:

```bash
python -m pip install -r requirements.txt
python -m uvicorn api.main:app --port 8000
```

Trong terminal thứ hai, kích hoạt cùng môi trường ảo rồi chạy giao diện:

```bash
python -m streamlit run app/Home.py
```

Giao diện local mặc định kết nối tới API tại `http://localhost:8000`. Tài liệu API local nằm ở `http://localhost:8000/docs`. Mô hình đã huấn luyện được lưu trong `models/`.

Để chạy toàn bộ kiểm thử hoặc tái tạo dữ liệu, tải các file Kaggle gốc vào `data/raw/` theo [danh mục dữ liệu](docs/raw_manifest.md), rồi chạy:

```bash
python -m unittest discover -s tests
```

## Cấu trúc dự án

| Thư mục | Nội dung |
|---|---|
| `data/` | Dữ liệu đã xử lý và ngữ cảnh mô phỏng |
| `notebooks/` | EDA, làm sạch, đặc trưng, huấn luyện và monitoring |
| `src/` | Xử lý dữ liệu, huấn luyện, đánh giá và monitoring |
| `models/` | Mô hình đã huấn luyện và metadata |
| `api/`, `app/` | API FastAPI và giao diện Streamlit |
| `reports/` | Kết quả, biểu đồ và báo cáo |
| `docs/` | Từ điển dữ liệu, phương pháp và hướng dẫn triển khai |
| `tests/` | Kiểm thử dữ liệu, pipeline, API và monitoring |
