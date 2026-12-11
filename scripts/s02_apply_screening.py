"""Step 2. Apply the documented manual screening decisions and write the final corpus.

Input : data/processed/candidates.csv, data/screening_decisions.csv (EID, decision, reason)
Output: data/processed/corpus_final.csv (full Scopus records, not redistributed)
        data/processed/corpus_for_VOSviewer.csv (Scopus format, readable by VOSviewer)
        results/corpus_ids.csv (shareable list: EID, DOI, year, source, document type)
        results/prisma_log.json (updated)
"""
import json
import pandas as pd
from common import PROC, RES, DATA


def main():
    cand = pd.read_csv(PROC / 'candidates.csv')
    dec = pd.read_csv(DATA / 'screening_decisions.csv')
    need = cand[cand.needs_manual_check]
    missing = set(need.EID) - set(dec.EID)
    if missing:
        raise SystemExit(f"{len(missing)} records need a manual decision in data/screening_decisions.csv, e.g. {sorted(missing)[:3]}")
    excluded = set(dec[dec.decision == 'exclude'].EID)
    corpus = cand[~cand.EID.isin(excluded)].copy()

    log = json.load(open(RES / 'prisma_log.json'))
    man = dec[dec.EID.isin(need.EID)]
    log['manual_excluded_example_domain'] = int((man.decision == 'exclude').sum())
    log['excluded_false_positive'] = int(((dec.decision == 'exclude') & ~dec.EID.isin(need.EID) & dec.EID.isin(cand.EID)).sum())
    log['final_corpus'] = len(corpus)
    json.dump(log, open(RES / 'prisma_log.json', 'w'), indent=1)

    corpus.to_csv(PROC / 'corpus_final.csv', index=False)
    corpus.drop(columns=['Search', 'Searches', 'needs_manual_check']).to_csv(PROC / 'corpus_for_VOSviewer.csv', index=False)
    corpus[['EID', 'DOI', 'Year', 'Document Type', 'Source title', 'Searches']].to_csv(RES / 'corpus_ids.csv', index=False)
    print(f"final corpus: {len(corpus)} | manual exclusions: {log['manual_excluded_example_domain']} | false positives: {log['excluded_false_positive']}")


if __name__ == '__main__':
    main()
