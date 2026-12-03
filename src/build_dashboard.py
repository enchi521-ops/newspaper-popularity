"""Build reports/Dashboard.html from the saved stage outputs (data/news_*.xlsx).

Run from the project root after re-running any notebook:
    python3 src/build_dashboard.py
The page is one self-contained HTML file (no internet needed): the numbers are embedded as JSON
into src/dashboard_template.html, and the charts are drawn in the browser with plain SVG.
"""
import json
from datetime import date
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
TEMPLATE = ROOT / 'src' / 'dashboard_template.html'
OUT = ROOT / 'reports' / 'Dashboard.html'

# Low-view windows: the same months as LOW_WINDOWS in notebooks/05_ViewDecline.ipynb
LOW1 = ['2025-11', '2025-12', '2026-01', '2026-02', '2026-03']
LOW2 = ['2026-08', '2026-09']

# ---------------------------------------------------------------- read the stage outputs
raw = pd.read_csv(DATA / 'news_crawled.csv')
raw['date'] = pd.to_datetime(raw['date'], format='%d/%m/%y')
clean = pd.read_excel(DATA / 'news_cleaned.xlsx', sheet_name='cleaned_data')

decl = pd.ExcelFile(DATA / 'news_decline.xlsx')
monthly = pd.read_excel(decl, 'monthly')
windows = pd.read_excel(decl, 'window_summary')
decomp = pd.read_excel(decl, 'decomposition')
coef = pd.read_excel(decl, 'final_model_coef', index_col=0)
section_low = pd.read_excel(decl, 'low_by_category')
upload = pd.read_excel(decl, 'upload_order')
upload_test = pd.read_excel(decl, 'upload_order_test', index_col=0)['value']

cv = pd.read_excel(DATA / 'news_predict.xlsx', sheet_name='cv_results')
evidence = pd.read_excel(DATA / 'news_conclusion.xlsx', sheet_name='evidence')
recs = pd.read_excel(DATA / 'news_conclusion.xlsx', sheet_name='recommendations')
s2 = pd.read_excel(DATA / 'news_eda.xlsx', sheet_name='regression_coef', index_col=0).loc['months_since']

# ---------------------------------------------------------------- tidy for the page
monthly['month'] = pd.to_datetime(monthly['month']).dt.strftime('%Y-%m')
monthly['window'] = monthly['month'].map(lambda m: 'Low 1' if m in LOW1 else ('Low 2' if m in LOW2 else 'Normal'))
windows['window'] = windows['window'].ffill().map({'normal': 'Normal', 'low1': 'Low 1', 'low2': 'Low 2'})

# readable names for the final-model coefficients
NAMES = {
    'low': 'Low-view window', 'months': 'Months online', 'has_big': 'High-view article within 14 days',
    'title_len': 'Title length (per word)', 'words_100': 'Body length (per 100 words)', 'n_images': 'Images (per image)',
    'n_nearby': 'Articles posted within 14 days', 'has_thumbnail[T.True]': 'Own thumbnail',
    'C(online_print)[T.print]': 'Print', 'C(term)[T.vacation]': 'Vacation',
}
coef['label'] = [NAMES.get(k, k.replace('C(category)[T.', 'Section: ').replace('C(topic_name)[T.', 'Topic: ').rstrip(']'))
                 for k in coef.index]

H1 = decomp.set_index('step').loc['H1 Exposure']
page_data = {
    'meta': {
        'n_raw': len(raw), 'n_clean': len(clean),
        'first': raw['date'].min().strftime('%B %Y'), 'last': raw['date'].max().strftime('%B %Y'),
        'crawled': '1 December 2026', 'built': date.today().isoformat(),
        's2_month_pct': s2['hit_change_%'], 'h1_month_b': H1['months_coef'], 'h1_month_p': H1['months_p'],
    },
    'monthly': monthly.to_dict('records'),
    'windows': windows.rename(columns={'online_print': 'channel'}).to_dict('records'),
    'decomp': decomp.to_dict('records'),
    'effects': coef.reset_index(names='term').to_dict('records'),
    'section_low': section_low.rename(columns={'category': 'label'}).to_dict('records'),
    'upload': upload.rename(columns={'upload_third': 'label'}).to_dict('records'),
    'upload_test': upload_test.to_dict(),
    'cv': cv.drop(columns='R2_change').to_dict('records'),
    'evidence': evidence.astype(object).where(evidence.notna(), None).to_dict('records'),
    'recs': recs.to_dict('records'),
}

# ---------------------------------------------------------------- write the page
payload = json.dumps(page_data, ensure_ascii=False, default=lambda o: o.item()).replace('</', '<\\/')   # keep "</script>" out of the JSON
html = TEMPLATE.read_text(encoding='utf-8').replace('/*__DATA__*/null', payload)
OUT.write_text(html, encoding='utf-8')
print('saved', OUT.relative_to(ROOT), f'({OUT.stat().st_size / 1024:.0f} KB)')
