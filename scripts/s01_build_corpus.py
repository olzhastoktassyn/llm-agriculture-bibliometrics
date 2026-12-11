"""Step 1. Merge the three Scopus exports, remove duplicates and apply the rule-based eligibility criteria.

Input : data/raw/R1..R3 CSV (Scopus export: citation, bibliographic, abstract & keywords)
Output: data/processed/candidates.csv, results/prisma_log.json
"""
import json
import pandas as pd
from common import RAW, PROC, RES, RAW_FILES, YEARS, DOC_TYPES, MODEL_TERMS, AGRI_TERMS, NOISE_TERMS, ensure_dirs


def title_kw(r):
    return ' '.join(str(r[c]) for c in ['Title', 'Author Keywords'] if pd.notna(r[c]))


def all_text(r):
    return ' '.join(str(r[c]) for c in ['Title', 'Abstract', 'Author Keywords', 'Index Keywords'] if pd.notna(r[c]))


def main():
    ensure_dirs()
    frames = []
    for search, fname in RAW_FILES.items():
        path = RAW / fname
        if not path.exists():
            raise SystemExit(f"Missing {path}. Put the Scopus exports into data/raw/ (see data/raw/README.md).")
        d = pd.read_csv(path); d['Search'] = search; frames.append(d)
    raw = pd.concat(frames, ignore_index=True)
    log = {'retrieved': {k: int((raw.Search == k).sum()) for k in RAW_FILES}, 'total': len(raw)}

    raw['tkey'] = raw.Title.str.lower().str.replace(r'[^a-z0-9]', '', regex=True)
    raw['Searches'] = raw.groupby('EID')['Search'].transform(lambda s: '+'.join(sorted(set(s))))
    d = raw.drop_duplicates('EID')
    d = d[~(d.DOI.notna() & d.duplicated('DOI'))]
    d = d.drop_duplicates('tkey')
    log['after_dedup'] = len(d); log['duplicates'] = len(raw) - len(d)

    excl = {}
    def drop(mask, name):
        nonlocal d
        excl[name] = int(mask.sum()); d = d[~mask]
    drop(d['Document Type'].eq('Conference review'), 'proceedings front matter')
    drop(~d['Document Type'].isin(DOC_TYPES), 'other document types')
    drop(~d.Year.between(*YEARS), f'outside {YEARS[0]}-{YEARS[1]}')
    drop(~d.apply(lambda r: bool(MODEL_TERMS.search(title_kw(r))), axis=1), 'no model term in title or author keywords')
    drop(~d.apply(lambda r: bool(AGRI_TERMS.search(all_text(r))), axis=1), 'no agricultural term')
    drop(d.apply(lambda r: bool(NOISE_TERMS.search(f"{r['Title']} {r['Author Keywords']}")), axis=1), 'off-topic noise (wind energy, image cropping)')

    # records whose agricultural focus is not evident from title/keywords need a manual decision
    d['needs_manual_check'] = ~d.apply(lambda r: bool(AGRI_TERMS.search(title_kw(r))), axis=1)
    log['excluded'] = excl
    log['eligible_after_rules'] = len(d)
    log['manual_check'] = int(d.needs_manual_check.sum())
    d.drop(columns=['tkey']).to_csv(PROC / 'candidates.csv', index=False)
    json.dump(log, open(RES / 'prisma_log.json', 'w'), indent=1)
    print(json.dumps(log, indent=1))


if __name__ == '__main__':
    main()
