from config import (
    RAW_DATA_PATH,
    CLEAN_DATA_PATH,
    FEATURE_DATA_PATH,
    PROFESSION_SKILLS_PATH,
    CITY_PROFESSION_MARKET_PATH,
    SKILL_MARKET_DEMAND_PATH,
    DB_PATH,
    MODEL_PATH,
    METRICS_PATH,
    FORECAST_PATH,
    FIGURES_DIR,
    REPORTS_DIR,
    ROOT_DIR,
    RANDOM_STATE,
)
from src.analytics import build_analytics_tables
from src.data_generator import create_all_datasets
from src.spark_etl import run_spark_etl
from src.spark_layer import run_spark_layer
from src.spark_mllib_model import train_spark_mllib, make_spark_forecast
from src.storage import build_sqlite_mart
from src.visualization import build_report_figures


def main() -> None:
    print('1/9 Data Collect: подготовка источников данных')
    datasets = create_all_datasets(
        RAW_DATA_PATH,
        PROFESSION_SKILLS_PATH,
        CITY_PROFESSION_MARKET_PATH,
        SKILL_MARKET_DEMAND_PATH,
        seed=RANDOM_STATE,
    )
    print(f"Рынок технологий: {len(datasets['market'])} строк")
    print(f"Матрица профессий и навыков: {len(datasets['profession_skills'])} строк")
    print(f"Рынок профессий по городам: {len(datasets['city_profession'])} строк")
    print(f"Рынок навыков по городам: {len(datasets['skill_market'])} строк")

    print('2/9 Spark ETL: bronze/silver/gold, очистка и feature engineering')
    spark_etl_result = run_spark_etl(RAW_DATA_PATH, CLEAN_DATA_PATH, FEATURE_DATA_PATH, ROOT_DIR)
    print(f"Silver clean rows: {spark_etl_result['clean_rows']}")
    print(f"Gold feature rows: {spark_etl_result['feature_rows']}")
    print(f"Data Lake: {spark_etl_result['lake']}")

    print('3/9 SQLite Data Mart: сервировочный слой для дашборда')
    build_sqlite_mart(
        CLEAN_DATA_PATH,
        FEATURE_DATA_PATH,
        DB_PATH,
        profession_skills_path=PROFESSION_SKILLS_PATH,
        city_profession_path=CITY_PROFESSION_MARKET_PATH,
        skill_market_path=SKILL_MARKET_DEMAND_PATH,
    )

    print('4/9 SQL Analytics: отчётные витрины')
    build_analytics_tables(DB_PATH, REPORTS_DIR)

    print('5/9 Spark/Hive: Parquet-агрегации и Hive-совместимый слой')
    spark_result = run_spark_layer(CLEAN_DATA_PATH, CITY_PROFESSION_MARKET_PATH, SKILL_MARKET_DEMAND_PATH, ROOT_DIR)
    print(spark_result['message'])

    print('6/9 Spark MLlib: обучение моделей регрессии')
    metrics = train_spark_mllib(FEATURE_DATA_PATH, MODEL_PATH.parent, METRICS_PATH)
    print(metrics.to_string(index=False))

    print('7/9 Forecast: прогноз спроса на 12 месяцев')
    forecast = make_spark_forecast(FEATURE_DATA_PATH, FORECAST_PATH, months=12)
    print(f'Прогнозных строк: {len(forecast)}')

    print('8/9 Report Figures: графики для отчёта')
    build_report_figures(CLEAN_DATA_PATH, FORECAST_PATH, FIGURES_DIR)

    print('9/9 Готово. Запусти приложение командой: streamlit run app.py')


if __name__ == '__main__':
    main()
