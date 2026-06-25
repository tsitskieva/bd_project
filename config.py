from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
DATA_DIR = ROOT_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
MART_DIR = DATA_DIR / "mart"
MODELS_DIR = ROOT_DIR / "models"
REPORTS_DIR = ROOT_DIR / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"
RAW_DATA_PATH = RAW_DIR / "web_tech_market_raw.csv"
CLEAN_DATA_PATH = PROCESSED_DIR / "web_tech_market_clean.csv"
FEATURE_DATA_PATH = PROCESSED_DIR / "web_tech_market_features.csv"
PROFESSION_SKILLS_PATH = RAW_DIR / "profession_skill_matrix.csv"
CITY_PROFESSION_MARKET_PATH = RAW_DIR / "city_profession_market.csv"
SKILL_MARKET_DEMAND_PATH = RAW_DIR / "skill_market_demand.csv"
DB_PATH = MART_DIR / "webtech_market.sqlite"
MODEL_PATH = MODELS_DIR / "market_demand_model.joblib"
METRICS_PATH = REPORTS_DIR / "model_metrics.csv"
FORECAST_PATH = REPORTS_DIR / "market_forecast_12m.csv"
RANDOM_STATE = 42
PROJECT_VERSION = "Версия 7"
