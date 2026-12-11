"""Step 5. Excel workbook with all numbers used in the article, plus a VOSviewer keyword thesaurus.

Output: results/Bibliometric_results.xlsx, results/VOSviewer_thesaurus_keywords.txt
"""
import json

import pandas as pd

from common import PROC, RES, DATA, THESAURUS


def main():
    L = json.load(open(RES / 'prisma_log.json')); R = json.load(open(RES / 'results.json'))
    K = json.load(open(RES / 'keyword_clusters.json')); c = pd.read_pickle(PROC / 'corpus.pkl')
    dec = pd.read_csv(DATA / 'screening_decisions.csv')
    prisma = [('Retrieved S1 (reviews)', L['retrieved']['S1']), ('Retrieved S2 (original studies, model term in title)', L['retrieved']['S2']),
              ('Retrieved S3 (UAV / remote sensing)', L['retrieved']['S3']), ('Total retrieved', L['total']),
              ('Duplicates removed', L['duplicates']), ('Records screened', L['after_dedup'])]
    prisma += [('Excluded: ' + k, v) for k, v in L['excluded'].items()]
    prisma += [('Eligible after rule-based criteria', L['eligible_after_rules']), ('Screened manually (agriculture only in abstract)', L['manual_check']),
               ('Excluded manually: agriculture only an example domain', L['manual_excluded_example_domain']),
               ('Excluded: not agricultural (keyword false positive)', L['excluded_false_positive']), ('FINAL CORPUS', L['final_corpus'])]
    ind = [('Publications', R['n']), ('Sources (journals / proceedings)', R['n_sources']), ('Sources with one publication', R['single_paper_sources']),
           ('Share of top-5 sources', R['top5_sources_share']), ('Countries', R['n_countries']),
           ('Share with international co-authorship', R['intl_collab_share']), ('Total citations', R['cites_total']),
           ('Mean citations per publication', R['cites_mean']), ('Median citations', R['cites_median']), ('h-index', R['h_index']),
           ('Share uncited', R['uncited_share']), ('Share of citations in top-10 publications', R['top10_cite_share']),
           ('Unique author keywords (after thesaurus)', R['n_unique_keywords']), ('Publications mentioning UAV / remote sensing', R['uav_rs_papers']),
           ('  of which UAV / drones specifically', R['uav_only_papers']), ('"UAV" as author keyword', R['uav_author_keyword']),
           ('UAV/RS AND (advisory / QA or agents)', R['uav_and_advisory_or_agent']), ('UAV/RS AND (hallucination / uncertainty / trust)', R['uav_and_uncertainty']),
           ('UAV/RS AND advisory/agents AND uncertainty', R['uav_and_advisory_and_uncertainty'])]
    with pd.ExcelWriter(RES / 'Bibliometric_results.xlsx') as w:
        pd.DataFrame(prisma, columns=['Step', 'n']).to_excel(w, sheet_name='PRISMA', index=False)
        pd.DataFrame(ind, columns=['Indicator', 'Value']).to_excel(w, sheet_name='Main indicators', index=False)
        pd.crosstab(c.Year, c['Document Type'], margins=True, margins_name='Total').to_excel(w, sheet_name='Years x doc type')
        c['Source title'].value_counts().head(20).rename('n').to_excel(w, sheet_name='Top sources')
        pd.Series(R['top_countries']).rename('n').to_excel(w, sheet_name='Top countries')
        pd.Series(R['top_country_pairs']).rename('n').to_excel(w, sheet_name='Country pairs')
        pd.Series(R['top_keywords']).rename('n').to_excel(w, sheet_name='Top keywords')
        pd.DataFrame([dict(cluster=i + 1, **k) for i, cl in enumerate(K['clusters']) for k in cl]).to_excel(w, sheet_name='Keyword clusters', index=False)
        pd.DataFrame(R['themes_share_by_year']).to_excel(w, sheet_name='Themes share by year')
        for k, v in R['theme_sensitivity'].items():
            pd.DataFrame(v['shares']).to_excel(w, sheet_name=f'Themes {k}')
        pd.DataFrame(R['top_cited']).to_excel(w, sheet_name='Top cited', index=False)
        pd.DataFrame(R['central_asia_papers']).to_excel(w, sheet_name='Central Asia', index=False)
        dec.to_excel(w, sheet_name='Screening decisions', index=False)
    pd.DataFrame(list(THESAURUS.items()), columns=['label', 'replace by']).to_csv(RES / 'VOSviewer_thesaurus_keywords.txt', sep='\t', index=False)
    print('tables written to', RES)


if __name__ == '__main__':
    main()
