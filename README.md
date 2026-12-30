# HomeValue Analytics

HomeValue Analytics is an Introduction to Business Analytics course project that estimates house sale prices in Ames, Iowa. It combines historical sales with simulated contextual features, compares regression models, and provides a web-based valuation tool. Estimates are in USD and reflect data from 2006–2010.

**Course:** IT4063E, Hanoi University of Science and Technology

**Supervisor:** Dr. Bui Quoc Trung

| Group 7 | Student ID |
|---|---|
| Nguyen Hoang Gia Minh | 20235532 |
| Nguyen Tat Thanh | 20235560 |
| Nguyen Tuan Minh | 20235534 |
| Nguyen Vu Thuy | 20235562 |
| Vu Thuy Linh | 20235521 |

## Project links

- [Final report (PDF)](final_report.pdf)
- [Valuation application](https://projectba20261-hpl8mddzujoq4tw5k5rkzf.streamlit.app/)
- [API documentation](https://ames-house-price-api-auvb.onrender.com/docs)
- [Market insights](reports/insights.md) and [model monitoring report](reports/monitoring_report.md)

The application accepts property characteristics, supports area-unit conversion, and returns a price estimate and prediction interval. Default amenity distances and interest rates are simulated. Free-tier services may take time to start after inactivity.

## Data and methodology

The project uses Kaggle's [House Prices — Advanced Regression Techniques](https://www.kaggle.com/competitions/house-prices-advanced-regression-techniques/data) dataset and Python-generated contextual data. The workflow covers exploratory analysis, missing-value and outlier treatment, feature engineering, training, evaluation, deployment, and monitoring. The train, calibration, test, and replay partitions are separate. During model comparison, preprocessing and feature selection are fitted within each cross-validation fold.

Models are compared using five-fold cross-validation on 874 training transactions. XGBoost is selected by mean RMSE, and its prediction interval is calibrated on 187 separate transactions. [Data dictionary](docs/data_dictionary.md) · [Model selection](docs/model_selection.md)

## Evaluation results

On the test set of 187 transactions, the selected XGBoost model achieved:

| Metric | Result |
|---|---:|
| MAE | USD 16,777.63 |
| RMSE | USD 23,417.19 |
| MAPE | 9.13% |
| R² | 0.8995 |
| Predictions within ±15% | 81.28% |
| Prediction interval coverage | 93.58% |

The target interval coverage is 90%. These results describe the historical test sample and do not guarantee accuracy for an individual home. Labels for the held-out partitions were previously accessible through the merged source table. [Evaluation and error analysis](reports/final_evaluation.md)

The monitoring workflow compares incoming inputs with the training distribution, calculates rolling error for predictions matched to actual prices, and applies alert thresholds. The current report uses historical replay with simulated feedback arrival times.

## Clone and run

Git and Python 3.14.6 are required. Clone the repository and create a virtual environment:

```bash
git clone https://github.com/thanhnguyen1008/project_ba_20261.git
cd project_ba_20261
python -m venv .venv
```

Activate the virtual environment:

```powershell
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
```

```bash
# macOS / Linux
source .venv/bin/activate
```

Install the dependencies and start the API:

```bash
python -m pip install -r requirements.txt
python -m uvicorn api.main:app --port 8000
```

In a second terminal, activate the same virtual environment and start the interface:

```bash
python -m streamlit run app/Home.py
```

The local interface connects to `http://localhost:8000` by default. API documentation is available at `http://localhost:8000/docs`. The trained model is stored in `models/`.

To run the full test suite or rebuild the data, download the original Kaggle files into `data/raw/` as described in the [raw data manifest](docs/raw_manifest.md), then run:

```bash
python -m unittest discover -s tests
```

## Repository structure

| Directory | Contents |
|---|---|
| `data/` | Processed data and simulated context |
| `notebooks/` | EDA, cleaning, feature engineering, training, and monitoring |
| `src/` | Data processing, training, evaluation, and monitoring |
| `models/` | Trained model and metadata |
| `api/`, `app/` | FastAPI service and Streamlit interface |
| `reports/` | Results, figures, and reports |
| `docs/` | Data dictionary, methodology, and deployment guides |
| `tests/` | Data, pipeline, API, and monitoring tests |
