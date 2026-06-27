"""PV-Ertragsprognose für München als eigenständiges Python-Programm."""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeRegressor
import matplotlib.pyplot as plt

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "Timeseries_48.137_11.575_SA3_1kWp_crystSi_14_35deg_0deg_2023_2023.csv"


def load_munich_data(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"Datendatei nicht gefunden: {path}")

    with path.open("r", encoding="utf-8") as f:
        lines = f.readlines()
    header_line = next(i for i, line in enumerate(lines) if line.startswith("time,"))
    data_lines = [lines[header_line]]
    for line in lines[header_line + 1 :]:
        if not line.strip():
            continue
        if not line[0].isdigit():
            break
        data_lines.append(line)
    raw = "".join(data_lines)
    df = pd.read_csv(pd.io.common.StringIO(raw), sep=",")
    df["time"] = pd.to_datetime(df["time"], format="%Y%m%d:%H%M")
    df = df.set_index("time")
    df["hour"] = df.index.hour
    df["month"] = df.index.month
    return df


def prepare_features(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
    features = ["Gb(i)", "Gd(i)", "Gr(i)", "H_sun", "T2m", "WS10m", "hour", "month"]
    X = df[features].copy()
    X["hour_sin"] = np.sin(2 * np.pi * X["hour"] / 24)
    X["hour_cos"] = np.cos(2 * np.pi * X["hour"] / 24)
    X["month_sin"] = np.sin(2 * np.pi * (X["month"] - 1) / 12)
    X["month_cos"] = np.cos(2 * np.pi * (X["month"] - 1) / 12)
    feature_names = [
        "Gb(i)",
        "Gd(i)",
        "Gr(i)",
        "H_sun",
        "T2m",
        "WS10m",
        "hour_sin",
        "hour_cos",
        "month_sin",
        "month_cos",
    ]
    return X[feature_names], df["P"].copy()


def train_models(X: pd.DataFrame, y: pd.Series) -> tuple[LinearRegression, DecisionTreeRegressor]:
    model_lin = LinearRegression()
    model_tree = DecisionTreeRegressor(max_depth=6, random_state=42)
    model_lin.fit(X, y)
    model_tree.fit(X, y)
    return model_lin, model_tree


def get_average_weather(df: pd.DataFrame, hour: int, month: int) -> dict[str, float] | None:
    subset = df[(df.index.hour == hour) & (df.index.month == month)]
    if subset.empty:
        return None
    return {
        "Gb(i)": float(subset["Gb(i)"].mean()),
        "Gd(i)": float(subset["Gd(i)"].mean()),
        "Gr(i)": float(subset["Gr(i)"].mean()),
        "H_sun": float(subset["H_sun"].mean()),
        "T2m": float(subset["T2m"].mean()),
        "WS10m": float(subset["WS10m"].mean()),
    }


def build_feature_row(weather: dict[str, float], hour: int, month: int) -> pd.DataFrame:
    return pd.DataFrame(
        {
            "Gb(i)": [weather["Gb(i)"]],
            "Gd(i)": [weather["Gd(i)"]],
            "Gr(i)": [weather["Gr(i)"]],
            "H_sun": [weather["H_sun"]],
            "T2m": [weather["T2m"]],
            "WS10m": [weather["WS10m"]],
            "hour_sin": [np.sin(2 * np.pi * hour / 24)],
            "hour_cos": [np.cos(2 * np.pi * hour / 24)],
            "month_sin": [np.sin(2 * np.pi * (month - 1) / 12)],
            "month_cos": [np.cos(2 * np.pi * (month - 1) / 12)],
        }
    )


def predict_power(
    model_lin: LinearRegression,
    model_tree: DecisionTreeRegressor,
    system_size: float,
    losses_pct: float,
    hour: int,
    month: int,
    weather: dict[str, float],
) -> tuple[float, float]:
    X_new = build_feature_row(weather, hour, month)
    scale = system_size * (1 - losses_pct / 100)
    p_lin = float(model_lin.predict(X_new)[0]) * scale / 1000
    p_tree = float(model_tree.predict(X_new)[0]) * scale / 1000
    return p_lin, p_tree


def predict_annual_energy(
    model,
    X: pd.DataFrame,
    system_size: float,
    losses_pct: float,
) -> float:
    scale = system_size * (1 - losses_pct / 100)
    return float(np.sum(model.predict(X)) * scale / 1000)


def _prepare_plot_data(df: pd.DataFrame):
    df2 = df.copy()
    df2["GHI"] = df2["Gb(i)"].astype(float) + df2["Gd(i)"].astype(float)
    df_day = df2[df2["GHI"] > 5]
    if df_day.empty:
        return None

    X_full, y_full = prepare_features(df_day)
    X_ghi = df_day[["GHI"]].values
    y = y_full.astype(float).values

    idx_train, idx_test = train_test_split(
        np.arange(len(X_ghi)), test_size=0.2, random_state=42
    )
    return {
        "X_train_ghi": X_ghi[idx_train],
        "X_test_ghi": X_ghi[idx_test],
        "X_train_full": X_full.iloc[idx_train],
        "X_test_full": X_full.iloc[idx_test],
        "y_train": y[idx_train],
        "y_test": y[idx_test],
    }


def plot_linear_regression(df: pd.DataFrame, out_path: Path | str = "linear_regression.png") -> None:
    plot_data = _prepare_plot_data(df)
    if plot_data is None:
        print("Keine Tagesdaten für Plot verfügbar (GHI filter).")
        return

    X_train_ghi = plot_data["X_train_ghi"]
    X_test_ghi = plot_data["X_test_ghi"]
    y_train = plot_data["y_train"]
    y_test = plot_data["y_test"]

    model = LinearRegression()
    model.fit(X_train_ghi, y_train)
    m = model.coef_[0]
    b = model.intercept_
    y_pred = model.predict(X_test_ghi)

    r2_lin = r2_score(y_test, y_pred)
    mse_lin = mean_squared_error(y_test, y_pred)

    rng = np.random.default_rng(0)
    idx_tr = rng.choice(len(X_train_ghi), size=min(2000, len(X_train_ghi)), replace=False)
    idx_te = rng.choice(len(X_test_ghi), size=min(500, len(X_test_ghi)), replace=False)

    x_line = np.linspace(0, X_test_ghi.max(), 200)
    y_line = model.predict(x_line.reshape(-1, 1))

    plt.figure(figsize=(11, 6))
    plt.scatter(
        X_train_ghi[idx_tr, 0],
        y_train[idx_tr],
        s=8,
        alpha=0.4,
        color="#2196F3",
        label=f"Training (sample {len(idx_tr)})",
    )
    plt.scatter(
        X_test_ghi[idx_te, 0],
        y_test[idx_te],
        s=20,
        alpha=0.6,
        color="#FF9800",
        marker="D",
        label=f"Test actual (sample {len(idx_te)})",
    )
    plt.plot(x_line, y_line, color="#EF5350", linewidth=2, label=f"Lineare Regression: y = {m:.4f}·x + {b:.1f}")

    plt.xlabel("GHI [W/m²]")
    plt.ylabel("PV-Leistung P [W]")
    plt.title(
        "Lineare Regression: GHI vs. PV-Leistung\n"
        f"R² = {r2_lin:.3f}, MSE = {mse_lin:.1f}"
    )
    plt.legend()
    plt.tight_layout()
    plt.savefig(out_path, dpi=200)
    plt.close()
    print(f"Linear Regression Plot gespeichert: {out_path}")
    print(f"R² Linear: {r2_lin:.3f}, MSE Linear: {mse_lin:.1f}")


def plot_decision_tree(df: pd.DataFrame, out_path: Path | str = "decision_tree.png") -> None:
    plot_data = _prepare_plot_data(df)
    if plot_data is None:
        print("Keine Tagesdaten für Plot verfügbar (GHI filter).")
        return

    X_test_ghi = plot_data["X_test_ghi"]
    X_test_full = plot_data["X_test_full"]
    y_test = plot_data["y_test"]

    model = DecisionTreeRegressor(max_depth=6, random_state=42)
    model.fit(plot_data["X_train_full"], plot_data["y_train"])
    y_pred = model.predict(X_test_full)

    r2_tree = r2_score(y_test, y_pred)
    mse_tree = mean_squared_error(y_test, y_pred)

    plt.figure(figsize=(11, 6))
    plt.scatter(
        X_test_ghi[:, 0],
        y_test,
        s=20,
        alpha=0.6,
        color="#FF9800",
        marker="D",
        label="Test actual",
    )
    plt.scatter(
        X_test_ghi[:, 0],
        y_pred,
        s=30,
        alpha=0.5,
        color="#4CAF50",
        marker="x",
        label="Decision Tree prediction",
    )

    plt.xlabel("GHI [W/m²]")
    plt.ylabel("PV-Leistung P [W]")
    plt.title(
        "Decision Tree Prognose: GHI vs. PV-Leistung\n"
        f"R² = {r2_tree:.3f}, MSE = {mse_tree:.1f}"
    )
    plt.legend()
    plt.tight_layout()
    plt.savefig(out_path, dpi=200)
    plt.close()
    print(f"Decision Tree Plot gespeichert: {out_path}")
    print(f"R² Tree: {r2_tree:.3f}, MSE Tree: {mse_tree:.1f}")


def plot_models(df: pd.DataFrame) -> None:
    plot_linear_regression(df, out_path="linear_regression.png")
    plot_decision_tree(df, out_path="decision_tree.png")


def print_prediction(
    hour: int,
    month: int,
    system_size: float,
    losses_pct: float,
    weather: dict[str, float],
    p_lin: float,
    p_tree: float,
) -> None:
    month_names = {
        1: "Jan",
        2: "Feb",
        3: "Mär",
        4: "Apr",
        5: "Mai",
        6: "Jun",
        7: "Jul",
        8: "Aug",
        9: "Sep",
        10: "Okt",
        11: "Nov",
        12: "Dez",
    }
    print("\nPV-Ertragsprognose München")
    print("--------------------------")
    print(f"Stunde: {hour:02d}:00 | Monat: {month} ({month_names.get(month, '???')})")
    print(f"Systemgröße: {system_size:.2f} kWp | Verluste: {losses_pct:.1f} %")
    print(
        f"Wetter-Mittelwert: T2m={weather['T2m']:.1f} °C, Gb={weather['Gb(i)']:.0f} W/m², Gd={weather['Gd(i)']:.0f} W/m²"
    )
    print(f"LinearRegression: {p_lin:7.2f} kW")
    print(f"DecisionTree:     {p_tree:7.2f} kW")
    print(f"Differenz:        {abs(p_lin - p_tree):7.2f} kW")


def print_annual_prediction(
    system_size: float,
    losses_pct: float,
    kwh_lin: float,
    kwh_tree: float,
) -> None:
    print("\nPV-Ertragsprognose München - Ganzes Jahr")
    print("----------------------------------------")
    print(f"Systemgröße: {system_size:.2f} kWp | Verluste: {losses_pct:.1f} %")
    print(f"Jahresertrag (kWh):")
    print(f"  LinearRegression: {kwh_lin:9.2f} kWh")
    print(f"  DecisionTree:     {kwh_tree:9.2f} kWh")
    print(f"  Differenz:        {abs(kwh_lin - kwh_tree):9.2f} kWh")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="PV-Ertragsprognose für München")
    parser.add_argument("--size", type=float, help="Systemgröße in kWp")
    parser.add_argument("--loss", type=float, default=14.0, help="Verluste in Prozent")
    parser.add_argument("--annual", action="store_true", help="Jahresertrag basierend auf historischen Stundenwerten berechnen")
    parser.add_argument("--plot", action="store_true", help="Erstelle zwei PNG-Dateien: linear_regression.png und decision_tree.png")
    parser.add_argument("--hour", type=int, help="Stunde (0-23)")
    parser.add_argument("--month", type=int, help="Monat (1-12)")
    parser.add_argument(
        "--data",
        type=Path,
        default=DATA_FILE,
        help="Pfad zur CSV-Datei mit München-Daten",
    )
    return parser.parse_args()


def ask_value(prompt: str, default: float, min_value: float, max_value: float) -> float:
    while True:
        text = input(f"{prompt} [{default}]: ").strip()
        if text == "":
            return default
        try:
            value = float(text.replace(",", "."))
        except ValueError:
            print("Bitte eine gültige Zahl eingeben.")
            continue
        if value < min_value or value > max_value:
            print(f"Bitte einen Wert zwischen {min_value} und {max_value} eingeben.")
            continue
        return value


def main() -> None:
    args = parse_args()
    df = load_munich_data(args.data)
    X, y = prepare_features(df)
    model_lin, model_tree = train_models(X, y)

    if args.size is None:
        # Für nicht-interaktive Modi (--annual oder --plot) Standardwert verwenden
        if args.annual or args.plot:
            args.size = 1.0
        else:
            args.size = ask_value("Systemgröße in kWp", 1.0, 0.1, 20.0)

    if args.annual:
        kwh_lin = predict_annual_energy(model_lin, X, args.size, args.loss)
        kwh_tree = predict_annual_energy(model_tree, X, args.size, args.loss)
        print_annual_prediction(args.size, args.loss, kwh_lin, kwh_tree)
        return
    if args.plot:
        plot_models(df)
        return

    if args.hour is None:
        args.hour = int(ask_value("Stunde (0-23)", 10, 0, 23))
    if args.month is None:
        args.month = int(ask_value("Monat (1-12)", 6, 1, 12))

    weather = get_average_weather(df, args.hour, args.month)
    if weather is None:
        raise ValueError(f"Keine historischen Daten für Stunde {args.hour} im Monat {args.month} gefunden.")

    p_lin, p_tree = predict_power(model_lin, model_tree, args.size, args.loss, args.hour, args.month, weather)
    print_prediction(args.hour, args.month, args.size, args.loss, weather, p_lin, p_tree)


if __name__ == "__main__":
    main()
