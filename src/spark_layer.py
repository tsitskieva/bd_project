from __future__ import annotations

from pathlib import Path
import pandas as pd


def write_hive_assets(project_root: Path) -> None:
    sql_dir = project_root / 'sql' / 'hive'
    sql_dir.mkdir(parents=True, exist_ok=True)
    create_sql = """
create database if not exists webtech_market;
use webtech_market;

create external table if not exists market_observations (
    date string,
    year int,
    month int,
    technology string,
    category string,
    region string,
    hh_vacancies int,
    freelance_projects int,
    ru_open_source_activity double,
    package_downloads_ru_m double,
    yandex_search_interest double,
    course_enrollments int,
    avg_salary_rub double,
    company_adoption_rate double,
    developer_sentiment double,
    habr_mentions int,
    stackoverflow_ru_questions int,
    security_incidents int,
    cloud_relevance double,
    russian_localization_score double,
    previous_market_demand double,
    market_demand_index double,
    quarter int,
    is_post_2022_shift int,
    is_ai_acceleration_period int
)
row format delimited
fields terminated by ','
stored as textfile
location '/user/hive/warehouse/webtech_market/market_observations';

create external table if not exists city_profession_market (
    date string,
    region string,
    profession string,
    industry string,
    experience_level string,
    profession_demand_index double,
    profession_vacancies int,
    avg_salary_rub double,
    competition_index double,
    remote_share double
)
row format delimited
fields terminated by ','
stored as textfile
location '/user/hive/warehouse/webtech_market/city_profession_market';

create external table if not exists skill_market_demand (
    date string,
    region string,
    skill string,
    skill_category string,
    skill_demand_index double,
    skill_vacancies int,
    salary_premium_rub double,
    profession_coverage int
)
row format delimited
fields terminated by ','
stored as textfile
location '/user/hive/warehouse/webtech_market/skill_market_demand';
""".strip()
    query_sql = """
use webtech_market;

select technology,
       round(avg(market_demand_index), 2) as avg_demand,
       round(avg(avg_salary_rub), 0) as avg_salary_rub,
       round(sum(hh_vacancies), 0) as total_vacancies
from market_observations
group by technology
order by avg_demand desc
limit 15;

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
limit 25;

select region,
       skill,
       round(avg(skill_demand_index), 2) as avg_demand,
       round(sum(skill_vacancies), 0) as vacancies,
       round(avg(salary_premium_rub), 0) as salary_premium_rub
from skill_market_demand
where date = (select max(date) from skill_market_demand)
group by region, skill
order by avg_demand desc
limit 30;
""".strip()
    (sql_dir / 'create_external_tables.sql').write_text(create_sql, encoding='utf-8')
    (sql_dir / 'analytics_examples.sql').write_text(query_sql, encoding='utf-8')


def run_spark_layer(clean_path: Path, city_profession_path: Path, skill_market_path: Path, project_root: Path) -> dict[str, str | int]:
    write_hive_assets(project_root)
    output_dir = project_root / 'data' / 'spark'
    output_dir.mkdir(parents=True, exist_ok=True)
    try:
        from pyspark.sql import SparkSession
        from pyspark.sql import functions as F
    except Exception as exc:
        return {'status': 'skipped', 'message': f'PySpark недоступен: {exc}. Hive SQL-скрипты созданы.'}
    try:
        spark = (
            SparkSession.builder
            .master('local[*]')
            .appName('WebTechMarketMonitorV5')
            .config('spark.sql.shuffle.partitions', '8')
            .getOrCreate()
        )
        spark.sparkContext.setLogLevel('ERROR')
        market = spark.read.option('header', True).option('inferSchema', True).csv(str(clean_path))
        professions = spark.read.option('header', True).option('inferSchema', True).csv(str(city_profession_path))
        skills = spark.read.option('header', True).option('inferSchema', True).csv(str(skill_market_path))

        tech_summary = (
            market.groupBy('technology')
            .agg(
                F.round(F.avg('market_demand_index'), 2).alias('avg_demand'),
                F.round(F.avg('avg_salary_rub'), 0).alias('avg_salary_rub'),
                F.round(F.sum('hh_vacancies'), 0).alias('total_vacancies'),
            )
            .orderBy(F.desc('avg_demand'))
        )
        tech_summary.write.mode('overwrite').parquet(str(output_dir / 'technology_summary'))

        city_summary = (
            market.groupBy('region')
            .agg(
                F.round(F.avg('market_demand_index'), 2).alias('avg_demand'),
                F.round(F.sum('hh_vacancies'), 0).alias('total_vacancies'),
                F.round(F.avg('avg_salary_rub'), 0).alias('avg_salary_rub'),
            )
            .orderBy(F.desc('avg_demand'))
        )
        city_summary.write.mode('overwrite').parquet(str(output_dir / 'city_summary'))

        latest_prof_date = professions.agg(F.max('date').alias('mx')).collect()[0]['mx']
        profession_latest = (
            professions.filter(F.col('date') == latest_prof_date)
            .groupBy('region', 'profession', 'experience_level')
            .agg(
                F.round(F.avg('profession_demand_index'), 2).alias('avg_demand'),
                F.round(F.sum('profession_vacancies'), 0).alias('vacancies'),
                F.round(F.avg('avg_salary_rub'), 0).alias('salary_rub'),
            )
            .orderBy(F.desc('avg_demand'))
        )
        profession_latest.write.mode('overwrite').parquet(str(output_dir / 'profession_latest'))

        latest_skill_date = skills.agg(F.max('date').alias('mx')).collect()[0]['mx']
        skill_latest = (
            skills.filter(F.col('date') == latest_skill_date)
            .groupBy('region', 'skill', 'skill_category')
            .agg(
                F.round(F.avg('skill_demand_index'), 2).alias('avg_demand'),
                F.round(F.sum('skill_vacancies'), 0).alias('vacancies'),
                F.round(F.avg('salary_premium_rub'), 0).alias('salary_premium_rub'),
            )
            .orderBy(F.desc('avg_demand'))
        )
        skill_latest.write.mode('overwrite').parquet(str(output_dir / 'skill_latest'))
        tech_summary.limit(20).toPandas().to_csv(output_dir / 'technology_summary_preview.csv', index=False)
        profession_latest.limit(50).toPandas().to_csv(output_dir / 'profession_latest_preview.csv', index=False)
        skill_latest.limit(50).toPandas().to_csv(output_dir / 'skill_latest_preview.csv', index=False)
        spark.stop()
        return {'status': 'ok', 'message': 'Spark-агрегации рассчитаны и сохранены в data/spark/', 'datasets': 4}
    except Exception as exc:
        pd.DataFrame([{'status': 'spark_error', 'message': str(exc)}]).to_csv(output_dir / 'spark_status.csv', index=False)
        return {'status': 'skipped', 'message': f'Spark-слой не выполнен автоматически: {exc}. Hive SQL-скрипты созданы.'}
