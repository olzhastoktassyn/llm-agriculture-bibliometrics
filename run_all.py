"""Run the full pipeline: python run_all.py"""
import runpy
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent / 'scripts'
sys.path.insert(0, str(SCRIPTS))

STEPS = ['s01_build_corpus', 's02_apply_screening', 's03_analyze', 's04_figures', 's05_export_tables']

if __name__ == '__main__':
    for step in STEPS:
        print(f'\n=== {step} ===')
        sys.argv = [step, 'all']
        runpy.run_path(str(SCRIPTS / f'{step}.py'), run_name='__main__')
    print('\nDone. Results: results/, figures: figures/en and figures/ru')
