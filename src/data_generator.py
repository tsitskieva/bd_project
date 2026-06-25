from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd


TECHNOLOGIES = [
    {"technology": "React", "category": "Frontend", "base": 70, "trend": 0.02, "maturity": 0.92, "localization": 0.92},
    {"technology": "Vue", "category": "Frontend", "base": 47, "trend": 0.00, "maturity": 0.78, "localization": 0.94},
    {"technology": "Angular", "category": "Frontend", "base": 45, "trend": -0.12, "maturity": 0.86, "localization": 0.88},
    {"technology": "Svelte", "category": "Frontend", "base": 24, "trend": 0.10, "maturity": 0.48, "localization": 0.74},
    {"technology": "Next.js", "category": "Fullstack", "base": 43, "trend": 0.12, "maturity": 0.65, "localization": 0.86},
    {"technology": "Node.js", "category": "Backend", "base": 61, "trend": 0.01, "maturity": 0.88, "localization": 0.91},
    {"technology": "Django", "category": "Backend", "base": 40, "trend": -0.02, "maturity": 0.76, "localization": 0.89},
    {"technology": "FastAPI", "category": "Backend", "base": 34, "trend": 0.14, "maturity": 0.55, "localization": 0.84},
    {"technology": "Laravel", "category": "Backend", "base": 33, "trend": -0.13, "maturity": 0.70, "localization": 0.83},
    {"technology": "Go", "category": "Backend", "base": 39, "trend": 0.07, "maturity": 0.63, "localization": 0.87},
    {"technology": "Rust", "category": "Systems", "base": 19, "trend": 0.08, "maturity": 0.44, "localization": 0.66},
    {"technology": "TypeScript", "category": "Frontend", "base": 64, "trend": 0.07, "maturity": 0.84, "localization": 0.93},
    {"technology": "JavaScript", "category": "Frontend", "base": 74, "trend": -0.01, "maturity": 0.95, "localization": 0.96},
    {"technology": "Python", "category": "Backend", "base": 68, "trend": 0.05, "maturity": 0.91, "localization": 0.94},
    {"technology": "GraphQL", "category": "API", "base": 28, "trend": -0.08, "maturity": 0.58, "localization": 0.75},
    {"technology": "REST API", "category": "API", "base": 66, "trend": 0.00, "maturity": 0.93, "localization": 0.95},
    {"technology": "Docker", "category": "DevOps", "base": 60, "trend": 0.04, "maturity": 0.90, "localization": 0.90},
    {"technology": "Kubernetes", "category": "DevOps", "base": 47, "trend": 0.08, "maturity": 0.79, "localization": 0.84},
    {"technology": "Yandex Cloud", "category": "Cloud", "base": 34, "trend": 0.09, "maturity": 0.72, "localization": 1.00},
    {"technology": "VK Cloud", "category": "Cloud", "base": 22, "trend": 0.07, "maturity": 0.59, "localization": 1.00},
    {"technology": "PostgreSQL", "category": "Database", "base": 64, "trend": 0.03, "maturity": 0.90, "localization": 0.94},
    {"technology": "Redis", "category": "Database", "base": 38, "trend": 0.01, "maturity": 0.75, "localization": 0.89},
    {"technology": "Flutter", "category": "Mobile", "base": 35, "trend": 0.04, "maturity": 0.66, "localization": 0.82},
    {"technology": "React Native", "category": "Mobile", "base": 31, "trend": -0.07, "maturity": 0.73, "localization": 0.86},
    {"technology": "Tailwind CSS", "category": "Frontend", "base": 42, "trend": 0.10, "maturity": 0.61, "localization": 0.80},
    {"technology": "Bitrix", "category": "CMS", "base": 49, "trend": -0.01, "maturity": 0.82, "localization": 1.00},
    {"technology": "WordPress", "category": "CMS", "base": 38, "trend": -0.14, "maturity": 0.87, "localization": 0.91},
]

CITIES = [
    {"region": "Москва", "market_size": 1.38, "salary_base_rub": 215000, "startup_factor": 1.20, "digitalization": 1.26},
    {"region": "Санкт-Петербург", "market_size": 1.08, "salary_base_rub": 178000, "startup_factor": 1.12, "digitalization": 1.15},
    {"region": "Ростов-на-Дону", "market_size": 0.64, "salary_base_rub": 132000, "startup_factor": 1.07, "digitalization": 1.03},
    {"region": "Казань", "market_size": 0.76, "salary_base_rub": 143000, "startup_factor": 1.09, "digitalization": 1.07},
    {"region": "Новосибирск", "market_size": 0.72, "salary_base_rub": 138000, "startup_factor": 1.06, "digitalization": 1.04},
    {"region": "Екатеринбург", "market_size": 0.78, "salary_base_rub": 146000, "startup_factor": 1.07, "digitalization": 1.06},
    {"region": "Краснодар", "market_size": 0.58, "salary_base_rub": 126000, "startup_factor": 1.06, "digitalization": 1.00},
    {"region": "Нижний Новгород", "market_size": 0.61, "salary_base_rub": 133000, "startup_factor": 1.03, "digitalization": 1.01},
    {"region": "Самара", "market_size": 0.54, "salary_base_rub": 126000, "startup_factor": 1.02, "digitalization": 0.99},
    {"region": "Воронеж", "market_size": 0.50, "salary_base_rub": 121000, "startup_factor": 1.02, "digitalization": 0.97},
    {"region": "Уфа", "market_size": 0.49, "salary_base_rub": 122000, "startup_factor": 1.01, "digitalization": 0.96},
    {"region": "Пермь", "market_size": 0.45, "salary_base_rub": 119000, "startup_factor": 0.99, "digitalization": 0.94},
    {"region": "Челябинск", "market_size": 0.46, "salary_base_rub": 120000, "startup_factor": 0.98, "digitalization": 0.94},
    {"region": "Красноярск", "market_size": 0.47, "salary_base_rub": 124000, "startup_factor": 1.00, "digitalization": 0.95},
    {"region": "Омск", "market_size": 0.40, "salary_base_rub": 114000, "startup_factor": 0.96, "digitalization": 0.91},
    {"region": "Владивосток", "market_size": 0.43, "salary_base_rub": 128000, "startup_factor": 0.99, "digitalization": 0.92},
]

PROFESSIONS = [
    {"profession": "Frontend-разработчик", "industry": "Веб-разработка", "base_demand": 1.03, "skills": ["JavaScript", "TypeScript", "React", "HTML/CSS", "REST API", "Git", "Tailwind CSS", "Vue"]},
    {"profession": "Backend-разработчик", "industry": "Веб-разработка", "base_demand": 1.08, "skills": ["Python", "Node.js", "SQL", "PostgreSQL", "REST API", "Docker", "Redis", "Go"]},
    {"profession": "Fullstack-разработчик", "industry": "Веб-разработка", "base_demand": 1.11, "skills": ["JavaScript", "TypeScript", "React", "Node.js", "PostgreSQL", "REST API", "Docker", "Next.js"]},
    {"profession": "Python Web Developer", "industry": "Backend", "base_demand": 1.02, "skills": ["Python", "Django", "FastAPI", "SQL", "PostgreSQL", "REST API", "Docker", "Git"]},
    {"profession": "JavaScript Developer", "industry": "Frontend/Backend", "base_demand": 1.04, "skills": ["JavaScript", "TypeScript", "React", "Node.js", "REST API", "Git", "Next.js"]},
    {"profession": "DevOps-инженер", "industry": "Инфраструктура", "base_demand": 1.18, "skills": ["Linux", "Docker", "Kubernetes", "CI/CD", "Monitoring", "Yandex Cloud", "Terraform", "Git"]},
    {"profession": "Cloud-инженер", "industry": "Облачные сервисы", "base_demand": 1.12, "skills": ["Yandex Cloud", "VK Cloud", "Kubernetes", "Docker", "Linux", "Terraform", "CI/CD", "Monitoring"]},
    {"profession": "Data Engineer", "industry": "Данные", "base_demand": 1.13, "skills": ["SQL", "Python", "PostgreSQL", "ETL", "Spark", "Airflow", "Docker", "Yandex Cloud"]},
    {"profession": "ML Engineer", "industry": "Искусственный интеллект", "base_demand": 1.10, "skills": ["Python", "SQL", "ML", "FastAPI", "Docker", "MLOps", "PostgreSQL", "Yandex Cloud"]},
    {"profession": "Data Analyst", "industry": "Аналитика", "base_demand": 1.00, "skills": ["SQL", "Python", "BI", "Excel", "Data Visualization", "Product Metrics", "PostgreSQL"]},
    {"profession": "Системный аналитик", "industry": "Аналитика", "base_demand": 0.97, "skills": ["SQL", "BPMN", "UML", "REST API", "Документация", "PostgreSQL", "Product Metrics"]},
    {"profession": "QA Automation Engineer", "industry": "Тестирование", "base_demand": 0.96, "skills": ["Autotests", "Python", "JavaScript", "Playwright", "Selenium", "REST API", "CI/CD", "Git"]},
    {"profession": "Mobile-разработчик", "industry": "Мобильная разработка", "base_demand": 0.90, "skills": ["Flutter", "React Native", "Dart", "JavaScript", "REST API", "Git", "UX Basics"]},
    {"profession": "UI/UX-дизайнер", "industry": "Дизайн", "base_demand": 0.78, "skills": ["Figma", "UX Research", "UI Kit", "Design Systems", "UX Basics", "Product Metrics"]},
    {"profession": "Product Manager", "industry": "Продукт", "base_demand": 0.90, "skills": ["Product Metrics", "SQL", "A/B Tests", "UX Research", "Roadmap", "Analytics"]},
    {"profession": "Project Manager в IT", "industry": "Управление", "base_demand": 0.82, "skills": ["Agile", "Scrum", "Roadmap", "Документация", "Risk Management", "Analytics"]},
    {"profession": "Bitrix-разработчик", "industry": "CMS/e-commerce", "base_demand": 0.88, "skills": ["Bitrix", "PHP", "JavaScript", "HTML/CSS", "SQL", "REST API", "Git"]},
    {"profession": "WordPress-разработчик", "industry": "CMS/e-commerce", "base_demand": 0.73, "skills": ["WordPress", "PHP", "JavaScript", "HTML/CSS", "SQL", "SEO Basics", "Git"]},
    {"profession": "E-commerce разработчик", "industry": "E-commerce", "base_demand": 0.92, "skills": ["Bitrix", "React", "Node.js", "PostgreSQL", "REST API", "Docker", "SEO Basics"]},
]

EXPERIENCE_LEVELS = [
    {"experience_level": "Стажёр", "multiplier": 0.52, "skill_level": 1},
    {"experience_level": "Junior", "multiplier": 0.70, "skill_level": 2},
    {"experience_level": "Middle", "multiplier": 1.00, "skill_level": 3},
    {"experience_level": "Senior", "multiplier": 1.38, "skill_level": 4},
    {"experience_level": "Lead", "multiplier": 1.70, "skill_level": 5},
]

TECH_SKILL_ALIASES = {
    "HTML/CSS": ["React", "Vue", "Angular", "Tailwind CSS", "WordPress", "Bitrix"],
    "Git": ["JavaScript", "Python", "Docker"],
    "SQL": ["PostgreSQL"],
    "ETL": ["Python", "PostgreSQL", "Docker"],
    "Airflow": ["Python", "Docker"],
    "Spark": ["Python", "Docker", "PostgreSQL"],
    "ML": ["Python", "FastAPI"],
    "MLOps": ["Python", "Docker", "Kubernetes"],
    "Linux": ["Docker", "Kubernetes"],
    "CI/CD": ["Docker", "Kubernetes", "Git"],
    "Monitoring": ["Docker", "Kubernetes", "Yandex Cloud"],
    "Terraform": ["Yandex Cloud", "VK Cloud", "Kubernetes"],
    "PHP": ["Laravel", "WordPress", "Bitrix"],
    "Dart": ["Flutter"],
    "Autotests": ["JavaScript", "Python"],
    "Selenium": ["JavaScript", "Python"],
    "Playwright": ["JavaScript", "TypeScript"],
    "Figma": ["HTML/CSS"],
    "UX Research": ["Product Metrics"],
    "UI Kit": ["Figma"],
    "Design Systems": ["Figma", "HTML/CSS"],
    "BI": ["SQL", "Python"],
    "Excel": ["SQL"],
    "Product Metrics": ["SQL", "Python"],
    "Data Visualization": ["BI", "Python"],
    "BPMN": ["Документация"],
    "UML": ["Документация"],
    "Документация": ["REST API"],
    "SEO Basics": ["WordPress", "Bitrix"],
    "A/B Tests": ["Product Metrics", "SQL"],
    "Roadmap": ["Product Metrics"],
    "Analytics": ["SQL", "Product Metrics"],
    "Agile": ["Roadmap"],
    "Scrum": ["Agile"],
    "Risk Management": ["Roadmap"],
    "UX Basics": ["Figma", "HTML/CSS"],
}

SKILL_BASE = {
    "JavaScript": 78, "TypeScript": 73, "React": 70, "HTML/CSS": 64, "REST API": 68, "Git": 58,
    "Tailwind CSS": 50, "Vue": 42, "Node.js": 60, "Next.js": 52, "Python": 72, "SQL": 75,
    "PostgreSQL": 68, "Docker": 64, "Kubernetes": 50, "Yandex Cloud": 39, "VK Cloud": 25, "Linux": 55,
    "CI/CD": 52, "Monitoring": 43, "Terraform": 36, "Redis": 42, "Go": 43, "Django": 37, "FastAPI": 45,
    "Spark": 40, "Airflow": 38, "ETL": 55, "ML": 48, "MLOps": 34, "BI": 47, "Excel": 46,
    "Data Visualization": 45, "Product Metrics": 41, "BPMN": 36, "UML": 33, "Документация": 42,
    "Autotests": 43, "Playwright": 37, "Selenium": 34, "Flutter": 35, "React Native": 30, "Dart": 25,
    "Figma": 36, "UX Research": 32, "UI Kit": 28, "Design Systems": 30, "Bitrix": 45, "WordPress": 34,
    "PHP": 38, "SEO Basics": 27, "A/B Tests": 31, "Roadmap": 35, "Analytics": 42, "Agile": 39,
    "Scrum": 35, "Risk Management": 28, "UX Basics": 30, "Laravel": 30, "GraphQL": 26,
}

SKILL_TREND = {
    "JavaScript": -0.01, "TypeScript": 0.07, "React": 0.03, "HTML/CSS": -0.01, "REST API": 0.00, "Git": 0.00,
    "Tailwind CSS": 0.09, "Vue": -0.03, "Node.js": 0.01, "Next.js": 0.10, "Python": 0.05, "SQL": 0.02,
    "PostgreSQL": 0.04, "Docker": 0.04, "Kubernetes": 0.08, "Yandex Cloud": 0.09, "VK Cloud": 0.06, "Linux": 0.01,
    "CI/CD": 0.04, "Monitoring": 0.03, "Terraform": 0.06, "Redis": 0.02, "Go": 0.06, "Django": -0.02, "FastAPI": 0.12,
    "Spark": 0.04, "Airflow": 0.05, "ETL": 0.02, "ML": 0.07, "MLOps": 0.09, "BI": 0.02, "Excel": -0.02,
    "Data Visualization": 0.03, "Product Metrics": 0.04, "BPMN": 0.01, "UML": -0.01, "Документация": 0.01,
    "Autotests": 0.04, "Playwright": 0.08, "Selenium": -0.03, "Flutter": 0.03, "React Native": -0.02, "Dart": 0.02,
    "Figma": 0.01, "UX Research": 0.02, "UI Kit": -0.01, "Design Systems": 0.02, "Bitrix": -0.01, "WordPress": -0.05,
    "PHP": -0.03, "SEO Basics": -0.01, "A/B Tests": 0.03, "Roadmap": 0.02, "Analytics": 0.03, "Agile": 0.00,
    "Scrum": -0.01, "Risk Management": 0.01, "UX Basics": 0.00, "Laravel": -0.05, "GraphQL": -0.02,
}

CATEGORY_MULTIPLIER = {
    "Frontend": 1.03, "Fullstack": 1.07, "Backend": 1.05, "Systems": 0.78,
    "API": 0.92, "DevOps": 1.12, "Cloud": 1.08, "Database": 1.03, "Mobile": 0.88, "CMS": 0.86,
}


def _tech_lookup() -> dict[str, dict]:
    return {t["technology"]: t for t in TECHNOLOGIES}


def _skill_category(skill: str) -> str:
    if skill in {"React", "Vue", "HTML/CSS", "Tailwind CSS", "JavaScript", "TypeScript", "Next.js"}:
        return "frontend"
    if skill in {"Node.js", "Python", "Django", "FastAPI", "Go", "PHP", "Laravel", "REST API"}:
        return "backend"
    if skill in {"Docker", "Kubernetes", "Linux", "CI/CD", "Monitoring", "Terraform", "Yandex Cloud", "VK Cloud"}:
        return "devops/cloud"
    if skill in {"SQL", "PostgreSQL", "Redis", "ETL", "Airflow", "Spark", "BI", "Data Visualization", "Product Metrics", "Excel", "ML", "MLOps", "A/B Tests", "Analytics"}:
        return "data"
    if skill in {"Figma", "UX Research", "UI Kit", "Design Systems", "UX Basics"}:
        return "design"
    if skill in {"Agile", "Scrum", "Roadmap", "Risk Management", "Документация", "BPMN", "UML"}:
        return "product/process"
    if skill in {"Flutter", "React Native", "Dart"}:
        return "mobile"
    if skill in {"Bitrix", "WordPress", "SEO Basics"}:
        return "cms/e-commerce"
    return "hard skill"



REALISTIC_MARKET_ADJUSTMENTS = {
    # Логика основана на том, что часть зрелых/legacy-направлений остаётся на рынке,
    # но в прогнозном горизонте растёт медленнее или постепенно уступает новым стекам.
    "Angular": {"from": "2024-01-01", "monthly": -0.0065},
    "Laravel": {"from": "2024-01-01", "monthly": -0.0075},
    "WordPress": {"from": "2024-01-01", "monthly": -0.0080},
    "GraphQL": {"from": "2024-01-01", "monthly": -0.0045},
    "React Native": {"from": "2024-01-01", "monthly": -0.0045},
    "Django": {"from": "2024-01-01", "monthly": -0.0020},
    "Vue": {"from": "2024-01-01", "monthly": 0.0005},
    "React": {"from": "2024-01-01", "monthly": 0.0015},
    "Next.js": {"from": "2024-01-01", "monthly": 0.0065},
    "FastAPI": {"from": "2024-01-01", "monthly": 0.0075},
    "Svelte": {"from": "2024-01-01", "monthly": 0.0060},
    "TypeScript": {"from": "2024-01-01", "monthly": 0.0045},
    "Docker": {"from": "2024-01-01", "monthly": 0.0025},
    "Kubernetes": {"from": "2024-01-01", "monthly": 0.0045},
    "Yandex Cloud": {"from": "2024-01-01", "monthly": 0.0055},
    "VK Cloud": {"from": "2024-01-01", "monthly": 0.0040},
}


def _apply_realistic_market_adjustments(df: pd.DataFrame) -> pd.DataFrame:
    """Корректирует исторический ряд так, чтобы в данных были не только растущие,
    но и зрелые/снижающиеся технологии. Это делает прогноз визуально и логически правдоподобнее.
    """
    out = df.copy()
    out["date"] = pd.to_datetime(out["date"])
    numeric_cols = [
        "market_demand_index", "hh_vacancies", "freelance_projects", "ru_open_source_activity",
        "package_downloads_ru_m", "yandex_search_interest", "course_enrollments", "avg_salary_rub",
        "company_adoption_rate", "developer_sentiment", "habr_mentions", "stackoverflow_ru_questions",
        "cloud_relevance",
    ]
    for tech, cfg in REALISTIC_MARKET_ADJUSTMENTS.items():
        start = pd.Timestamp(cfg["from"])
        mask = (out["technology"] == tech) & (out["date"] >= start)
        if not mask.any():
            continue
        months = ((out.loc[mask, "date"].dt.year - start.year) * 12 + (out.loc[mask, "date"].dt.month - start.month)).astype(float)
        factor = np.clip(1 + cfg["monthly"] * months, 0.66, 1.22)
        # Спрос, вакансии и интерес реагируют сильнее зарплаты: зарплаты у legacy-стека не обязаны резко падать.
        out.loc[mask, "market_demand_index"] = np.clip(out.loc[mask, "market_demand_index"].to_numpy() * factor, 2, 100)
        out.loc[mask, "hh_vacancies"] = np.clip(out.loc[mask, "hh_vacancies"].to_numpy() * np.clip(factor, 0.58, 1.35), 0, None).astype(int)
        out.loc[mask, "freelance_projects"] = np.clip(out.loc[mask, "freelance_projects"].to_numpy() * np.clip(factor, 0.58, 1.30), 0, None).astype(int)
        out.loc[mask, "ru_open_source_activity"] = np.clip(out.loc[mask, "ru_open_source_activity"].to_numpy() * np.clip(factor, 0.60, 1.35), 0, None)
        out.loc[mask, "package_downloads_ru_m"] = np.clip(out.loc[mask, "package_downloads_ru_m"].to_numpy() * np.clip(factor, 0.60, 1.35), 0, None)
        out.loc[mask, "yandex_search_interest"] = np.clip(out.loc[mask, "yandex_search_interest"].to_numpy() * np.clip(factor, 0.62, 1.30), 0, 100)
        out.loc[mask, "course_enrollments"] = np.clip(out.loc[mask, "course_enrollments"].to_numpy() * np.clip(factor, 0.60, 1.35), 0, None).astype(int)
        out.loc[mask, "company_adoption_rate"] = np.clip(out.loc[mask, "company_adoption_rate"].to_numpy() * np.clip(1 + cfg["monthly"] * months * 0.35, 0.82, 1.12), 0.01, 0.98)
        out.loc[mask, "developer_sentiment"] = np.clip(out.loc[mask, "developer_sentiment"].to_numpy() + cfg["monthly"] * months * 0.18, -1, 1)
        out.loc[mask, "habr_mentions"] = np.clip(out.loc[mask, "habr_mentions"].to_numpy() * np.clip(factor, 0.62, 1.28), 0, None).astype(int)
        out.loc[mask, "stackoverflow_ru_questions"] = np.clip(out.loc[mask, "stackoverflow_ru_questions"].to_numpy() * np.clip(factor, 0.62, 1.25), 0, None).astype(int)
        out.loc[mask, "cloud_relevance"] = np.clip(out.loc[mask, "cloud_relevance"].to_numpy() * np.clip(1 + cfg["monthly"] * months * 0.20, 0.88, 1.12), 0, 1)
        out.loc[mask, "avg_salary_rub"] = np.clip(out.loc[mask, "avg_salary_rub"].to_numpy() * np.clip(1 + cfg["monthly"] * months * 0.08, 0.92, 1.08), 0, None).astype(int)
    out = out.sort_values(["technology", "region", "date"])
    out["previous_market_demand"] = out.groupby(["technology", "region"])["market_demand_index"].shift(1).fillna(out["previous_market_demand"])
    for col in ["market_demand_index", "previous_market_demand", "package_downloads_ru_m", "yandex_search_interest", "company_adoption_rate", "developer_sentiment", "cloud_relevance"]:
        out[col] = out[col].round(3)
    out["date"] = out["date"].dt.strftime("%Y-%m-%d")
    return out


def create_market_dataset(output_path: Path, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    dates = pd.date_range("2021-01-01", "2026-06-01", freq="MS")
    rows = []
    for tech in TECHNOLOGIES:
        for city in CITIES:
            previous = tech["base"] * city["digitalization"] * 0.85 + rng.normal(0, 2)
            for i, date in enumerate(dates):
                seasonal = 2.2 * np.sin(2 * np.pi * (date.month - 1) / 12) + 1.1 * np.cos(2 * np.pi * (date.month - 1) / 6)
                macro_2022 = -2.2 if pd.Timestamp("2022-03-01") <= date <= pd.Timestamp("2022-09-01") else 0
                post_2022_boost = 0
                if date >= pd.Timestamp("2022-10-01") and tech["category"] in {"Cloud", "DevOps", "Database", "Backend"}:
                    post_2022_boost += 2.0 + 0.02 * i
                ai_boost = 0
                if date >= pd.Timestamp("2023-02-01") and tech["technology"] in {"Python", "FastAPI", "PostgreSQL", "Docker", "Kubernetes", "Yandex Cloud"}:
                    ai_boost += 2.4 + 0.035 * (i - 25)
                regional_remote = 0
                if date >= pd.Timestamp("2022-01-01") and city["market_size"] < 0.75:
                    regional_remote = 1.2 + 0.015 * i
                expected = (
                    tech["base"]
                    + tech["trend"] * i
                    + (city["digitalization"] - 1) * 9
                    + post_2022_boost
                    + ai_boost
                    + regional_remote
                    + macro_2022
                    + seasonal
                )
                demand_raw = previous * 0.50 + expected * 0.50 + rng.normal(0, 2.4)
                demand = float(np.clip(demand_raw, 6, 96))
                category_multiplier = CATEGORY_MULTIPLIER[tech["category"]]
                hh_vacancies = int(np.clip(demand * 48 * city["market_size"] * category_multiplier * rng.lognormal(0, 0.16), 8, None))
                freelance_projects = int(np.clip(demand * 11 * city["startup_factor"] * (1.05 if tech["category"] in {"Frontend", "CMS", "Fullstack"} else 0.84) * rng.lognormal(0, 0.18), 3, None))
                ru_open_source_activity = int(np.clip((demand ** 1.10) * 46 * tech["maturity"] * tech["localization"] * rng.lognormal(0, 0.17), 40, None))
                package_downloads_ru_m = float(np.clip(demand * 0.84 * category_multiplier * tech["localization"] * rng.lognormal(0, 0.18), 0.02, None))
                yandex_search_interest = float(np.clip(demand + rng.normal(0, 6.0), 0, 100))
                course_enrollments = int(np.clip(demand * 58 * city["startup_factor"] * (1.10 if tech["technology"] in {"Python", "JavaScript", "React", "SQL"} else 0.90) * rng.lognormal(0, 0.18), 15, None))
                avg_salary_rub = int(city["salary_base_rub"] * (0.58 + demand / 210) * category_multiplier * (1 + rng.normal(0, 0.045)))
                adoption_rate = float(np.clip((demand / 100) * 0.72 * tech["localization"] + rng.normal(0, 0.028), 0.02, 0.95))
                developer_sentiment = float(np.clip(0.30 + demand / 230 + rng.normal(0, 0.075), -1, 1))
                habr_mentions = int(np.clip(demand * 8.5 * (1.05 + max(tech["trend"], -0.02) * 5) * rng.lognormal(0, 0.17), 2, None))
                stackoverflow_ru_questions = int(np.clip(demand * 11.5 * (1.15 - tech["maturity"] / 4) * rng.lognormal(0, 0.16), 3, None))
                security_incidents = int(np.clip((1.18 - tech["maturity"]) * demand / 13 + rng.poisson(0.9), 0, None))
                cloud_relevance = float(np.clip((1 if tech["category"] in {"Cloud", "DevOps", "Fullstack", "Backend", "Database"} else 0.35) * (0.28 + demand / 115) + rng.normal(0, 0.05), 0, 1))
                localization = float(np.clip(tech["localization"] * city["digitalization"] * (0.70 + adoption_rate / 2.4) + rng.normal(0, 0.04), 0, 1))
                target = demand * 0.48 + (hh_vacancies / (62 * city["market_size"] + 1)) * 0.19 + yandex_search_interest * 0.10 + adoption_rate * 14 * 0.09 + package_downloads_ru_m * 0.04 + habr_mentions / 28 * 0.04
                target = float(np.clip(target + rng.normal(0, 1.8), 2, 100))
                rows.append({
                    "date": date.strftime("%Y-%m-%d"),
                    "year": date.year,
                    "month": date.month,
                    "technology": tech["technology"],
                    "category": tech["category"],
                    "region": city["region"],
                    "hh_vacancies": hh_vacancies,
                    "freelance_projects": freelance_projects,
                    "ru_open_source_activity": ru_open_source_activity,
                    "package_downloads_ru_m": round(package_downloads_ru_m, 3),
                    "yandex_search_interest": round(yandex_search_interest, 3),
                    "course_enrollments": course_enrollments,
                    "avg_salary_rub": avg_salary_rub,
                    "company_adoption_rate": round(adoption_rate, 4),
                    "developer_sentiment": round(developer_sentiment, 4),
                    "habr_mentions": habr_mentions,
                    "stackoverflow_ru_questions": stackoverflow_ru_questions,
                    "security_incidents": security_incidents,
                    "cloud_relevance": round(cloud_relevance, 4),
                    "russian_localization_score": round(localization, 4),
                    "previous_market_demand": round(float(previous), 3),
                    "market_demand_index": round(target, 3),
                })
                previous = target
    df = pd.DataFrame(rows)
    df = _apply_realistic_market_adjustments(df)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)
    return df


def _build_skill_score_map(market_df: pd.DataFrame) -> dict[tuple[str, str, str], float]:
    tech_map = _tech_lookup()
    by_key = market_df.set_index(["date", "region", "technology"])["market_demand_index"].to_dict()
    dates = sorted(market_df["date"].unique())
    cities = sorted(market_df["region"].unique())
    mapping: dict[tuple[str, str, str], float] = {}
    for date in dates:
        dt = pd.Timestamp(date)
        month_idx = (dt.year - 2021) * 12 + (dt.month - 1)
        for city in cities:
            for skill, base in SKILL_BASE.items():
                linked = TECH_SKILL_ALIASES.get(skill, [skill])
                linked_values = []
                for linked_item in linked:
                    if linked_item in tech_map and (date, city, linked_item) in by_key:
                        linked_values.append(by_key[(date, city, linked_item)])
                linked_signal = np.mean(linked_values) if linked_values else base
                score = base * 0.62 + linked_signal * 0.30 + SKILL_TREND.get(skill, 0) * month_idx + 0.08 * np.sin(month_idx / 4)
                mapping[(date, city, skill)] = float(np.clip(score, 4, 98))
    return mapping


def create_profession_skill_matrix(output_path: Path, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed + 100)
    rows = []
    for profession in PROFESSIONS:
        for pos, skill in enumerate(profession["skills"]):
            base_importance = 96 - pos * 6 + rng.normal(0, 2.2)
            for exp in EXPERIENCE_LEVELS:
                required_level = min(5, max(1, exp["skill_level"] + (1 if pos < 3 and exp["skill_level"] >= 3 else 0)))
                rows.append({
                    "profession": profession["profession"],
                    "industry": profession["industry"],
                    "experience_level": exp["experience_level"],
                    "skill": skill,
                    "importance_score": round(float(np.clip(base_importance, 35, 100)), 2),
                    "required_level": required_level,
                    "is_core_skill": int(pos < 4),
                })
    df = pd.DataFrame(rows)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)
    return df


def create_city_profession_market(market_df: pd.DataFrame, output_path: Path, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed + 200)
    score_map = _build_skill_score_map(market_df)
    rows = []
    dates = sorted(market_df["date"].unique())
    for date in dates:
        dt = pd.Timestamp(date)
        month_idx = (dt.year - 2021) * 12 + (dt.month - 1)
        for city in CITIES:
            city_name = city["region"]
            for profession in PROFESSIONS:
                skill_scores = [score_map[(date, city_name, skill)] for skill in profession["skills"]]
                skill_signal = float(np.mean(skill_scores))
                for exp in EXPERIENCE_LEVELS:
                    exp_gap = exp["skill_level"] - 3
                    # Senior/Lead спрос есть, но вакансий меньше; Junior спрос ниже, конкуренция выше.
                    demand = skill_signal * profession["base_demand"] * 0.72 + (city["digitalization"] - 1) * 8 + exp_gap * 2.6 + rng.normal(0, 2.2)
                    if exp["experience_level"] in {"Стажёр", "Junior"}:
                        demand -= 5.5
                    if profession["industry"] in {"Инфраструктура", "Данные", "Искусственный интеллект"} and dt >= pd.Timestamp("2023-01-01"):
                        demand += 2.5 + 0.02 * month_idx
                    if profession["industry"] in {"CMS/e-commerce", "Мобильная разработка"}:
                        demand -= 1.8
                    demand = float(np.clip(demand, 5, 96))
                    senior_scarcity = {"Стажёр": 1.20, "Junior": 1.05, "Middle": 0.95, "Senior": 0.70, "Lead": 0.42}[exp["experience_level"]]
                    vacancies = int(np.clip(demand * 30 * city["market_size"] * profession["base_demand"] * senior_scarcity * rng.lognormal(0, 0.17), 2, None))
                    salary = int(city["salary_base_rub"] * (0.55 + demand / 185) * exp["multiplier"] * (0.92 + profession["base_demand"] / 8) * (1 + rng.normal(0, 0.045)))
                    competition = 72 - demand * 0.38 + {"Стажёр": 23, "Junior": 16, "Middle": 4, "Senior": -5, "Lead": -8}[exp["experience_level"]] + rng.normal(0, 5)
                    competition = float(np.clip(competition, 8, 98))
                    remote_share = 0.14 + demand / 260 + (0.09 if profession["industry"] in {"Веб-разработка", "Backend", "Данные", "Искусственный интеллект"} else 0) + rng.normal(0, 0.025)
                    remote_share = float(np.clip(remote_share, 0.04, 0.82))
                    rows.append({
                        "date": date,
                        "region": city_name,
                        "profession": profession["profession"],
                        "industry": profession["industry"],
                        "experience_level": exp["experience_level"],
                        "profession_demand_index": round(demand, 3),
                        "profession_vacancies": vacancies,
                        "avg_salary_rub": salary,
                        "competition_index": round(competition, 3),
                        "remote_share": round(remote_share, 4),
                    })
    df = pd.DataFrame(rows)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)
    return df


def create_skill_market_demand(market_df: pd.DataFrame, output_path: Path, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed + 300)
    score_map = _build_skill_score_map(market_df)
    all_skills = sorted({skill for profession in PROFESSIONS for skill in profession["skills"]})
    rows = []
    dates = sorted(market_df["date"].unique())
    for date in dates:
        for city in CITIES:
            city_name = city["region"]
            for skill in all_skills:
                base = score_map[(date, city_name, skill)]
                profession_count = sum(skill in p["skills"] for p in PROFESSIONS)
                ubiquity_penalty = -4 if skill in {"Git", "HTML/CSS", "Excel", "Scrum"} else 0
                demand = base * 0.86 + profession_count * 1.15 + (city["digitalization"] - 1) * 5 + ubiquity_penalty + rng.normal(0, 1.8)
                demand = float(np.clip(demand, 4, 98))
                vacancies = int(np.clip(demand * (8 + profession_count * 1.8) * city["market_size"] * rng.lognormal(0, 0.16), 2, None))
                advanced_bonus = 0
                if skill in {"Kubernetes", "Yandex Cloud", "Terraform", "Spark", "Airflow", "MLOps", "Go", "FastAPI"}:
                    advanced_bonus = 15000
                elif skill in {"Docker", "PostgreSQL", "TypeScript", "Python", "SQL", "ML", "Data Visualization"}:
                    advanced_bonus = 8000
                elif skill in {"Git", "HTML/CSS", "Excel", "Scrum"}:
                    advanced_bonus = 1500
                premium = max(0, (demand - 35) * 620 + profession_count * 650 + advanced_bonus + rng.normal(0, 1400))
                rows.append({
                    "date": date,
                    "region": city_name,
                    "skill": skill,
                    "skill_category": _skill_category(skill),
                    "skill_demand_index": round(demand, 3),
                    "skill_vacancies": vacancies,
                    "salary_premium_rub": int(np.clip(premium, 0, 65000)),
                    "profession_coverage": profession_count,
                })
    df = pd.DataFrame(rows)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)
    return df


def create_all_datasets(raw_path: Path, profession_skills_path: Path, city_profession_path: Path, skill_market_path: Path, seed: int = 42) -> dict[str, pd.DataFrame]:
    market = create_market_dataset(raw_path, seed=seed)
    profession_skills = create_profession_skill_matrix(profession_skills_path, seed=seed)
    city_profession = create_city_profession_market(market, city_profession_path, seed=seed)
    skill_market = create_skill_market_demand(market, skill_market_path, seed=seed)
    return {
        "market": market,
        "profession_skills": profession_skills,
        "city_profession": city_profession,
        "skill_market": skill_market,
    }
