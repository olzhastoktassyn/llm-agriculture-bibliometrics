"""Step 4. Figures 1-5 for the article in English and Russian (300 dpi, 9 pt text at native size).

Usage : python scripts/s04_figures.py [en|ru|all]
Input : results/prisma_log.json, results/results.json, results/keyword_clusters.json, data/processed/corpus.pkl
Output: figures/en/*.png, figures/ru/*.png
"""
import json
import sys
import warnings

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib import font_manager
from matplotlib.patches import FancyBboxPatch

from common import PROC, RES, FIG, ensure_dirs

warnings.filterwarnings('ignore')
_AVAILABLE = {f.name for f in font_manager.fontManager.ttflist}
FONT = next((f for f in ['Times New Roman', 'Liberation Serif', 'DejaVu Serif'] if f in _AVAILABLE), 'serif')
plt.rcParams.update({'font.family': FONT, 'font.size': 9,
                     'axes.spines.top': False, 'axes.spines.right': False, 'axes.edgecolor': '#52514e',
                     'axes.linewidth': 0.6, 'xtick.color': '#52514e', 'ytick.color': '#52514e',
                     'savefig.dpi': 300, 'savefig.bbox': 'tight'})
BLUE, ORANGE, AQUA, VIOLET, INK, MUTED, GRID = '#2a78d6', '#eb6834', '#1baf7a', '#6250d6', '#0b0b0b', '#52514e', '#e6e5e0'

T = {
 'en': dict(
    ident="Records identified in Scopus (14.10.2026)\nS1 reviews: {S1}; S2 original studies: {S2};\nS3 UAV/remote sensing: {S3}. Total: n = {total}",
    dup="Duplicates removed\n(EID, DOI, title)\nn = {n}", screened="Records screened\nn = {n}",
    type_year="Excluded by document type\nor year (2023–2026 only)\nn = {n}", assessed="Records assessed for topical eligibility\nn = {n}",
    rules="Excluded (rule-based):\nno model term in title or\nauthor keywords: {a}\noff-topic (wind energy,\nimage cropping): {b}\nTotal: n = {n}",
    manual="Records with agriculture only in abstract,\nscreened manually: n = {n}",
    manual_ex="Excluded: agriculture only\nan example domain: {a};\nnot agricultural: {b}\nTotal: n = {n}",
    final="Records included in bibliometric analysis\nn = {n}",
    doc={'Article': 'Article', 'Conference paper': 'Conference paper', 'Review': 'Review'},
    n_pub='Number of publications', note2026='*2026: 1 January – 14 October',
    n_full='Number of publications (full counting)', ca='Kazakhstan: 0   Central Asia (5 countries): 1',
    share='Share of publications in the year, %', yr='{y} (n = {n})', cluster='Cluster {i}',
    kw_axis='Occurrences as author keyword (mean publication year in brackets)', dec='.',
    country={}, theme={}),
 'ru': dict(
    ident="Найдено записей в Scopus (14.10.2026)\nS1 обзоры: {S1}; S2 оригинальные работы: {S2};\nS3 БПЛА/ДЗЗ: {S3}. Всего: n = {total}",
    dup="Удалены дубликаты\n(EID, DOI, название)\nn = {n}", screened="Записей для отбора\nn = {n}",
    type_year="Исключены по типу\nдокумента или году\n(только 2023–2026)\nn = {n}", assessed="Записей для тематической оценки\nn = {n}",
    rules="Исключены по правилам:\nнет термина модели\nв названии или\nключевых словах: {a}\nне по теме: {b}\nВсего: n = {n}",
    manual="Записи с аграрными терминами только\nв аннотации, ручной отбор: n = {n}",
    manual_ex="Исключены: сельское\nхозяйство лишь пример\nобласти: {a}; не аграрные: {b}\nВсего: n = {n}",
    final="Включено в библиометрический анализ\nn = {n}",
    doc={'Article': 'Статья', 'Conference paper': 'Доклад конференции', 'Review': 'Обзор'},
    n_pub='Число публикаций', note2026='*2026 г.: 1 января – 14 октября',
    n_full='Число публикаций (полный счёт)', ca='Казахстан: 0   Центральная Азия (5 стран): 1',
    share='Доля публикаций за год, %', yr='{y} г. (n = {n})', cluster='Кластер {i}',
    kw_axis='Частота авторского ключевого слова (в скобках – средний год публикации)', dec=',',
    country={'China': 'Китай', 'United States': 'США', 'India': 'Индия', 'United Kingdom': 'Великобритания', 'Italy': 'Италия',
             'Japan': 'Япония', 'South Korea': 'Южная Корея', 'United Arab Emirates': 'ОАЭ', 'Germany': 'Германия',
             'Russia': 'Россия', 'Brazil': 'Бразилия', 'Australia': 'Австралия', 'Canada': 'Канада', 'Morocco': 'Марокко',
             'France': 'Франция'},
    theme={'VLM / multimodal perception': 'VLM / мультимодальное восприятие', 'Fine-tuning / domain LLMs': 'Дообучение / отраслевые LLM',
           'Text LLM: QA / advisory / chatbots': 'Текстовые LLM: вопросы-ответы / чат-боты', 'RAG / knowledge graphs': 'RAG / графы знаний',
           'Hallucination / uncertainty / trust': 'Галлюцинации / неопределённость / доверие',
           'Plant disease / pest diagnosis': 'Болезни растений / вредители', 'Edge / small / local models': 'Периферийные / компактные модели',
           'UAV / remote sensing': 'БПЛА / дистанционное зондирование', 'LLM agents / tool use': 'LLM-агенты / инструменты',
           'UAV / drones only': 'Только БПЛА'}),
}


def fig_prisma(L, t, out):
    fig, ax = plt.subplots(figsize=(6.5, 5.6)); ax.axis('off'); ax.set_xlim(0, 10); ax.set_ylim(0, 10)

    def box(x, y, w, h, s, bold=False):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.02,rounding_size=0.08', fc='white', ec=INK, lw=0.8))
        ax.text(x + w / 2, y + h / 2, s, ha='center', va='center', fontsize=9, weight='bold' if bold else 'normal')

    def arr(x1, y1, x2, y2):
        ax.annotate('', (x2, y2), (x1, y1), arrowprops=dict(arrowstyle='-|>', lw=0.8, color=INK))

    r, e = L['retrieved'], L['excluded']
    x1 = e['proceedings front matter'] + e['other document types'] + e['outside 2023-2026']
    xa = e['no model term in title or author keywords']; xb = e['no agricultural term'] + e['off-topic noise (wind energy, image cropping)']
    box(0.2, 8.45, 5.6, 1.4, t['ident'].format(**r, total=L['total']))
    box(6.4, 8.6, 3.4, 1.1, t['dup'].format(n=L['duplicates'])); arr(5.8, 9.15, 6.4, 9.15); arr(3, 8.45, 3, 7.75)
    box(0.2, 6.6, 5.6, 1.15, t['screened'].format(n=L['after_dedup']))
    box(6.4, 6.45, 3.4, 1.45, t['type_year'].format(n=x1)); arr(5.8, 7.17, 6.4, 7.17); arr(3, 6.6, 3, 5.75)
    box(0.2, 4.6, 5.6, 1.15, t['assessed'].format(n=L['after_dedup'] - x1))
    box(6.4, 4.1, 3.4, 2.2, t['rules'].format(a=xa, b=xb, n=xa + xb)); arr(5.8, 5.17, 6.4, 5.17); arr(3, 4.6, 3, 3.75)
    box(0.2, 2.6, 5.6, 1.15, t['manual'].format(n=L['manual_check']))
    m, fp = L['manual_excluded_example_domain'], L['excluded_false_positive']
    box(6.4, 2.3, 3.4, 1.65, t['manual_ex'].format(a=m, b=fp, n=m + fp)); arr(5.8, 3.17, 6.4, 3.17); arr(3, 2.6, 3, 1.75)
    box(0.2, 0.55, 5.6, 1.2, t['final'].format(n=L['final_corpus']), bold=True)
    fig.savefig(out / 'Fig1_PRISMA.png'); plt.close(fig)


def fig_annual(c, t, out):
    ct = pd.crosstab(c.Year, c['Document Type'])[['Article', 'Conference paper', 'Review']]
    fig, ax = plt.subplots(figsize=(5.2, 3.0)); bottom = None; x = list(range(len(ct)))
    for col, clr in zip(ct.columns, [BLUE, ORANGE, AQUA]):
        v = ct[col].values
        ax.bar(x, v, 0.6, bottom=bottom, color=clr, label=t['doc'][col], edgecolor='white', linewidth=1.2)
        bottom = v if bottom is None else bottom + v
    for i, s in enumerate(ct.sum(1).values):
        ax.text(i, s + 4, str(s), ha='center', fontsize=9, color=INK)
    ax.set_xticks(x, [str(y) if y != 2026 else '2026*' for y in ct.index]); ax.set_ylabel(t['n_pub'])
    ax.yaxis.grid(True, color=GRID, lw=0.5); ax.set_axisbelow(True); ax.legend(frameon=False, loc='upper left')
    ax.text(1, -0.2, t['note2026'], transform=ax.transAxes, ha='right', fontsize=9, color=MUTED)
    fig.savefig(out / 'Fig2_annual_publications.png'); plt.close(fig)


def fig_countries(R, t, out):
    tc = pd.Series(R['top_countries']).head(15)[::-1]
    fig, ax = plt.subplots(figsize=(5.2, 3.6))
    ax.barh([t['country'].get(k, k) for k in tc.index], tc.values, 0.65, color=BLUE)
    for i, v in enumerate(tc.values):
        ax.text(v + 2, i, str(v), va='center', fontsize=9)
    ax.set_xlabel(t['n_full']); ax.spines['left'].set_visible(False); ax.tick_params(axis='y', length=0)
    ax.text(1, 0.02, t['ca'], transform=ax.transAxes, ha='right', fontsize=9, color=INK, style='italic')
    fig.savefig(out / 'Fig3_countries.png'); plt.close(fig)


def fig_themes(R, t, out):
    keep = ['VLM / multimodal perception', 'Fine-tuning / domain LLMs', 'Text LLM: QA / advisory / chatbots', 'RAG / knowledge graphs',
            'Hallucination / uncertainty / trust', 'Plant disease / pest diagnosis', 'Edge / small / local models',
            'UAV / remote sensing', 'LLM agents / tool use', 'UAV / drones only']
    th = pd.DataFrame(R['themes_share_by_year']).loc[keep, ['2024', '2025', '2026']] * 100
    fig, ax = plt.subplots(figsize=(6.2, 4.2)); h = 0.26; ys = list(range(len(th)))[::-1]
    for j, (yr, clr) in enumerate(zip(['2024', '2025', '2026'], ['#a9c9ef', '#5b9ae3', '#1d5ba8'])):
        ax.barh([y + (1 - j) * h for y in ys], th[yr].values, h, color=clr, label=t['yr'].format(y=yr, n=R['years_core'][yr]),
                edgecolor='white', lw=0.6)
    ax.set_yticks(ys, [t['theme'].get(k, k) for k in th.index]); ax.set_xlabel(t['share'])
    ax.tick_params(axis='y', length=0); ax.spines['left'].set_visible(False)
    ax.xaxis.grid(True, color=GRID, lw=0.5); ax.set_axisbelow(True); ax.legend(frameon=False, loc='lower right')
    fig.savefig(out / 'Fig4_themes_by_year.png'); plt.close(fig)


def fig_clusters(K, t, out):
    pal = [BLUE, ORANGE, AQUA, VIOLET]
    plt.rcParams['axes.spines.left'] = False
    fig, ax = plt.subplots(figsize=(5.9, 5.6)); y = 0; yt, yl = [], []
    for i, cl in enumerate(K['clusters']):
        y -= 0.4; ax.text(0, y, t['cluster'].format(i=i + 1), fontsize=9, weight='bold', va='center'); y -= 0.9
        for k in cl:
            ax.barh(y, k['n'], 0.62, color=pal[i % len(pal)])
            ax.text(k['n'] + 0.8, y, f"{k['n']}  ({k['mean_year']:.1f})".replace('.', t['dec']), va='center', fontsize=9)
            yt.append(y); yl.append(k['keyword']); y -= 1
    ax.set_yticks(yt, yl); ax.tick_params(axis='y', length=0); ax.set_xlim(0, 76); ax.set_xlabel(t['kw_axis'])
    ax.xaxis.grid(True, color=GRID, lw=0.5); ax.set_axisbelow(True)
    fig.savefig(out / 'Fig5_keyword_clusters.png'); plt.close(fig)
    plt.rcParams['axes.spines.left'] = True


def main(langs):
    ensure_dirs()
    L = json.load(open(RES / 'prisma_log.json')); R = json.load(open(RES / 'results.json'))
    K = json.load(open(RES / 'keyword_clusters.json')); c = pd.read_pickle(PROC / 'corpus.pkl')
    for lang in langs:
        out = FIG / lang; out.mkdir(parents=True, exist_ok=True); t = T[lang]
        fig_prisma(L, t, out); fig_annual(c, t, out); fig_countries(R, t, out); fig_themes(R, t, out); fig_clusters(K, t, out)
        print('figures written to', out)


if __name__ == '__main__':
    arg = sys.argv[1] if len(sys.argv) > 1 else 'all'
    main(['en', 'ru'] if arg == 'all' else [arg])
