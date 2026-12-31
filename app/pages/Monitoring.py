"""Dashboard over reports/monitoring/summary.json (written by python -m src.monitor)."""
import json
from pathlib import Path

import pandas as pd
import streamlit as st

REPORTS = Path(__file__).resolve().parents[2] / "reports"

st.set_page_config(page_title="Monitoring", page_icon="📈", layout="wide")
st.title("Model monitoring")
paths = {"Historical replay": REPORTS / "monitoring/summary.json",
         "API log": REPORTS / "monitoring_live/summary.json"}
available = [name for name, path in paths.items() if path.exists()]
if not available:
    st.info("No report yet. Run `python -m src.monitor` after collecting predictions.")
    st.stop()

selection = st.selectbox("Report", available) if len(available) > 1 else available[0]
summary_path = paths[selection]
summary = json.loads(summary_path.read_text(encoding="utf-8"))
live = summary.get("source") == "live"
st.caption("API log grouped by week starting Monday (UTC)." if live else
           "Historical replay simulation. Shifted batches reuse the largest reserved homes.")
rolling = summary["rolling"]


def money(value):
    return "N/A" if value is None else f"${value:,.0f}"


rate = summary["invalid_rate"]
invalid = "N/A" if rate is None else f"{summary['n_invalid_requests']} ({rate:.1%})"
st.caption(f"Model {', '.join(summary['model_versions'])} · invalid requests {invalid}")
if summary.get("unreadable_log_lines"):
    st.warning(f"Unreadable log lines: {summary['unreadable_log_lines']}")

columns = st.columns(4)
columns[0].metric("Predictions", summary["n_predictions"])
columns[1].metric("Rolling MAE", money(rolling["MAE_USD"]), help=f"Baseline {money(summary['baseline']['MAE_USD'])}")
columns[2].metric("Rolling RMSE", money(rolling["RMSE_USD"]), help=f"Baseline {money(summary['baseline']['RMSE_USD'])}")
columns[3].metric("Interval coverage",
                  "N/A" if rolling["coverage_pct"] is None else f"{rolling['coverage_pct']:.1f}%")
for alert in rolling["alerts"]:
    st.error(alert)

series_path = summary_path.with_name("rolling.csv")
if series_path.exists():
    series = pd.read_csv(series_path, parse_dates=["revealed_at_utc"])
    window = summary["policy"]["window"]
    st.subheader("Rolling error as labels arrive")
    if series.empty:
        st.info(f"The chart starts after {window} matched labels.")
    else:
        for metric, column in zip(("MAE_USD", "RMSE_USD"), st.columns(2)):
            limit = summary["baseline"][metric] * (1 + summary["policy"]["error_increase"])
            chart = series.set_index("revealed_at_utc")[[metric]].assign(alert_limit=limit)
            column.markdown(f"**{metric.split('_')[0]} (USD), last {window} labels**")
            column.line_chart(chart, x_label="Feedback arrival (UTC)",
                              color=["#1f77b4", "#d62728"])
        st.caption("Red line: alert limit (baseline + 20%). Each point shows a feedback wave.")

st.subheader("Batches")
batches = summary["batches"]
st.dataframe(pd.DataFrame([
    {"batch": b["batch"], "n": b["n"], "status": b["status"],
     "drifted": ", ".join(b["drifted_features"]), "reasons": "; ".join(b["reasons"]), **b["performance"]}
    for b in batches
]), hide_index=True)

st.subheader("Feature drift (PSI)")
psi = pd.DataFrame({b["batch"]: {r["feature"]: r["psi"] for r in b["drift"]} for b in batches})
key_features = [row["feature"] for row in batches[0]["drift"] if row["key_feature"]]
st.dataframe(psi.loc[key_features])
st.caption(f"Alert at PSI ≥ {summary['policy']['psi_alert']}.")
with st.expander("Context features (never trigger an alert)"):
    st.caption(
        "Calendar fields are tracked separately. "
        "interest rate and distances are simulated."
    )
    st.dataframe(psi.drop(index=key_features))
