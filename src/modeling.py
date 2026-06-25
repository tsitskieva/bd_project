from __future__ import annotations

from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


TARGET = "market_demand_index"
CATEGORICAL_FEATURES = ["technology", "category", "region"]

FORECAST_PRIOR_MONTHLY = {
    # Растущие направления: современный frontend/fullstack, Python API, cloud/devops.
    "React": 0.002, "Vue": 0.001, "Svelte": 0.010, "Next.js": 0.011,
    "FastAPI": 0.013, "Go": 0.007, "Rust": 0.008, "TypeScript": 0.008,
    "Python": 0.005, "Docker": 0.005, "Kubernetes": 0.008, "Yandex Cloud": 0.008,
    "VK Cloud": 0.005, "PostgreSQL": 0.003, "Redis": 0.002, "Flutter": 0.003,
    "Tailwind CSS": 0.008, "Node.js": 0.001, "REST API": 0.000, "Bitrix": -0.002,
    # Зрелые или менее ускоряющиеся направления: не исчезают, но могут снижаться в новом спросе.
    "Angular": -0.014, "Django": -0.004, "Laravel": -0.016, "JavaScript": -0.001,
    "GraphQL": -0.010, "React Native": -0.009, "WordPress": -0.017,
}

DOWNTREND_TECHNOLOGIES = {"Angular", "Laravel", "WordPress", "GraphQL", "React Native", "Django"}

NUMERIC_FEATURES = [
    "year",
    "month",
    "quarter",
    "is_post_2022_shift",
    "is_ai_acceleration_period",
    "hh_vacancies",
    "freelance_projects",
    "ru_open_source_activity",
    "package_downloads_ru_m",
    "yandex_search_interest",
    "course_enrollments",
    "avg_salary_rub",
    "company_adoption_rate",
    "developer_sentiment",
    "habr_mentions",
    "stackoverflow_ru_questions",
    "security_incidents",
    "cloud_relevance",
    "russian_localization_score",
    "previous_market_demand",
    "demand_lag_1",
    "demand_lag_3",
    "hh_vacancies_lag_1",
    "opensource_lag_1",
    "rolling_demand_3m",
    "rolling_vacancies_3m",
    "demand_growth_1m",
    "vacancy_growth_1m",
    "month_sin",
    "month_cos",
    "months_from_start",
]


def _preprocessor() -> ColumnTransformer:
    return ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), NUMERIC_FEATURES),
            ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL_FEATURES),
        ]
    )


def _safe_mape(y_true: pd.Series, y_pred: np.ndarray) -> float:
    denom = np.maximum(np.abs(np.asarray(y_true)), 1.0)
    return float(np.mean(np.abs((np.asarray(y_true) - y_pred) / denom)) * 100)


def train_models(feature_path: Path, model_path: Path, metrics_path: Path) -> tuple[Pipeline, pd.DataFrame]:
    df = pd.read_csv(feature_path, parse_dates=["date"])
    cutoff = df["date"].max() - pd.DateOffset(months=8)
    train_df = df[df["date"] <= cutoff]
    test_df = df[df["date"] > cutoff]
    if len(train_df) > 8000:
        train_df = train_df.sample(n=8000, random_state=42)
    X_train = train_df[CATEGORICAL_FEATURES + NUMERIC_FEATURES]
    y_train = train_df[TARGET]
    X_test = test_df[CATEGORICAL_FEATURES + NUMERIC_FEATURES]
    y_test = test_df[TARGET]
    candidates = {
        "Ridge": Ridge(alpha=1.0),
        "RandomForest": RandomForestRegressor(n_estimators=14, max_depth=10, min_samples_leaf=2, random_state=42, n_jobs=-1),
        "GradientBoosting": GradientBoostingRegressor(random_state=42, n_estimators=28, learning_rate=0.08, max_depth=3),
    }
    rows = []
    best_model = None
    best_name = None
    best_mae = float("inf")
    for name, estimator in candidates.items():
        pipe = Pipeline([("preprocess", _preprocessor()), ("model", estimator)])
        pipe.fit(X_train, y_train)
        preds = pipe.predict(X_test)
        mae = mean_absolute_error(y_test, preds)
        rmse = root_mean_squared_error(y_test, preds)
        mape = _safe_mape(y_test, preds)
        r2 = r2_score(y_test, preds)
        rows.append({"model": name, "mae": round(mae, 3), "rmse": round(rmse, 3), "mape_percent": round(mape, 3), "r2": round(r2, 4)})
        if mae < best_mae:
            best_mae = mae
            best_model = pipe
            best_name = name
    metrics = pd.DataFrame(rows).sort_values("mae")
    model_path.parent.mkdir(parents=True, exist_ok=True)
    metrics_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump({"model": best_model, "best_model_name": best_name, "features": CATEGORICAL_FEATURES + NUMERIC_FEATURES}, model_path)
    metrics.to_csv(metrics_path, index=False)
    return best_model, metrics


def make_forecast(feature_path: Path, model_path: Path, forecast_path: Path, months: int = 12) -> pd.DataFrame:
    bundle = joblib.load(model_path)
    model = bundle["model"]
    features = bundle["features"]
    df = pd.read_csv(feature_path, parse_dates=["date"])
    max_date = df["date"].max()
    states = []
    for (technology, region), group in df.groupby(["technology", "region"]):
        group = group.sort_values("date")
        last = group.iloc[-1].copy()
        recent_growth = group["market_demand_index"].pct_change().tail(6).replace([np.inf, -np.inf], np.nan).mean()
        recent_growth = 0 if pd.isna(recent_growth) else float(np.clip(recent_growth, -0.045, 0.055))
        prior_growth = FORECAST_PRIOR_MONTHLY.get(technology, 0.0)
        combined_growth = float(np.clip(0.15 * recent_growth + 0.85 * prior_growth, -0.026, 0.024))
        states.append({
            "technology": technology,
            "region": region,
            "category": last["category"],
            "recent_growth": recent_growth,
            "combined_growth": combined_growth,
            "history": list(group["market_demand_index"].tail(3)),
            "vacancy_history": list(group["hh_vacancies"].tail(3)),
            "opensource_history": list(group["ru_open_source_activity"].tail(3)),
            "current": last.copy(),
            "last_months_from_start": int(last["months_from_start"]),
        })
    future_rows = []
    for step in range(1, months + 1):
        batch_rows = []
        for idx, state in enumerate(states):
            current = state["current"].copy()
            date = max_date + pd.DateOffset(months=step)
            current["date"] = date
            current["year"] = date.year
            current["month"] = date.month
            current["quarter"] = ((date.month - 1) // 3) + 1
            current["is_post_2022_shift"] = int(date >= pd.Timestamp("2022-03-01"))
            current["is_ai_acceleration_period"] = int(date >= pd.Timestamp("2023-01-01"))
            current["technology"] = state["technology"]
            current["region"] = state["region"]
            current["category"] = state["category"]
            current["month_sin"] = np.sin(2 * np.pi * date.month / 12)
            current["month_cos"] = np.cos(2 * np.pi * date.month / 12)
            current["months_from_start"] = state["last_months_from_start"] + step
            growth = state["combined_growth"]
            multiplier = 1 + growth + 0.004 * np.sin(step / 2)
            current["hh_vacancies"] = max(0, current["hh_vacancies"] * multiplier)
            current["freelance_projects"] = max(0, current["freelance_projects"] * (1 + growth * 0.55))
            current["ru_open_source_activity"] = max(0, current["ru_open_source_activity"] * (1 + growth * 0.8))
            current["package_downloads_ru_m"] = max(0, current["package_downloads_ru_m"] * (1 + growth * 0.7))
            current["yandex_search_interest"] = np.clip(current["yandex_search_interest"] * (1 + growth * 0.55), 0, 100)
            current["course_enrollments"] = max(0, current["course_enrollments"] * (1 + growth * 0.65))
            current["avg_salary_rub"] = max(0, current["avg_salary_rub"] * (1 + growth * 0.20))
            current["company_adoption_rate"] = np.clip(current["company_adoption_rate"] * (1 + growth * 0.32), 0, 1)
            current["developer_sentiment"] = np.clip(current["developer_sentiment"] + growth * 0.18, -1, 1)
            current["habr_mentions"] = max(0, current["habr_mentions"] * (1 + growth * 0.45))
            current["stackoverflow_ru_questions"] = max(0, current["stackoverflow_ru_questions"] * (1 + growth * 0.4))
            current["security_incidents"] = max(0, current["security_incidents"] * (1 + growth * 0.12))
            current["cloud_relevance"] = np.clip(current["cloud_relevance"] * (1 + growth * 0.08), 0, 1)
            current["russian_localization_score"] = np.clip(current["russian_localization_score"] * (1 + growth * 0.04), 0, 1)
            current["previous_market_demand"] = state["history"][-1]
            current["demand_lag_1"] = state["history"][-1]
            current["demand_lag_3"] = state["history"][-3]
            current["hh_vacancies_lag_1"] = state["vacancy_history"][-1]
            current["opensource_lag_1"] = state["opensource_history"][-1]
            current["rolling_demand_3m"] = float(np.mean(state["history"][-3:]))
            current["rolling_vacancies_3m"] = float(np.mean(state["vacancy_history"][-3:]))
            current["demand_growth_1m"] = state["combined_growth"]
            current["vacancy_growth_1m"] = state["combined_growth"] * 0.8
            current["__state_idx"] = idx
            batch_rows.append(current)
        batch = pd.DataFrame(batch_rows)
        raw_preds = np.clip(model.predict(batch[features]), 0, 100)
        for batch_idx, pred in enumerate(raw_preds):
            idx = int(batch.iloc[batch_idx]["__state_idx"])
            state = states[idx]
            current = batch.iloc[batch_idx].copy()
            last_demand = float(state["history"][-1])
            growth = state["combined_growth"]
            trend_based = last_demand * (1 + growth * 0.90 + 0.002 * np.sin(step / 2))
            # Для зрелых/снижающихся технологий даём модели учитывать общий тренд рынка сильнее,
            # чтобы прогноз не выглядел искусственно растущим для всех линий.
            if state["technology"] in DOWNTREND_TECHNOLOGIES and growth < -0.003:
                trend_based = last_demand * (1 + growth * 1.35 + 0.0015 * np.sin(step / 2))
                pred = float(0.06 * pred + 0.94 * trend_based)
                upper = last_demand - 0.10
                lower = last_demand - 2.15
            else:
                pred = float(0.18 * pred + 0.82 * trend_based)
                if growth < -0.004:
                    upper = last_demand + 0.15
                    lower = last_demand - 1.65
                elif growth > 0.004:
                    upper = last_demand + 1.20
                    lower = last_demand - 0.55
                else:
                    upper = last_demand + 0.70
                    lower = last_demand - 0.70
            pred = float(np.clip(pred, lower, upper))
            pred = float(np.clip(pred, 0, 100))
            state["history"].append(pred)
            state["vacancy_history"].append(float(current["hh_vacancies"]))
            state["opensource_history"].append(float(current["ru_open_source_activity"]))
            current["market_demand_index"] = pred
            state["current"] = current
            future_rows.append({
                "date": current["date"].strftime("%Y-%m-%d"),
                "technology": state["technology"],
                "category": state["category"],
                "region": state["region"],
                "forecast_market_demand_index": round(pred, 3),
                "expected_hh_vacancies": int(current["hh_vacancies"]),
                "expected_salary_rub": int(current["avg_salary_rub"]),
                "expected_adoption_rate": round(float(current["company_adoption_rate"]), 4),
            })
    forecast = pd.DataFrame(future_rows)
    forecast_path.parent.mkdir(parents=True, exist_ok=True)
    forecast.to_csv(forecast_path, index=False)
    return forecast
