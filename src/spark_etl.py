from __future__ import annotations

from pathlib import Path


def _single_part_csv(spark_df, output_path: Path) -> None:
    import shutil
    tmp_dir = output_path.parent / f"_{output_path.stem}_spark_tmp"
    if tmp_dir.exists():
        shutil.rmtree(tmp_dir)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    spark_df.coalesce(1).write.mode("overwrite").option("header", True).csv(str(tmp_dir))
    part = next(tmp_dir.glob("part-*.csv"))
    if output_path.exists():
        output_path.unlink()
    part.replace(output_path)
    shutil.rmtree(tmp_dir)


def run_spark_etl(raw_path: Path, clean_path: Path, feature_path: Path, project_root: Path) -> dict[str, int | str]:
    from pyspark.sql import SparkSession, Window
    from pyspark.sql import functions as F

    spark = (
        SparkSession.builder
        .master("local[*]")
        .appName("webtech-market-spark-etl")
        .config("spark.sql.shuffle.partitions", "12")
        .config("spark.sql.warehouse.dir", str(project_root / "data" / "hive_warehouse"))
        .enableHiveSupport()
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("ERROR")

    lake_dir = project_root / "data" / "lake"
    bronze_dir = lake_dir / "bronze" / "market_observations"
    silver_dir = lake_dir / "silver" / "market_observations_clean"
    gold_dir = lake_dir / "gold" / "market_features"
    lake_dir.mkdir(parents=True, exist_ok=True)

    raw = spark.read.option("header", True).option("inferSchema", True).csv(str(raw_path))
    raw.write.mode("overwrite").parquet(str(bronze_dir))

    numeric_cols = [
        "hh_vacancies", "freelance_projects", "ru_open_source_activity", "package_downloads_ru_m",
        "yandex_search_interest", "course_enrollments", "avg_salary_rub", "company_adoption_rate",
        "developer_sentiment", "habr_mentions", "stackoverflow_ru_questions", "security_incidents",
        "cloud_relevance", "russian_localization_score", "previous_market_demand", "market_demand_index",
    ]

    clean = raw.dropDuplicates()
    clean = clean.withColumn("date", F.to_date("date"))
    for col in numeric_cols:
        clean = clean.withColumn(col, F.col(col).cast("double"))
    clean = (
        clean
        .withColumn("year", F.year("date"))
        .withColumn("month", F.month("date"))
        .withColumn("quarter", F.quarter("date"))
        .withColumn("is_post_2022_shift", F.when(F.col("date") >= F.lit("2022-03-01"), F.lit(1)).otherwise(F.lit(0)))
        .withColumn("is_ai_acceleration_period", F.when(F.col("date") >= F.lit("2023-01-01"), F.lit(1)).otherwise(F.lit(0)))
    )
    for col in numeric_cols:
        clean = clean.withColumn(col, F.coalesce(F.col(col), F.lit(0.0)))

    clean = clean.repartition("region", "technology")
    clean.write.mode("overwrite").partitionBy("year", "month").parquet(str(silver_dir))
    _single_part_csv(clean.orderBy("date", "region", "technology"), clean_path)

    w = Window.partitionBy("technology", "region").orderBy("date")
    rolling = w.rowsBetween(-3, -1)
    features = (
        clean
        .withColumn("demand_lag_1", F.lag("market_demand_index", 1).over(w))
        .withColumn("demand_lag_3", F.lag("market_demand_index", 3).over(w))
        .withColumn("hh_vacancies_lag_1", F.lag("hh_vacancies", 1).over(w))
        .withColumn("opensource_lag_1", F.lag("ru_open_source_activity", 1).over(w))
        .withColumn("rolling_demand_3m", F.avg("market_demand_index").over(rolling))
        .withColumn("rolling_vacancies_3m", F.avg("hh_vacancies").over(rolling))
        .withColumn("prev_demand", F.lag("market_demand_index", 1).over(w))
        .withColumn("prev_vacancies", F.lag("hh_vacancies", 1).over(w))
        .withColumn("demand_growth_1m", F.when(F.col("prev_demand") > 0, (F.col("market_demand_index") - F.col("prev_demand")) / F.col("prev_demand")).otherwise(F.lit(0.0)))
        .withColumn("vacancy_growth_1m", F.when(F.col("prev_vacancies") > 0, (F.col("hh_vacancies") - F.col("prev_vacancies")) / F.col("prev_vacancies")).otherwise(F.lit(0.0)))
        .withColumn("month_sin", F.sin(F.lit(2 * 3.141592653589793) * F.col("month") / F.lit(12)))
        .withColumn("month_cos", F.cos(F.lit(2 * 3.141592653589793) * F.col("month") / F.lit(12)))
        .withColumn("months_from_start", (F.col("year") - F.lit(2021)) * F.lit(12) + F.col("month") - F.lit(1))
        .drop("prev_demand", "prev_vacancies")
        .dropna()
    )
    features.write.mode("overwrite").partitionBy("year", "month").parquet(str(gold_dir))
    _single_part_csv(features.orderBy("date", "region", "technology"), feature_path)

    clean.createOrReplaceTempView("market_observations")
    spark.sql("create database if not exists webtech_market")
    spark.sql("drop table if exists webtech_market.market_observations")
    spark.sql(f"create table webtech_market.market_observations using parquet location '{silver_dir.as_posix()}'")
    spark.sql("drop table if exists webtech_market.market_features")
    spark.sql(f"create table webtech_market.market_features using parquet location '{gold_dir.as_posix()}'")

    rows_clean = clean.count()
    rows_features = features.count()
    spark.stop()
    return {"clean_rows": rows_clean, "feature_rows": rows_features, "lake": str(lake_dir)}
