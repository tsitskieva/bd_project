from __future__ import annotations

from pathlib import Path
import sqlite3
import pandas as pd


def build_sqlite_mart(clean_path: Path, feature_path: Path, db_path: Path, profession_skills_path: Path | None = None, city_profession_path: Path | None = None, skill_market_path: Path | None = None) -> None:
    clean_df = pd.read_csv(clean_path)
    feature_df = pd.read_csv(feature_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(db_path) as conn:
        clean_df.to_sql('market_observations', conn, if_exists='replace', index=False)
        feature_df.to_sql('market_features', conn, if_exists='replace', index=False)
        conn.execute('create index if not exists idx_obs_date on market_observations(date)')
        conn.execute('create index if not exists idx_obs_tech_region on market_observations(technology, region)')
        conn.execute('create index if not exists idx_features_date on market_features(date)')
        conn.execute('create index if not exists idx_features_tech_region on market_features(technology, region)')
        top_tech = clean_df.groupby('technology', as_index=False).agg(
            avg_demand=('market_demand_index', 'mean'),
            avg_vacancies=('hh_vacancies', 'mean'),
            avg_salary_rub=('avg_salary_rub', 'mean'),
            avg_adoption=('company_adoption_rate', 'mean'),
        ).sort_values('avg_demand', ascending=False)
        top_tech.to_sql('technology_summary', conn, if_exists='replace', index=False)
        category = clean_df.groupby(['date', 'category'], as_index=False).agg(
            demand=('market_demand_index', 'mean'),
            vacancies=('hh_vacancies', 'sum'),
            salary_rub=('avg_salary_rub', 'mean'),
        )
        category.to_sql('category_monthly_summary', conn, if_exists='replace', index=False)
        cities = clean_df.groupby(['date', 'region'], as_index=False).agg(
            demand=('market_demand_index', 'mean'),
            vacancies=('hh_vacancies', 'sum'),
            salary_rub=('avg_salary_rub', 'mean'),
        )
        cities.to_sql('city_monthly_summary', conn, if_exists='replace', index=False)
        if profession_skills_path and Path(profession_skills_path).exists():
            profession_skills = pd.read_csv(profession_skills_path)
            profession_skills.to_sql('profession_skill_matrix', conn, if_exists='replace', index=False)
            conn.execute('create index if not exists idx_prof_skills on profession_skill_matrix(profession, experience_level, skill)')
        if city_profession_path and Path(city_profession_path).exists():
            city_profession = pd.read_csv(city_profession_path)
            city_profession.to_sql('city_profession_market', conn, if_exists='replace', index=False)
            conn.execute('create index if not exists idx_prof_market on city_profession_market(date, region, profession, experience_level)')
            prof_summary = city_profession.groupby(['profession', 'industry', 'experience_level'], as_index=False).agg(
                demand=('profession_demand_index', 'mean'),
                vacancies=('profession_vacancies', 'sum'),
                salary_rub=('avg_salary_rub', 'mean'),
                competition=('competition_index', 'mean'),
                remote_share=('remote_share', 'mean'),
            ).sort_values('demand', ascending=False)
            prof_summary.to_sql('profession_summary', conn, if_exists='replace', index=False)
        if skill_market_path and Path(skill_market_path).exists():
            skill_market = pd.read_csv(skill_market_path)
            skill_market.to_sql('skill_market_demand', conn, if_exists='replace', index=False)
            conn.execute('create index if not exists idx_skill_market on skill_market_demand(date, region, skill)')
            skill_summary = skill_market.groupby(['skill', 'skill_category'], as_index=False).agg(
                demand=('skill_demand_index', 'mean'),
                vacancies=('skill_vacancies', 'sum'),
                salary_premium_rub=('salary_premium_rub', 'mean'),
                profession_coverage=('profession_coverage', 'max'),
            ).sort_values('demand', ascending=False)
            skill_summary.to_sql('skill_summary', conn, if_exists='replace', index=False)


def query_sql(db_path: Path, query: str) -> pd.DataFrame:
    with sqlite3.connect(db_path) as conn:
        return pd.read_sql_query(query, conn)
