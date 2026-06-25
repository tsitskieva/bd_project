from __future__ import annotations

from pathlib import Path
import pandas as pd
from src.storage import query_sql


def build_analytics_tables(db_path: Path, output_dir: Path) -> dict[str, pd.DataFrame]:
    output_dir.mkdir(parents=True, exist_ok=True)
    queries = {
        'top_technologies': """
            select technology,
                   round(avg(market_demand_index), 2) as avg_demand,
                   round(avg(company_adoption_rate), 3) as avg_adoption,
                   round(avg(avg_salary_rub), 0) as avg_salary_rub,
                   round(avg(hh_vacancies), 0) as avg_hh_vacancies,
                   round(avg(habr_mentions), 0) as avg_habr_mentions
            from market_observations
            group by technology
            order by avg_demand desc
            limit 15
        """,
        'fastest_growing': """
            with first_last as (
                select technology,
                       min(date) as first_date,
                       max(date) as last_date
                from market_observations
                group by technology
            ), values_table as (
                select o.technology,
                       avg(case when o.date = f.first_date then market_demand_index end) as first_demand,
                       avg(case when o.date = f.last_date then market_demand_index end) as last_demand
                from market_observations o
                join first_last f on o.technology = f.technology
                group by o.technology
            )
            select technology,
                   round(first_demand, 2) as first_demand,
                   round(last_demand, 2) as last_demand,
                   round((last_demand - first_demand) / first_demand * 100, 2) as growth_percent
            from values_table
            order by growth_percent desc
            limit 12
        """,
        'city_demand': """
            select region,
                   round(avg(market_demand_index), 2) as avg_demand,
                   round(sum(hh_vacancies), 0) as total_hh_vacancies,
                   round(avg(avg_salary_rub), 0) as avg_salary_rub
            from market_observations
            group by region
            order by avg_demand desc
        """,
        'category_last_month': """
            select category,
                   round(avg(market_demand_index), 2) as demand,
                   round(sum(hh_vacancies), 0) as vacancies,
                   round(avg(company_adoption_rate), 3) as adoption,
                   round(avg(avg_salary_rub), 0) as salary_rub
            from market_observations
            where date = (select max(date) from market_observations)
            group by category
            order by demand desc
        """,
        'top_professions': """
            select profession,
                   industry,
                   experience_level,
                   round(avg(profession_demand_index), 2) as avg_demand,
                   round(sum(profession_vacancies), 0) as vacancies,
                   round(avg(avg_salary_rub), 0) as salary_rub,
                   round(avg(competition_index), 2) as competition
            from city_profession_market
            where date = (select max(date) from city_profession_market)
            group by profession, industry, experience_level
            order by avg_demand desc
            limit 25
        """,
        'top_skills': """
            select skill,
                   skill_category,
                   round(avg(skill_demand_index), 2) as avg_demand,
                   round(sum(skill_vacancies), 0) as vacancies,
                   round(avg(salary_premium_rub), 0) as salary_premium_rub,
                   max(profession_coverage) as profession_coverage
            from skill_market_demand
            where date = (select max(date) from skill_market_demand)
            group by skill, skill_category
            order by avg_demand desc
            limit 30
        """,
        'city_profession_demand': """
            select region,
                   profession,
                   experience_level,
                   round(avg(profession_demand_index), 2) as avg_demand,
                   round(sum(profession_vacancies), 0) as vacancies,
                   round(avg(avg_salary_rub), 0) as salary_rub
            from city_profession_market
            where date = (select max(date) from city_profession_market)
            group by region, profession, experience_level
            order by avg_demand desc
            limit 200
        """,
    }
    tables = {}
    for name, query in queries.items():
        table = query_sql(db_path, query)
        table.to_csv(output_dir / f'{name}.csv', index=False)
        tables[name] = table
    return tables
