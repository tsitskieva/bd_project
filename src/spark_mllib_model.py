from __future__ import annotations

from pathlib import Path
import json
import pandas as pd

TARGET = "market_demand_index"
CAT_COLS = ["technology", "category", "region"]
NUM_COLS = [
    "year", "month", "quarter", "is_post_2022_shift", "is_ai_acceleration_period",
    "hh_vacancies", "freelance_projects", "ru_open_source_activity", "package_downloads_ru_m",
    "yandex_search_interest", "course_enrollments", "avg_salary_rub", "company_adoption_rate",
    "developer_sentiment", "habr_mentions", "stackoverflow_ru_questions", "security_incidents",
    "cloud_relevance", "russian_localization_score", "previous_market_demand", "demand_lag_1",
    "demand_lag_3", "hh_vacancies_lag_1", "opensource_lag_1", "rolling_demand_3m",
    "rolling_vacancies_3m", "demand_growth_1m", "vacancy_growth_1m", "month_sin", "month_cos",
    "months_from_start",
]


def train_spark_mllib(feature_path: Path, model_dir: Path, metrics_path: Path) -> pd.DataFrame:
    from pyspark.sql import SparkSession
    from pyspark.sql import functions as F
    from pyspark.ml import Pipeline
    from pyspark.ml.feature import StringIndexer, OneHotEncoder, VectorAssembler, StandardScaler
    from pyspark.ml.regression import RandomForestRegressor, GBTRegressor, LinearRegression
    from pyspark.ml.evaluation import RegressionEvaluator

    spark = SparkSession.builder.master("local[*]").appName("webtech-market-spark-mllib").config("spark.sql.shuffle.partitions", "12").getOrCreate()
    spark.sparkContext.setLogLevel("ERROR")
    df = spark.read.option("header", True).option("inferSchema", True).csv(str(feature_path)).withColumn("date", F.to_date("date"))
    max_date = df.agg(F.max("date").alias("max_date")).collect()[0]["max_date"]
    cutoff = pd.Timestamp(max_date) - pd.DateOffset(months=8)
    train = df.filter(F.col("date") <= F.lit(str(cutoff.date())))
    test = df.filter(F.col("date") > F.lit(str(cutoff.date())))

    indexers = [StringIndexer(inputCol=c, outputCol=f"{c}_idx", handleInvalid="keep") for c in CAT_COLS]
    encoder = OneHotEncoder(inputCols=[f"{c}_idx" for c in CAT_COLS], outputCols=[f"{c}_vec" for c in CAT_COLS], handleInvalid="keep")
    assembler = VectorAssembler(inputCols=NUM_COLS + [f"{c}_vec" for c in CAT_COLS], outputCol="raw_features", handleInvalid="keep")
    scaler = StandardScaler(inputCol="raw_features", outputCol="features", withMean=False, withStd=True)

    models = {
        "SparkLinearRegression": LinearRegression(featuresCol="features", labelCol=TARGET, maxIter=35, regParam=0.1),
        "SparkRandomForest": RandomForestRegressor(featuresCol="features", labelCol=TARGET, numTrees=35, maxDepth=9, seed=42),
        "SparkGBT": GBTRegressor(featuresCol="features", labelCol=TARGET, maxIter=35, maxDepth=5, seed=42),
    }
    evaluators = {
        "mae": RegressionEvaluator(labelCol=TARGET, predictionCol="prediction", metricName="mae"),
        "rmse": RegressionEvaluator(labelCol=TARGET, predictionCol="prediction", metricName="rmse"),
        "r2": RegressionEvaluator(labelCol=TARGET, predictionCol="prediction", metricName="r2"),
    }

    rows = []
    best_name = None
    best_mae = 10**9
    best_model = None
    for name, regressor in models.items():
        pipeline = Pipeline(stages=indexers + [encoder, assembler, scaler, regressor])
        fitted = pipeline.fit(train)
        pred = fitted.transform(test)
        mae = evaluators["mae"].evaluate(pred)
        rmse = evaluators["rmse"].evaluate(pred)
        r2 = evaluators["r2"].evaluate(pred)
        avg_target = test.agg(F.avg(F.abs(F.col(TARGET))).alias("avg_target")).collect()[0]["avg_target"] or 1.0
        mape = float(mae / max(avg_target, 1.0) * 100)
        rows.append({"model": name, "mae": round(float(mae), 3), "rmse": round(float(rmse), 3), "mape_percent": round(mape, 3), "r2": round(float(r2), 4)})
        if mae < best_mae:
            best_mae = mae
            best_name = name
            best_model = fitted
    model_dir.mkdir(parents=True, exist_ok=True)
    spark_model_path = model_dir / "spark_mllib_best_model"
    if spark_model_path.exists():
        import shutil
        shutil.rmtree(spark_model_path)
    best_model.write().overwrite().save(str(spark_model_path))
    (model_dir / "spark_model_meta.json").write_text(json.dumps({"best_model": best_name, "target": TARGET}, ensure_ascii=False, indent=2), encoding="utf-8")
    metrics = pd.DataFrame(rows).sort_values("mae")
    metrics_path.parent.mkdir(parents=True, exist_ok=True)
    metrics.to_csv(metrics_path, index=False)
    spark.stop()
    return metrics


def make_spark_forecast(feature_path: Path, forecast_path: Path, months: int = 12) -> pd.DataFrame:
    # Forecast generation remains deterministic and uses the Spark-produced feature table.
    # It is intentionally separated from model training because Spark MLlib pipelines do not update lag features recursively.
    from src.modeling import make_forecast, train_models
    from config import MODEL_PATH, METRICS_PATH
    # Save a small sklearn compatibility model only for recursive forecasting step in the dashboard.
    train_models(feature_path, MODEL_PATH, METRICS_PATH)
    return make_forecast(feature_path, MODEL_PATH, forecast_path, months=months)
