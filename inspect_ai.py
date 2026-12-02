#!/usr/bin/env python3
"""Inspect Trained Physics-Informed LSTM + Ridge Hybrid on Unseen 2025-2026 GoI NWDP Test Data."""
import json
import os
import sys
import numpy as np
import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from marvi_model.lstm import MARVILSTM


def main():
    model_path = os.path.join("models", "marvi_lstm_dharta.pt")
    dataset_path = os.path.join("data", "dataset_marvi_real_lstm.npz")
    ridge_path = os.path.join("data", "marvi_ridge_weights.json")

    if not all(os.path.exists(p) for p in (model_path, dataset_path, ridge_path)):
        print("Run `python -m marvi_pipeline.ingest_real_marvi && python train_model.py` first.")
        sys.exit(1)

    data = np.load(dataset_path)
    ridge = json.load(open(ridge_path, "r", encoding="utf-8"))

    model = MARVILSTM(input_dim=len(data["feature_names"]), hidden_dim=48, num_layers=2, dropout=0.30)
    model.load_state_dict(torch.load(model_path, weights_only=True))
    model.eval()

    X_te = data["X_test"]
    from train_model import _tabular_window_features
    X_te_tab = _tabular_window_features(data["X_test_raw"])
    cur_te = data["cur_test"]
    y60_true = data["y_test_60d_raw"]
    y90_true = data["y_test_90d_raw"]
    dates_te = data["dates_test"]
    stations_te = data["stations_test"]

    with torch.no_grad():
        lp60_s, lp90_s = model(torch.tensor(X_te, dtype=torch.float32))
    lp60_dy = lp60_s.numpy().flatten() * float(data["s60_scale"][0]) + float(data["s60_mean"][0])
    lp90_dy = lp90_s.numpy().flatten() * float(data["s90_scale"][0]) + float(data["s90_mean"][0])

    x_tab = (X_te_tab - np.array(ridge["scaler_mean"])) / np.array(ridge["scaler_scale"])
    rp60_dy = x_tab @ np.array(ridge["coef_60d"]) + float(ridge["intercept_60d"])
    rp90_dy = x_tab @ np.array(ridge["coef_90d"]) + float(ridge["intercept_90d"])

    p60 = np.clip(cur_te + 0.5 * lp60_dy + 0.5 * rp60_dy, 0.2, 50.0)
    p90 = np.clip(cur_te + 0.5 * lp90_dy + 0.5 * rp90_dy, 0.2, 50.0)

    print(f"Evaluated on {len(X_te)} unseen 2025-2026 station-weeks (14-week purge embargo):")
    print(f"{'Station':<10} {'Date':<11} | {'60d True':>8} {'60d Pred':>8} | {'90d True':>8} {'90d Pred':>8}")
    print("-" * 66)
    for i in range(0, min(len(X_te), 50), 5):
        print(f"{stations_te[i]:<10} {dates_te[i]:<11} | {y60_true[i]:>7.2f}m {p60[i]:>7.2f}m | {y90_true[i]:>7.2f}m {p90[i]:>7.2f}m")


if __name__ == "__main__":
    main()
