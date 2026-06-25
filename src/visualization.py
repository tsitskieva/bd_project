from __future__ import annotations

from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd


def build_report_figures(clean_path: Path, forecast_path: Path, figures_dir: Path) -> list[Path]:
    figures_dir.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(clean_path, parse_dates=['date'])
    forecast = pd.read_csv(forecast_path, parse_dates=['date'])
    paths = []

    top = df[df['date'] == df['date'].max()].groupby('technology', as_index=False)['market_demand_index'].mean().sort_values('market_demand_index', ascending=False).head(10)
    fig, ax = plt.subplots(figsize=(11, 6))
    ax.barh(top['technology'], top['market_demand_index'])
    ax.invert_yaxis()
    ax.set_title('Россия: топ веб-технологий по текущему индексу спроса')
    ax.set_xlabel('Индекс спроса')
    fig.tight_layout()
    path = figures_dir / 'top_technologies.png'
    fig.savefig(path, dpi=160)
    plt.close(fig)
    paths.append(path)

    category = df.groupby(['date', 'category'], as_index=False)['market_demand_index'].mean()
    pivot = category.pivot(index='date', columns='category', values='market_demand_index')
    fig, ax = plt.subplots(figsize=(12, 6))
    pivot.plot(ax=ax)
    ax.set_title('Россия: динамика спроса по категориям')
    ax.set_xlabel('Дата')
    ax.set_ylabel('Средний индекс спроса')
    fig.tight_layout()
    path = figures_dir / 'category_dynamics.png'
    fig.savefig(path, dpi=160)
    plt.close(fig)
    paths.append(path)

    future = forecast.groupby(['date', 'technology'], as_index=False)['forecast_market_demand_index'].mean()
    top_names = top['technology'].head(6).tolist()
    future = future[future['technology'].isin(top_names)]
    pivot = future.pivot(index='date', columns='technology', values='forecast_market_demand_index')
    fig, ax = plt.subplots(figsize=(12, 6))
    pivot.plot(ax=ax)
    ax.set_title('Россия: прогноз спроса на 12 месяцев')
    ax.set_xlabel('Дата')
    ax.set_ylabel('Прогнозный индекс спроса')
    fig.tight_layout()
    path = figures_dir / 'forecast_12m.png'
    fig.savefig(path, dpi=160)
    plt.close(fig)
    paths.append(path)

    cities = df[df['date'] == df['date'].max()].groupby('region', as_index=False)['market_demand_index'].mean().sort_values('market_demand_index', ascending=False).head(16)
    fig, ax = plt.subplots(figsize=(11, 7))
    ax.barh(cities['region'], cities['market_demand_index'])
    ax.invert_yaxis()
    ax.set_title('Россия: спрос по городам')
    ax.set_xlabel('Индекс спроса')
    fig.tight_layout()
    path = figures_dir / 'city_demand.png'
    fig.savefig(path, dpi=160)
    plt.close(fig)
    paths.append(path)
    return paths
