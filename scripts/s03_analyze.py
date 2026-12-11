"""Step 3. Bibliometric indicators, thematic shares and keyword co-occurrence clusters.

Input : data/processed/corpus_final.csv
Output: results/results.json, results/keyword_clusters.json, data/processed/corpus.pkl
"""
import collections
import itertools
import json
import re
import warnings

import networkx as nx
import pandas as pd
from scipy.stats import fisher_exact

from common import PROC, RES, THEMES, TITLE_KW_ONLY_THEMES, THESAURUS, GENERIC_KEYWORDS, CENTRAL_ASIA, COUNTRY_FIX

warnings.filterwarnings('ignore')


def countries(aff):
    if pd.isna(aff):
        return []
    out = set()
    for part in str(aff).split(';'):
        p = part.strip().rstrip('.')
        if not p:
            continue
        ct = COUNTRY_FIX.get(p.split(',')[-1].strip(), p.split(',')[-1].strip())
        if re.search(r'\d', ct) or len(ct) > 30:
            continue
        out.add(ct)
    return sorted(out)


def keywords(s):
    if pd.isna(s):
        return []
    return sorted({THESAURUS.get(k.strip().lower(), k.strip().lower()) for k in str(s).split(';') if k.strip()})


def main():
    c = pd.read_csv(PROC / 'corpus_final.csv')
    R = {'n': len(c), 'years': {str(k): int(v) for k, v in c.Year.value_counts().sort_index().items()}}
    R['doctype_by_year'] = pd.crosstab(c.Year, c['Document Type']).to_dict()
    cites = c['Cited by'].fillna(0)
    R.update(cites_total=int(cites.sum()), cites_mean=round(cites.mean(), 2), cites_median=float(cites.median()),
             uncited_share=round((cites == 0).mean(), 3),
             top10_cite_share=round(cites.sort_values(ascending=False).head(10).sum() / cites.sum(), 3),
             h_index=sum(1 for i, v in enumerate(sorted(cites, reverse=True)) if v >= i + 1),
             cites_mean_by_year={str(k): round(v, 1) for k, v in c.assign(ci=cites).groupby('Year').ci.mean().items()})
    vc = c['Source title'].value_counts()
    R.update(n_sources=int(c['Source title'].nunique()), single_paper_sources=int((vc == 1).sum()),
             top5_sources_share=round(vc.head(5).sum() / len(c), 3), top_sources=vc.head(12).to_dict())
    R['top_cited'] = c.sort_values('Cited by', ascending=False)[['Authors', 'Year', 'Title', 'Source title', 'Cited by', 'DOI']].head(10).to_dict('records')

    # countries and collaboration (full counting)
    c['countries'] = c.Affiliations.apply(countries)
    cnt = collections.Counter(x for l in c.countries for x in l)
    R.update(n_countries=len(cnt), top_countries=dict(cnt.most_common(15)),
             intl_collab_share=round((c.countries.apply(len) > 1).mean(), 3),
             central_asia={k: int(cnt.get(k, 0)) for k in CENTRAL_ASIA},
             central_asia_papers=c[c.countries.apply(lambda l: any(x in CENTRAL_ASIA for x in l))][['Title', 'Year', 'countries']].to_dict('records'))
    pairs = collections.Counter(p for l in c.countries for p in itertools.combinations(sorted(l), 2))
    R['top_country_pairs'] = {f'{a} - {b}': n for (a, b), n in pairs.most_common(10)}

    # thematic shares by year
    txt = (c.Title.fillna('') + ' ' + c.Abstract.fillna('') + ' ' + c['Author Keywords'].fillna('')).str.lower()
    tk = (c.Title.fillna('') + ' ' + c['Author Keywords'].fillna('')).str.lower()
    for name, pat in THEMES.items():
        c['th_' + name] = (tk if name in TITLE_KW_ONLY_THEMES else txt).str.contains(pat, regex=True)
    def shares(d):
        th = pd.DataFrame({k: d.groupby('Year')['th_' + k].mean().round(3) for k in THEMES}).T
        th.columns = [str(x) for x in th.columns]
        th['n_all'] = [int(d['th_' + k].sum()) for k in THEMES]
        return th.to_dict()
    # thematic shares use the core corpus (S2: one uniform title criterion); the other subsets are a sensitivity check
    subsets = {'core_S2': c[c.Searches.str.contains('S2')], 'excl_S3_only': c[c.Searches != 'S3'], 'full': c}
    core = subsets['core_S2']
    R['themes_share_by_year'] = shares(core)
    R['years_core'] = {str(k): int(v) for k, v in subsets['core_S2'].Year.value_counts().sort_index().items()}
    R['theme_sensitivity'] = {name: {'n': len(d), 'years': {str(k): int(v) for k, v in d.Year.value_counts().sort_index().items()},
                                     'shares': shares(d)} for name, d in subsets.items()}
    a, b = core[core.Year == 2024], core[core.Year == 2026]  # two-sided Fisher exact test, 2024 vs 2026, core corpus
    R['theme_tests_core_2024_vs_2026'] = {k: {'2024': f"{int(a['th_' + k].sum())}/{len(a)}", '2026': f"{int(b['th_' + k].sum())}/{len(b)}",
        'p': round(fisher_exact([[a['th_' + k].sum(), len(a) - a['th_' + k].sum()], [b['th_' + k].sum(), len(b) - b['th_' + k].sum()]])[1], 4)}
        for k in THEMES}
    R['searches_overlap'] = c.Searches.value_counts().to_dict()
    R.update(core_uav_rs_papers=int(core['th_UAV / remote sensing'].sum()), core_uav_only_papers=int(core['th_UAV / drones only'].sum()))
    uav = c['th_UAV / remote sensing']
    adv = c['th_Text LLM: QA / advisory / chatbots'] | c['th_LLM agents / tool use']
    unc = c['th_Hallucination / uncertainty / trust']
    R.update(uav_rs_papers=int(uav.sum()), uav_only_papers=int(c['th_UAV / drones only'].sum()),
             uav_and_advisory_or_agent=int((uav & adv).sum()), uav_and_uncertainty=int((uav & unc).sum()),
             uav_and_advisory_and_uncertainty=int((uav & adv & unc).sum()))

    # author keywords and Louvain clusters
    c['kw'] = c['Author Keywords'].apply(keywords)
    kc = collections.Counter(x for l in c.kw for x in l)
    R.update(n_unique_keywords=len(kc), papers_with_author_kw=int((c.kw.apply(len) > 0).sum()),
             top_keywords=dict(kc.most_common(30)), uav_author_keyword=int(kc.get('uav', 0)))
    nodes = [k for k, v in kc.items() if v >= 6 and k not in GENERIC_KEYWORDS]
    G = nx.Graph(); G.add_nodes_from(nodes)
    for l in c.kw:
        for a, b in itertools.combinations(sorted(x for x in l if x in nodes), 2):
            G.add_edge(a, b, weight=G[a][b]['weight'] + 1 if G.has_edge(a, b) else 1)
    G.remove_nodes_from([n for n in list(G) if G.degree(n) == 0])
    comm = sorted(nx.community.louvain_communities(G, weight='weight', seed=1), key=lambda s: -sum(kc[n] for n in s))
    clusters = [[{'keyword': k, 'n': kc[k], 'mean_year': round(c[c.kw.apply(lambda l: k in l)].Year.mean(), 2)}
                 for k in sorted(s, key=lambda n: (-kc[n], n))] for s in comm]
    json.dump({'clusters': clusters, 'nodes': G.number_of_nodes(), 'edges': G.number_of_edges(), 'min_occurrences': 6,
               'excluded_generic': sorted(GENERIC_KEYWORDS)}, open(RES / 'keyword_clusters.json', 'w'), indent=1)

    json.dump(R, open(RES / 'results.json', 'w'), indent=1, ensure_ascii=False, default=str)
    c.drop(columns=[x for x in c.columns if x.startswith('th_')]).to_pickle(PROC / 'corpus.pkl')
    print(f"n={R['n']} years={R['years']} countries={R['n_countries']} clusters={len(clusters)} uav_only={R['uav_only_papers']}")


if __name__ == '__main__':
    main()
