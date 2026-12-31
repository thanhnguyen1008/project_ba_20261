"""Compare development-only refits to the recorded folds without changing the bundle."""
import argparse
import platform
from importlib.metadata import version

import numpy as np
import pandas as pd
import xgboost

from src.ablation import model_for
from src.clean_data import load_clean_data
from src.feature_engineering import training_data
from src.insights import permutation_importance
from src.preprocessing import development_folds
from src.train import ROOT, candidates, scores


def compare(inputs, prices, models, filename, key):
    saved = pd.read_csv(ROOT / "reports" / filename)
    folds = list(development_folds().split(inputs))
    for name, model in models.items():
        recorded = saved[saved[key] == name].set_index("fold").sort_index()
        rows = []
        for fit, valid in folds:
            model.fit(inputs.iloc[fit], prices.iloc[fit])
            pred = model.predict(inputs.iloc[valid])
            rows.append(scores(prices.iloc[valid], pred))
        current = pd.DataFrame(rows, index=range(1, len(rows) + 1))
        expected = recorded.loc[current.index, current.columns]
        match = np.allclose(current, expected, atol=1e-6, rtol=0)
        print(f"{name:15} {expected.RMSE_USD.mean():12,.2f} {current.RMSE_USD.mean():12,.2f} "
              f"{'match' if match else 'different'}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--importance", action="store_true", help="Recompute permutation importance too")
    args = parser.parse_args()
    print(platform.system(), platform.machine(), "Python", platform.python_version())
    for package in ("numpy", "pandas", "scikit-learn", "joblib"):
        print(package, version(package))
    print("xgboost", xgboost.__version__)
    inputs, prices = training_data(load_clean_data())
    print("Model            Saved RMSE   Refit RMSE   All fold metrics")
    compare(inputs, prices, candidates(), "model_cv_folds.csv", "model")
    variants = {name: model_for(name) for name in ("A_real", "B_synthetic", "C_engineered")}
    compare(inputs, prices, variants, "ablation_folds.csv", "variant")
    if args.importance:
        saved = pd.read_csv(ROOT / "reports/insights/feature_importance.csv")
        current = permutation_importance(inputs, prices)
        print(saved.merge(current, on=["feature", "simulated"], suffixes=("_saved", "_refit"),
                          validate="one_to_one").to_string(index=False))


if __name__ == "__main__":
    main()
