# Big Data-архитектура проекта

Проект переделан под инструменты курса. Дашборд остался таким же удобным, но под капотом используется архитектура Big Data.

## Что используется

| Этап | Инструменты | Где в проекте |
|---|---|---|
| Исследовательский анализ | Jupyter Notebook, pandas | `notebooks/01_research_analysis.ipynb` |
| Приём событий | Kafka Producer/Consumer | `src/streaming/` |
| Потоковый/буферный слой | Apache Kafka | `infrastructure/docker-compose.yml` |
| ETL | Apache Spark / PySpark DataFrame API | `src/spark_etl.py` |
| Хранилище Data Lake | Parquet, bronze/silver/gold | `data/lake/` |
| Распределённое хранилище | HDFS через Docker | `infrastructure/docker-compose.yml` |
| Табличная аналитика | Spark SQL + Hive-compatible scripts | `sql/hive/` |
| ML | Spark MLlib | `src/spark_mllib_model.py` |
| Сервировочный слой | SQLite data mart для интерфейса | `data/mart/webtech_market.sqlite` |
| Визуализация | Streamlit + Plotly | `app.py` |

## Логика конвейера

1. `data_generator.py` создаёт исходные таблицы как источники данных.
2. `spark_etl.py` читает raw CSV через Spark, пишет bronze Parquet, чистит данные, пишет silver Parquet и строит gold feature table.
3. `storage.py` формирует SQLite-витрину для быстрого Streamlit-дашборда.
4. `spark_layer.py` строит дополнительные Spark-агрегации и Hive-compatible слой.
5. `spark_mllib_model.py` обучает модели через Spark MLlib.
6. `app.py` показывает результат пользователю.

## Зачем оставлен SQLite

SQLite не заменяет Big Data-слой. Он используется как serving layer: после Spark/Hive-обработки дашборду нужна быстрая локальная витрина. Это нормальная схема: тяжёлая обработка делается в Spark/Data Lake, а пользовательский интерфейс читает подготовленную витрину.

## Kafka

Kafka используется как реальный потоковый компонент. Producer отправляет события рынка технологий в topic `webtech_market_events`, consumer сохраняет их в bronze streaming-зону `data/lake/bronze_stream/`.

## HDFS

В Docker Compose добавлены NameNode и DataNode. Это позволяет показать работу HDFS-инфраструктуры. Для локального MacBook основные файлы также сохраняются в `data/lake/`, а перенос в HDFS можно выполнить командами `hdfs dfs -put` внутри контейнера Hadoop.

## Hive

В папке `sql/hive/` лежат DDL и аналитические запросы. Их можно запускать в Hive/Beeline в Hadoop-среде. В локальном режиме Spark создаёт Hive-compatible warehouse.
