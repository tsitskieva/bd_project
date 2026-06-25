from pathlib import Path
import sqlite3
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / 'data' / 'mart' / 'webtech_market.sqlite'
METRICS_PATH = ROOT / 'reports' / 'model_metrics.csv'
FORECAST_PATH = ROOT / 'reports' / 'market_forecast_12m.csv'

st.set_page_config(page_title='WebTech Russia Market Monitor', page_icon='📊', layout='wide')
st.markdown(
    """
<style>
.block-container {padding-top: 1.6rem; padding-bottom: 2rem;}
.hero {
    padding: 30px 34px;
    border-radius: 28px;
    background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 55%, #2563eb 100%);
    color: #ffffff;
    box-shadow: 0 22px 64px rgba(15, 23, 42, 0.28);
    margin-bottom: 1.25rem;
}
.hero h1 {font-size: 2.3rem; margin: 0 0 .55rem 0; color: #ffffff;}
.hero p {font-size: 1.03rem; margin: 0; color: rgba(255,255,255,0.93); max-width: 1080px;}
.badge {
    display: inline-block; padding: 7px 12px; margin-bottom: 14px; border-radius: 999px;
    background: rgba(255,255,255,0.14); color: #ffffff; border: 1px solid rgba(255,255,255,0.18);
    font-size: .82rem; font-weight: 600;
}
.section-title {font-size: 1.25rem; font-weight: 800; color: #60a5fa; margin-bottom: 0.15rem;}
.section-subtitle {font-size: .95rem; color: #a7b3c9; margin-bottom: .75rem;}
.reco-box {
    background: linear-gradient(180deg, #f8fbff 0%, #eef4ff 100%);
    color: #14213d !important; border: 1px solid #d5e3ff; border-radius: 22px;
    padding: 18px 20px; margin: 12px 0 16px 0; box-shadow: 0 10px 24px rgba(37, 99, 235, 0.08);
}
.reco-box h3 {margin: 0 0 .35rem 0; color: #10203d !important;}
.reco-box p, .reco-box div, .reco-box span, .reco-box li {color: #42526b !important;}
.tip {
    background: #ffffff; color: #14213d !important; border: 1px solid #d7e1ef; border-radius: 18px;
    padding: 14px 16px; margin: 8px 0; box-shadow: 0 8px 18px rgba(15, 23, 42, 0.06);
}
.tip b, .tip span, .tip div {color: #14213d !important;}
.soft-card {
    background: rgba(255,255,255,0.04); border: 1px solid rgba(148,163,184,0.22); border-radius: 20px;
    padding: 14px 16px; margin-top: .5rem;
}
.table-title {font-size: 1.06rem; font-weight: 760; color: #dbe7ff; margin-top: .7rem; margin-bottom: .4rem;}
.metric-help {font-size: 0.85rem; color: #94a3b8; margin-top: -8px; margin-bottom: 4px;}
.plot-caption {font-size: 0.9rem; color: #94a3b8; margin-bottom: 0.35rem;}
[data-testid='stMetric'] {
    background: #0f172a; border: 1px solid #263449; border-radius: 18px; padding: 12px 14px;
}
[data-testid='stMetricLabel'] {color: #a7b3c9 !important;}
[data-testid='stMetricValue'] {color: #f8fafc !important; font-size: 1.9rem !important;}
[data-baseweb='tag'] {background: #2563eb !important; color: #ffffff !important;}
.stTabs [data-baseweb='tab-list'] button [data-testid='stMarkdownContainer'] p {font-size: 1rem;}
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: hidden;}
[data-testid='stToolbar'] {display: none !important;}
[data-testid='stDecoration'] {display: none !important;}
[data-testid='stStatusWidget'] {display: none !important;}
[data-testid='stDeployButton'] {display: none !important;}
.stDeployButton {display: none !important;}
</style>
""",
    unsafe_allow_html=True,
)

st.markdown(
    """
<div class='hero'>
  <h1>Система мониторинга и прогнозирования рынка веб-технологий в России</h1>
  <p>Платформа анализирует спрос на технологии, профессии и навыки по городам России, строит прогноз на 12 месяцев и формирует персональные рекомендации по карьерному развитию.</p>
</div>
""",
    unsafe_allow_html=True,
)

if not DB_PATH.exists():
    st.error('Сначала запусти pipeline: python run_pipeline.py')
    st.stop()


@st.cache_data
def load_table(table: str) -> pd.DataFrame:
    with sqlite3.connect(DB_PATH) as conn:
        return pd.read_sql_query(f'select * from {table}', conn)


@st.cache_data
def load_forecast() -> pd.DataFrame:
    return pd.read_csv(FORECAST_PATH, parse_dates=['date'])


@st.cache_data
def load_metrics() -> pd.DataFrame:
    return pd.read_csv(METRICS_PATH)


def run_query(query: str) -> pd.DataFrame:
    with sqlite3.connect(DB_PATH) as conn:
        return pd.read_sql_query(query, conn)


def format_rub(value: float) -> str:
    return f"{value:,.0f} ₽".replace(',', ' ')


def build_advice(city: str, profession: str, experience: str, known_skills: list[str], profession_market: pd.DataFrame, skill_matrix: pd.DataFrame, skill_market: pd.DataFrame) -> dict:
    latest_date = profession_market['date'].max()
    current_rows = profession_market[
        (profession_market['date'] == latest_date)
        & (profession_market['region'] == city)
        & (profession_market['profession'] == profession)
        & (profession_market['experience_level'] == experience)
    ]
    if current_rows.empty:
        return {'ok': False}
    current = current_rows.iloc[0]
    req = skill_matrix[(skill_matrix['profession'] == profession) & (skill_matrix['experience_level'] == experience)].copy()
    city_skill = skill_market[(skill_market['date'] == latest_date) & (skill_market['region'] == city)].copy()
    req = req.merge(city_skill[['skill', 'skill_demand_index', 'skill_vacancies', 'salary_premium_rub']], on='skill', how='left')
    req['skill_demand_index'] = req['skill_demand_index'].fillna(req['skill_demand_index'].median())
    req['salary_premium_rub'] = req['salary_premium_rub'].fillna(0)
    req['score'] = req['importance_score'] * 0.50 + req['skill_demand_index'] * 0.35 + (req['salary_premium_rub'].clip(lower=0) / 1000) * 0.15
    known = set(known_skills)
    req['status'] = req['skill'].apply(lambda x: 'Навык уже есть' if x in known else 'Нужно добавить')
    missing = req[~req['skill'].isin(known)].sort_values(['is_core_skill', 'score'], ascending=False)
    core_missing = missing[missing['is_core_skill'] == 1]
    city_comparison = profession_market[
        (profession_market['date'] == latest_date)
        & (profession_market['profession'] == profession)
        & (profession_market['experience_level'] == experience)
    ].sort_values('profession_demand_index', ascending=False).head(10)
    same_industry = profession_market[
        (profession_market['date'] == latest_date)
        & (profession_market['region'] == city)
        & (profession_market['experience_level'] == experience)
        & (profession_market['industry'] == current['industry'])
    ].sort_values('profession_demand_index', ascending=False).head(6)
    if len(core_missing) >= 2:
        focus_skills = core_missing['skill'].head(3).tolist()
    else:
        focus_skills = missing['skill'].head(3).tolist()
    demand = float(current['profession_demand_index'])
    competition = float(current['competition_index'])
    salary = float(current['avg_salary_rub'])
    remote = float(current['remote_share'])
    missing_count = int(len(missing))
    total_required = max(1, int(len(req)))
    skill_gap_ratio = missing_count / total_required
    city_prof = profession_market[(profession_market['date'] == latest_date) & (profession_market['region'] == city)]
    city_salary_median = float(city_prof['avg_salary_rub'].median()) if not city_prof.empty else salary
    salary_position = salary / max(city_salary_median, 1)

    if skill_gap_ratio >= 0.65:
        market_status = 'профиль пока слабее требований рынка: не хватает большей части ключевых навыков, поэтому сначала нужно закрыть базовый стек профессии'
    elif competition >= 75 and demand < 55:
        market_status = 'рынок перегрет: спрос средний, а конкуренция высокая, поэтому без портфолио и точечного стека будет сложно выделиться'
    elif demand >= 68 and competition <= 55 and skill_gap_ratio <= 0.35:
        market_status = 'позиция сильная: спрос высокий, конкуренция контролируемая, а текущий набор навыков уже близок к требованиям'
    elif demand >= 62 and remote >= 0.45:
        market_status = 'направление перспективное: спрос хороший, плюс есть заметная доля удалённых вакансий, поэтому можно искать рынок шире одного города'
    elif salary_position >= 1.18 and demand >= 50:
        market_status = 'направление зарплатно привлекательное: спрос не обязательно максимальный, но уровень оплаты выше среднего по выбранному городу'
    elif competition < 45 and demand >= 50:
        market_status = 'ниша выглядит свободнее средней: конкуренция ниже, поэтому усиление нескольких важных навыков может быстро улучшить позицию кандидата'
    else:
        market_status = 'ситуация умеренная: резкого преимущества нет, поэтому стоит развивать навыки с самым высоким спросом и зарплатным эффектом'

    return {
        'ok': True,
        'current': current,
        'required': req.sort_values('score', ascending=False),
        'missing': missing,
        'city_comparison': city_comparison,
        'same_industry': same_industry,
        'focus_skills': focus_skills,
        'market_status': market_status,
    }


obs = load_table('market_observations')
obs['date'] = pd.to_datetime(obs['date'])
profession_market = load_table('city_profession_market')
profession_market['date'] = pd.to_datetime(profession_market['date'])
skill_matrix = load_table('profession_skill_matrix')
skill_market = load_table('skill_market_demand')
skill_market['date'] = pd.to_datetime(skill_market['date'])
forecast = load_forecast()
metrics = load_metrics()

techs = sorted(obs['technology'].unique())
regions = sorted(obs['region'].unique())
categories = sorted(obs['category'].unique())
professions = sorted(profession_market['profession'].unique())
experience_levels = ['Стажёр', 'Junior', 'Middle', 'Senior', 'Lead']
all_skills = sorted(skill_market['skill'].unique())

with st.sidebar:
    st.header('Фильтры рынка')
    default_techs = [x for x in ['React', 'Next.js', 'TypeScript', 'FastAPI', 'Kubernetes', 'Angular', 'Laravel', 'WordPress'] if x in techs]
    selected_techs = st.multiselect('Технологии', techs, default=default_techs)
    selected_regions = st.multiselect('Города', regions, default=regions)
    selected_categories = st.multiselect('Категории', categories, default=categories)

filtered = obs[
    obs['technology'].isin(selected_techs)
    & obs['region'].isin(selected_regions)
    & obs['category'].isin(selected_categories)
]
if filtered.empty:
    st.warning('Нет данных по выбранным фильтрам')
    st.stop()

latest_date = filtered['date'].max()
latest = filtered[filtered['date'] == latest_date]
previous = filtered[filtered['date'] == latest_date - pd.DateOffset(months=1)]
current_demand = latest['market_demand_index'].mean()
previous_demand = previous['market_demand_index'].mean() if not previous.empty else current_demand
trend_delta = current_demand - previous_demand

tab_overview, tab_career, tab_skills, tab_models, tab_data = st.tabs(['Обзор рынка', 'ИИ-консультант', 'Навыки', 'Модели и Big Data', 'Данные'])

with tab_overview:
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric('Наблюдений', f"{len(filtered):,}".replace(',', ' '))
    c2.metric('Индекс спроса', f'{current_demand:.1f}', f'{trend_delta:+.1f} за месяц')
    c3.metric('Вакансии', f"{int(filtered['hh_vacancies'].sum()):,}".replace(',', ' '))
    c4.metric('Средняя зарплата', format_rub(filtered['avg_salary_rub'].mean()))
    c5.metric('Упоминания на Хабре', f"{int(filtered['habr_mentions'].sum()):,}".replace(',', ' '))

    st.markdown("<div class='section-title'>Динамика спроса по технологиям</div><div class='section-subtitle'>Средний индекс спроса по выбранным городам и категориям</div>", unsafe_allow_html=True)
    line = filtered.groupby(['date', 'technology'], as_index=False)['market_demand_index'].mean()
    fig = px.line(line, x='date', y='market_demand_index', color='technology', markers=True, template='plotly_white')
    fig.update_layout(
        height=470,
        legend_title_text='Технология',
        xaxis_title='Ось X: месяц наблюдения',
        yaxis_title='Ось Y: индекс спроса (0–100)',
        font=dict(color='#0B1220', size=14),
        paper_bgcolor='white',
        plot_bgcolor='white',
        margin=dict(l=95, r=35, t=35, b=85),
        legend=dict(
            font=dict(color='#0B1220', size=13),
            title=dict(font=dict(color='#0B1220', size=14)),
            bgcolor='rgba(255,255,255,0.92)',
            bordercolor='rgba(15,23,42,0.18)',
            borderwidth=1,
        ),
        hoverlabel=dict(bgcolor='white', font_color='#0B1220'),
    )
    fig.update_xaxes(
        title_font=dict(color='#0B1220', size=15),
        tickfont=dict(color='#0B1220', size=12),
        showline=True,
        linewidth=1,
        linecolor='#334155',
        gridcolor='rgba(51,65,85,0.18)',
        zerolinecolor='rgba(51,65,85,0.25)',
        title_standoff=18,
    )
    fig.update_yaxes(
        title_font=dict(color='#0B1220', size=15),
        tickfont=dict(color='#0B1220', size=12),
        showline=True,
        linewidth=1,
        linecolor='#334155',
        gridcolor='rgba(51,65,85,0.18)',
        zerolinecolor='rgba(51,65,85,0.25)',
        title_standoff=18,
    )
    st.plotly_chart(fig, use_container_width=True)

    left, right = st.columns(2)
    with left:
        st.markdown("<div class='section-title'>Рейтинг технологий сейчас</div><div class='section-subtitle'>Последний месяц датасета</div>", unsafe_allow_html=True)
        top = latest.groupby('technology', as_index=False).agg(demand=('market_demand_index', 'mean'), vacancies=('hh_vacancies', 'sum'), salary=('avg_salary_rub', 'mean')).sort_values('demand', ascending=True)
        fig = px.bar(top, x='demand', y='technology', orientation='h', text='demand', template='plotly_white', color='demand', color_continuous_scale='Blues', hover_data=['vacancies', 'salary'])
        fig.update_traces(texttemplate='%{text:.1f}', textposition='outside')
        fig.update_layout(height=500, xaxis_title='Ось X: индекс спроса (0–100)', yaxis_title='Ось Y: технология', font_color='#122033', coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)
    with right:
        st.markdown("<div class='section-title'>Города: спрос, вакансии, зарплаты</div><div class='section-subtitle'>Размер точки зависит от количества вакансий</div>", unsafe_allow_html=True)
        region = filtered.groupby('region', as_index=False).agg(demand=('market_demand_index', 'mean'), vacancies=('hh_vacancies', 'sum'), salary=('avg_salary_rub', 'mean'))
        fig = px.scatter(region, x='vacancies', y='demand', size='vacancies', color='salary', color_continuous_scale='Viridis', hover_name='region', hover_data={'salary': ':.0f'}, template='plotly_white')
        fig.update_layout(height=500, xaxis_title='Ось X: количество вакансий', yaxis_title='Ось Y: индекс спроса (0–100)', font_color='#122033', coloraxis_colorbar_title='Зарплата')
        st.plotly_chart(fig, use_container_width=True)

    left, right = st.columns(2)
    with left:
        st.markdown("<div class='section-title'>Спрос по категориям</div><div class='section-subtitle'>Frontend, Backend, Cloud, DevOps, CMS и другие группы</div>", unsafe_allow_html=True)
        category = filtered.groupby(['date', 'category'], as_index=False)['market_demand_index'].mean()
        fig = px.area(category, x='date', y='market_demand_index', color='category', template='plotly_white')
        fig.update_layout(height=420, xaxis_title='Ось X: месяц наблюдения', yaxis_title='Ось Y: индекс спроса (0–100)', legend_title_text='Категория', font_color='#122033')
        st.plotly_chart(fig, use_container_width=True)
    with right:
        st.markdown("<div class='section-title'>Карта показателей рынка</div><div class='section-subtitle'>Связь зарплат, вакансий и спроса по технологиям</div>", unsafe_allow_html=True)
        bubble = filtered.groupby(['technology', 'category'], as_index=False).agg(vacancies=('hh_vacancies', 'sum'), salary=('avg_salary_rub', 'mean'), demand=('market_demand_index', 'mean'))
        fig = px.scatter(bubble, x='salary', y='vacancies', size='demand', color='category', hover_name='technology', template='plotly_white')
        fig.update_layout(height=420, xaxis_title='Ось X: средняя зарплата, ₽', yaxis_title='Ось Y: количество вакансий', legend_title_text='Категория', font_color='#122033')
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("<div class='section-title'>Прогноз спроса на 12 месяцев</div><div class='section-subtitle'>Модель использует исторические признаки, лаги, скользящие средние и рыночные индикаторы</div>", unsafe_allow_html=True)
    future = forecast[
        forecast['technology'].isin(selected_techs)
        & forecast['region'].isin(selected_regions)
        & forecast['category'].isin(selected_categories)
    ]
    future_line = future.groupby(['date', 'technology'], as_index=False)['forecast_market_demand_index'].mean()
    fig = px.line(future_line, x='date', y='forecast_market_demand_index', color='technology', markers=True, template='plotly_white')
    fig.update_layout(height=450, xaxis_title='Ось X: будущий месяц', yaxis_title='Ось Y: прогнозный индекс спроса (0–100)', legend_title_text='Технология', font_color='#122033')
    st.plotly_chart(fig, use_container_width=True)

with tab_career:
    st.markdown("""
    <div class='reco-box'>
      <h3>ИИ-консультант по карьерному развитию</h3>
      <p>Модуль оценивает город, профессию, опыт и текущие навыки, а затем предлагает персональный план повышения востребованности кандидата на рынке.</p>
    </div>
    """, unsafe_allow_html=True)

    c1, c2, c3 = st.columns(3)
    with c1:
        advisor_city = st.selectbox('Город', regions, index=regions.index('Ростов-на-Дону') if 'Ростов-на-Дону' in regions else 0)
    with c2:
        advisor_profession = st.selectbox('Профессия', professions, index=professions.index('Frontend-разработчик') if 'Frontend-разработчик' in professions else 0)
    with c3:
        advisor_experience = st.selectbox('Опыт', experience_levels, index=1)

    required_now = skill_matrix[(skill_matrix['profession'] == advisor_profession) & (skill_matrix['experience_level'] == advisor_experience)].sort_values('importance_score', ascending=False)
    suggested_skills = required_now['skill'].tolist()
    known_skills = st.multiselect('Какие навыки уже есть', all_skills, default=suggested_skills[:2])
    advice = build_advice(advisor_city, advisor_profession, advisor_experience, known_skills, profession_market, skill_matrix, skill_market)

    if advice['ok']:
        current = advice['current']
        a1, a2, a3, a4, a5 = st.columns(5)
        a1.metric('Спрос', f"{current['profession_demand_index']:.1f}")
        a2.metric('Вакансии', f"{int(current['profession_vacancies']):,}".replace(',', ' '))
        a3.metric('Зарплата', format_rub(current['avg_salary_rub']))
        a4.metric('Конкуренция', f"{current['competition_index']:.1f}")
        a5.metric('Удалёнка', f"{current['remote_share'] * 100:.0f}%")

        st.markdown(
            f"""
            <div class='tip'>
              <b>Вывод по рынку:</b> для направления <b>{advisor_profession}</b> в городе <b>{advisor_city}</b>: {advice['market_status']}. Система учитывает спрос, конкуренцию, зарплату, долю удалёнки и разрыв между текущими и требуемыми навыками.
            </div>
            """,
            unsafe_allow_html=True,
        )

        missing = advice['missing'].head(8)
        if missing.empty:
            st.success('Профиль закрывает основные требования выбранной профессии. Следующий шаг — усилить портфолио, кейсы и навыки уровня выше.')
        else:
            st.markdown("<div class='section-title'>Какие навыки добавить в первую очередь</div>", unsafe_allow_html=True)
            show_missing = missing[['skill', 'is_core_skill', 'importance_score', 'required_level', 'skill_demand_index', 'salary_premium_rub']].copy()
            show_missing['salary_premium_rub'] = show_missing['salary_premium_rub'].clip(lower=0)
            show_missing.columns = ['Навык', 'Ключевой', 'Важность', 'Уровень', 'Спрос', 'Премия к зарплате, ₽']
            st.dataframe(show_missing, use_container_width=True, hide_index=True)
            focus = advice['focus_skills']
            first_skill = focus[0] if focus else 'SQL'
            second_part = ', '.join(focus[:2]) if len(focus) >= 2 else ', '.join(focus) if focus else 'SQL'
            st.markdown(
                f"""
                <div class='tip'><b>План на 30 дней:</b> выбрать 1 основной навык — <b>{first_skill}</b>, пройти практический мини-проект и добавить его в портфолио.</div>
                <div class='tip'><b>План на 60 дней:</b> связать навыки между собой: <b>{second_part}</b> + один проект с реальной бизнес-задачей.</div>
                <div class='tip'><b>План на 90 дней:</b> собрать полноценный кейс под выбранную профессию: задача, стек, результат, метрики, скриншоты и ссылка на код.</div>
                """,
                unsafe_allow_html=True,
            )

        left, right = st.columns(2)
        with left:
            st.markdown("<div class='section-title'>Где эта профессия сильнее</div><div class='section-subtitle'>Сравнение городов для выбранной профессии и уровня опыта</div>", unsafe_allow_html=True)
            alt = advice['city_comparison'][['region', 'profession_demand_index', 'profession_vacancies', 'avg_salary_rub', 'competition_index']].copy()
            fig = px.bar(alt.sort_values('profession_demand_index'), x='profession_demand_index', y='region', orientation='h', text='profession_demand_index', template='plotly_white', color='profession_demand_index', color_continuous_scale='Blues')
            fig.update_traces(texttemplate='%{text:.1f}', textposition='outside')
            fig.update_layout(height=380, xaxis_title='Ось X: спрос на профессию (0–100)', yaxis_title='Ось Y: город', font_color='#122033', coloraxis_showscale=False)
            st.plotly_chart(fig, use_container_width=True)
        with right:
            st.markdown("<div class='section-title'>Близкие роли в той же отрасли</div><div class='section-subtitle'>Можно рассмотреть как альтернативный карьерный трек</div>", unsafe_allow_html=True)
            same = advice['same_industry'][['profession', 'profession_demand_index', 'profession_vacancies', 'avg_salary_rub', 'competition_index']].copy()
            st.dataframe(same, use_container_width=True, hide_index=True)

        st.markdown("<div class='section-title'>Карта навыков выбранной профессии</div><div class='section-subtitle'>Зелёные точки — навыки уже есть, оранжевые — навыки, которые стоит добавить</div>", unsafe_allow_html=True)
        req_plot = advice['required'].copy()
        req_plot['salary_size'] = req_plot['salary_premium_rub'].clip(lower=2000)
        fig = px.scatter(
            req_plot,
            x='importance_score',
            y='skill_demand_index',
            size='salary_size',
            color='status',
            hover_name='skill',
            template='plotly_white',
            color_discrete_map={'Навык уже есть': '#10b981', 'Нужно добавить': '#f59e0b'},
            hover_data=['required_level', 'salary_premium_rub']
        )
        fig.update_traces(marker=dict(line=dict(width=1, color='#0f172a'), opacity=0.9))
        fig.update_layout(height=440, xaxis_title='Ось X: важность навыка для профессии', yaxis_title='Ось Y: спрос на навык на рынке', legend_title_text='Статус', font_color='#122033')
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.warning('Для выбранной комбинации не найдено данных')

with tab_skills:
    st.markdown("<div class='section-title'>Аналитика навыков</div><div class='section-subtitle'>Эта вкладка отвечает на вопрос: какие конкретные навыки сейчас выгоднее развивать в выбранном городе. Система сравнивает спрос на навык, число вакансий, зарплатный эффект и количество профессий, где этот навык используется.</div>", unsafe_allow_html=True)
    s1, s2, s3 = st.columns(3)
    with s1:
        skill_city = st.selectbox('Город для анализа навыков', regions, index=regions.index('Ростов-на-Дону') if 'Ростов-на-Дону' in regions else 0, key='skill_city')
    with s2:
        skill_category = st.multiselect('Категория навыка', sorted(skill_market['skill_category'].unique()), default=sorted(skill_market['skill_category'].unique()))
    with s3:
        top_n = st.slider('Сколько навыков показать', 5, 25, 12)
    latest_skill = skill_market[(skill_market['date'] == skill_market['date'].max()) & (skill_market['region'] == skill_city) & (skill_market['skill_category'].isin(skill_category))]
    top_skills = latest_skill.groupby(['skill', 'skill_category'], as_index=False).agg(demand=('skill_demand_index', 'mean'), vacancies=('skill_vacancies', 'sum'), premium=('salary_premium_rub', 'mean'), coverage=('profession_coverage', 'max')).sort_values('demand', ascending=False).head(top_n)
    fig = px.bar(top_skills.sort_values('demand'), x='demand', y='skill', orientation='h', color='skill_category', text='demand', template='plotly_white', hover_data=['vacancies', 'premium', 'coverage'])
    fig.update_traces(texttemplate='%{text:.1f}', textposition='outside')
    fig.update_layout(height=520, xaxis_title='Ось X: индекс спроса на навык (0–100)', yaxis_title='Ось Y: навык', legend_title_text='Категория', font_color='#122033')
    st.plotly_chart(fig, use_container_width=True)
    left, right = st.columns(2)
    with left:
        st.markdown("<div class='section-title'>Навыки с максимальной зарплатной премией</div>", unsafe_allow_html=True)
        premium = latest_skill.groupby('skill', as_index=False).agg(premium=('salary_premium_rub', 'mean'), demand=('skill_demand_index', 'mean'), vacancies=('skill_vacancies', 'sum')).sort_values('premium', ascending=False).head(12)
        st.dataframe(premium, use_container_width=True, hide_index=True)
    with right:
        st.markdown("<div class='section-title'>Матрица профессий и навыков</div><div class='section-subtitle'>Видно, какие навыки обязательны для профессии и уровня опыта</div>", unsafe_allow_html=True)
        matrix_prof = st.selectbox('Профессия', professions, key='matrix_prof')
        matrix_exp = st.selectbox('Опыт', experience_levels, index=2, key='matrix_exp')
        matrix = skill_matrix[(skill_matrix['profession'] == matrix_prof) & (skill_matrix['experience_level'] == matrix_exp)].sort_values('importance_score', ascending=False)
        st.dataframe(matrix, use_container_width=True, hide_index=True)

with tab_models:
    m1, m2 = st.columns([0.9, 1.1])
    with m1:
        st.markdown("<div class='section-title'>Метрики моделей</div>", unsafe_allow_html=True)
        st.dataframe(metrics, use_container_width=True, hide_index=True)
    with m2:
        st.markdown("<div class='section-title'>Сравнение моделей по MAE</div>", unsafe_allow_html=True)
        fig = go.Figure()
        fig.add_trace(go.Bar(x=metrics['model'], y=metrics['mae'], text=metrics['mae'], textposition='outside', marker_color='#3b82f6'))
        fig.update_layout(template='plotly_white', height=320, xaxis_title='Ось X: модель', yaxis_title='Ось Y: ошибка MAE', font_color='#122033')
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("<div class='section-title'>Big Data-слой проекта</div><div class='section-subtitle'>В проекте есть Spark-слой и Hive-совместимые SQL-скрипты для демонстрации обработки данных в Big Data-архитектуре.</div>", unsafe_allow_html=True)
    bigdata_info = pd.DataFrame([
        ['SQLite mart', 'data/mart/webtech_market.sqlite', 'Основное локальное хранилище и SQL-аналитика'],
        ['Spark outputs', 'data/spark/', 'Агрегаты, рассчитанные в PySpark и сохранённые в Parquet'],
        ['Hive DDL', 'sql/hive/create_external_tables.sql', 'Скрипт для создания внешних таблиц в Hive'],
        ['Hive queries', 'sql/hive/analytics_examples.sql', 'Примеры аналитических HiveQL-запросов'],
        ['Spark script', 'src/spark_layer.py', 'Локальный Spark-пайплайн для агрегаций и SQL-аналитики'],
    ], columns=['Компонент', 'Путь', 'Назначение'])
    st.dataframe(bigdata_info, use_container_width=True, hide_index=True)

    st.markdown("<div class='section-title'>Аналитический SQL-запрос</div><div class='section-subtitle'>Можно менять запрос и получать данные из SQLite-хранилища</div>", unsafe_allow_html=True)
    query = st.text_area('SQL', """select profession, region, experience_level,
       round(avg(profession_demand_index), 2) as demand,
       round(sum(profession_vacancies), 0) as vacancies,
       round(avg(avg_salary_rub), 0) as salary_rub
from city_profession_market
where date = (select max(date) from city_profession_market)
group by profession, region, experience_level
order by demand desc
limit 25""", height=170)
    try:
        st.dataframe(run_query(query), use_container_width=True, hide_index=True)
    except Exception as exc:
        st.error(str(exc))

with tab_data:
    d1, d2, d3, d4 = st.columns(4)
    d1.metric('Технологии', len(techs))
    d2.metric('Города', len(regions))
    d3.metric('Профессии', len(professions))
    d4.metric('Навыки', len(all_skills))
    st.markdown("<div class='section-title'>Фрагмент рыночного датасета</div>", unsafe_allow_html=True)
    st.dataframe(filtered.sort_values('date', ascending=False).head(120), use_container_width=True, hide_index=True)
    st.markdown("<div class='section-title'>Фрагмент датасета профессий</div>", unsafe_allow_html=True)
    prof_view = profession_market[profession_market['date'] == profession_market['date'].max()].sort_values('profession_demand_index', ascending=False).head(120)
    st.dataframe(prof_view, use_container_width=True, hide_index=True)
    st.markdown("<div class='section-title'>Фрагмент датасета навыков</div>", unsafe_allow_html=True)
    skill_view = skill_market[skill_market['date'] == skill_market['date'].max()].sort_values('skill_demand_index', ascending=False).head(120)
    st.dataframe(skill_view, use_container_width=True, hide_index=True)
