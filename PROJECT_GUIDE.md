# Версия 8

В этой версии удалён лишний поясняющий текст во вкладке «Навыки» и убрана категория `Language` из пользовательских данных: языковые технологии распределены по более понятным категориям рынка. JavaScript и TypeScript отнесены к Frontend, Python — к Backend/Data-ориентированной части проекта.

# Система мониторинга и прогнозирования рынка веб-технологий в России — версия 6

Версия 6 переделана под курс по Большим данным. Дашборд остался простым для запуска, но основной конвейер перенесён на инструменты Big Data: Spark, PySpark, Spark SQL, Spark MLlib, Kafka, HDFS-ready Data Lake, Hive-compatible SQL, Jupyter.

## Быстрый запуск без Docker

Нужно установить Java 17 или Java 11, потому что PySpark работает через JVM.

```bash
cd /Users/zaira/Downloads/webtech_market_monitor_v6
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python run_pipeline.py
streamlit run app.py
```

## Запуск Big Data-инфраструктуры через Docker

```bash
cd /Users/zaira/Downloads/webtech_market_monitor_v6
bash scripts/run_bigdata_stack.sh
```

После запуска доступны:

- Kafka: `localhost:9092`
- Spark Master UI: `http://localhost:8080`
- Spark Worker UI: `http://localhost:8081`
- HDFS NameNode UI: `http://localhost:9870`
- NiFi UI: `https://localhost:8443` / admin / adminadminadmin
- Jupyter: `http://localhost:8888` token `webtech`

Остановить:

```bash
bash scripts/stop_bigdata_stack.sh
```

## Kafka-поток

Сначала запустить Docker stack, потом:

```bash
python -m src.streaming.kafka_producer
python -m src.streaming.kafka_consumer_to_bronze
```

## Что теперь используется из курса

- Hadoop/HDFS: контейнеры NameNode и DataNode, HDFS-ready layer.
- Kafka: producer, consumer, topic `webtech_market_events`.
- NiFi: контейнер NiFi для визуального flow-подхода, можно показать UI.
- Spark/PySpark: основной ETL через Spark DataFrame API.
- Spark SQL: временные представления, Hive-compatible warehouse.
- Spark MLlib: обучение моделей регрессии через Spark Pipeline.
- Hive/HiveQL: `sql/hive/create_external_tables.sql` и `sql/hive/analytics_examples.sql`.
- Parquet: bronze/silver/gold Data Lake.
- Jupyter: `notebooks/01_research_analysis.ipynb`.
- SQL/Data Mart: SQLite как serving layer для интерфейса.
- Streamlit/Plotly: визуализация результата.

## Что говорить на защите

Проект использует Lambda-like архитектуру: batch-слой строится через Spark и Parquet Data Lake, speed/streaming-слой представлен Kafka, serving layer представлен SQLite-витриной и Streamlit-дашбордом. Spark MLlib отвечает за моделирование и прогнозирование. HiveQL-скрипты показывают, как перенести таблицы в Hadoop/Hive-среду.

## Изменения версии 8

В версии 8 обновлена рыночная логика датасета и прогноза: теперь прогноз спроса не является автоматически растущим для всех технологий. В данные добавлены реалистичные сценарии:

- растущие направления: Next.js, FastAPI, TypeScript, Svelte, Kubernetes, Yandex Cloud;
- стабильные направления: React, Node.js, PostgreSQL, REST API, Vue;
- зрелые или снижающиеся направления: Angular, Laravel, WordPress, GraphQL, React Native, частично Django.

Смысл изменения: рынок веб-технологий не должен выглядеть так, будто все технологии всегда растут. Часть технологий остаётся важной и используется в существующих проектах, но новый спрос может снижаться из-за перехода команд на более современные фреймворки, fullstack-метафреймворки, cloud/devops-подходы и Python API-стек.

Для графика «Прогноз спроса на 12 месяцев» это означает, что в дашборде теперь видны разные траектории: рост, стабильность и снижение.
