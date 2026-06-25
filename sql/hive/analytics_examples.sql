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