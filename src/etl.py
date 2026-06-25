from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd


def clean_market_data(raw_path: Path, clean_path: Path) -> pd.DataFrame:
    df = pd.read_csv(raw_path)
    df.columns = [c.strip().lower() for c in df.columns]
    df["date"] = pd.to_datetime(df["date"])
    df = df.drop_duplicates()
    numeric_cols = [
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
        "market_demand_index",
    ]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df[numeric_cols] = df.groupby(["technology", "region"], group_keys=False)[numeric_cols].apply(lambda x: x.interpolate().ffill().bfill())
    df["month"] = df["date"].dt.month
    df["year"] = df["date"].dt.year
    df["quarter"] = df["date"].dt.quarter
    df["is_post_2022_shift"] = (df["date"] >= pd.Timestamp("2022-03-01")).astype(int)
    df["is_ai_acceleration_period"] = (df["date"] >= pd.Timestamp("2023-01-01")).astype(int)
    df["date"] = df["date"].dt.strftime("%Y-%m-%d")
    clean_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(clean_path, index=False)
    return df


def build_feature_table(clean_path: Path, feature_path: Path) -> pd.DataFrame:
    df = pd.read_csv(clean_path, parse_dates=["date"])
    df = df.sort_values(["technology", "region", "date"])
    group_cols = ["technology", "region"]
    df["demand_lag_1"] = df.groupby(group_cols)["market_demand_index"].shift(1)
    df["demand_lag_3"] = df.groupby(group_cols)["market_demand_index"].shift(3)
    df["hh_vacancies_lag_1"] = df.groupby(group_cols)["hh_vacancies"].shift(1)
    df["opensource_lag_1"] = df.groupby(group_cols)["ru_open_source_activity"].shift(1)
    df["rolling_demand_3m"] = df.groupby(group_cols)["market_demand_index"].transform(lambda x: x.shift(1).rolling(3).mean())
    df["rolling_vacancies_3m"] = df.groupby(group_cols)["hh_vacancies"].transform(lambda x: x.shift(1).rolling(3).mean())
    df["demand_growth_1m"] = df.groupby(group_cols)["market_demand_index"].pct_change().replace([np.inf, -np.inf], np.nan)
    df["vacancy_growth_1m"] = df.groupby(group_cols)["hh_vacancies"].pct_change().replace([np.inf, -np.inf], np.nan)
    df["month_sin"] = np.sin(2 * np.pi * df["month"] / 12)
    df["month_cos"] = np.cos(2 * np.pi * df["month"] / 12)
    df["months_from_start"] = ((df["date"].dt.year - df["date"].dt.year.min()) * 12 + df["date"].dt.month - df["date"].dt.month.min()).astype(int)
    df = df.dropna().reset_index(drop=True)
    df["date"] = df["date"].dt.strftime("%Y-%m-%d")
    feature_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(feature_path, index=False)
    return df
