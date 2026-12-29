# HomeValue Analytics

Đồ án Nhập môn Phân tích kinh doanh. Ứng dụng ước tính giá bán nhà tại Ames, Iowa, theo USD dựa trên các giao dịch lịch sử giai đoạn 2006–2010. Người dùng nhập thông tin căn nhà để nhận giá ước tính và khoảng dự đoán. Giá chào là trường tùy chọn để so với khoảng này. Khoảng cách đến tiện ích và lãi suất trong bộ dữ liệu là các biến mô phỏng.

## Bản demo

- Giao diện: https://projectba20261-hpl8mddzujoq4tw5k5rkzf.streamlit.app/
- API: https://ames-house-price-api-auvb.onrender.com/docs (gói miễn phí, lần gọi đầu có thể chậm)
- Báo cáo giám sát: [reports/monitoring_report.md](reports/monitoring_report.md)
- Phân tích thị trường và yếu tố giá: [reports/insights.md](reports/insights.md)
- Ảnh demo: [reports/figures/demo](reports/figures/demo/README.md)

## Mô hình và kết quả

Nhóm so sánh các mô hình trên cùng năm fold của 874 giao dịch huấn luyện. XGBoost được chọn theo RMSE trung bình, sau đó được hiệu chỉnh khoảng dự đoán trên 187 giao dịch riêng. Trên 187 giao dịch kiểm tra, MAE là 16.778 USD, RMSE là 23.417 USD, MAPE là 9,13% và R² là 0,899. Khoảng dự đoán bao phủ 93,58% giá thực tế trên tập này. [Lựa chọn mô hình](docs/model_selection.md) · [Đánh giá cuối](reports/final_evaluation.md)

Các mục tiêu đề xuất của nhóm gồm ít nhất 80% dự đoán trong biên ±15%, MAE tối đa 20.000 USD, RMSE tối đa 30.000 USD, MAPE tối đa 12%, R² tối thiểu 0,85 và độ bao phủ mục tiêu 90%. [Định nghĩa KPI và chi phí sai số](docs/kpi_cost.md)

## Chạy ứng dụng trên máy

Từ thư mục gốc, dùng Python 3.14.6 trong môi trường ảo và chạy:

```shell
python -m pip install -r requirements.txt
python -m uvicorn api.main:app --port 8000
```

Mở terminal thứ hai trong cùng môi trường:

```shell
python -m streamlit run app/Home.py
```

API tải mô hình đã huấn luyện từ `models/`. Tài liệu API local ở `http://localhost:8000/docs`. Để chạy toàn bộ bộ kiểm thử hoặc tái tạo dữ liệu, đặt các tệp Kaggle gốc vào `data/raw/` theo [danh mục dữ liệu](docs/raw_manifest.md). Lệnh kiểm thử là `python -m unittest discover -s tests`. [Triển khai cloud](docs/deployment.md) · [Chạy replay và monitoring](docs/retraining_policy.md)

## Phạm vi tám module

| Module | Phạm vi bắt buộc | Evidence đích |
|---|---|---|
| 1 | Business KPIs, chi phí over/under, Kaggle + Python synthetic context, dictionary | Business brief, generator, dictionary, merge QC |
| 2 | Distribution, outlier, correlation, location/type/age, amenity plots, collinearity | EDA notebook + insight log |
| 3 | Missing, duplicate, inconsistent categories, outliers, before/after | Clean rules, audit log |
| 4 | Derived features, encode/scale/log, selection, VIF | Pipeline + feature report |
| 5 | Linear/Ridge/Lasso, RF, XGBoost hoặc LightGBM; 4 metrics, k-fold, residuals | CV, final test, model card |
| 6 | API FastAPI/Flask + Streamlit + price range + cloud live link | API, app, links, smoke tests |
| 7 | Drift, rolling RMSE/MAE, dashboard/report, triggers | Replay + prediction logs, monitoring report |
| 8 | Pricing strategy, key drivers, limitations, final PDF/PPTX, live/recorded demo | Report, slides, demo |

Yêu cầu học phần nằm trong *Project Announcement*, trang 1–4. Quy định về tác giả mã nguồn và công cụ áp dụng theo §6. [Đặc tả và tiêu chí nghiệm thu](docs/PROJECT_SPEC.md)

## Luồng dữ liệu

```mermaid
flowchart TD
 A[Kaggle train.csv] --> C[Data integration and split manifest]
 B[Python synthetic context] --> C
 C --> D[Train-only EDA and cleaning rules]
 D --> E[Feature pipeline and CV]
 E --> F[Model selection]
 F --> G[Calibration and locked test]
 G --> H[Versioned model artifact]
 H --> I[FastAPI]
 J[Streamlit form] --> I
 I --> K[Estimate and prediction interval]
 I --> L[Prediction logs]
 M[Reserved historical replay + delayed labels] --> L
 L --> N[Drift and rolling error report]
 N --> O[Review or retraining proposal]
```

Phần monitoring so sánh phân bố đầu vào với tập huấn luyện, rồi ghép giá bán với dự đoán qua `prediction_id` khi có phản hồi. Replay sử dụng giao dịch lịch sử để mô phỏng quá trình này. [Quy ước dữ liệu và mô hình](docs/DATA_MODEL_CONTRACT.md)

## Phân công và tiến độ

| ID | Vai trò | Trách nhiệm chính |
|---|---|---|
| M1 | Data Engineer | Module 1,3; generation, join, dictionary, quality |
| M2 | Business & Data Analyst / điều phối | Module 1,2,8; KPI, EDA, insight, scope/report |
| M3 | ML Modeling | Module 4,5; preprocessing, feature, training |
| M4 | ML Evaluation | Module 5,7; split, evaluation, calibration, model gate |
| M5 | MLOps | Module 6,7; API, UI, deployment, logging, monitoring |

Trạng thái công việc và người duyệt nằm trong tracker dùng chung. Tuần 1–8 là các mốc kế hoạch. Khi thay đổi schema, split hoặc ngưỡng đánh giá, nhóm ghi quyết định và các hạng mục cần kiểm tra lại. [Tracker trong repo](Project_Tracker.xlsx) · [Quy trình review](docs/WORKFLOW.md) · [Cách đọc tracker](docs/TASK_PLAYBOOK.md)
