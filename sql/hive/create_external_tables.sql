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