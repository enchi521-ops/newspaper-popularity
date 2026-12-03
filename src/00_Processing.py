import re
import time

import pandas as pd
import requests
from bs4 import BeautifulSoup


def add_by_delete_duplicates(data):
    data = data.copy()

    data['by'] = 'single'
    data.loc[data.duplicated(keep=False), 'by'] = 'joint'

    data = data.drop_duplicates(keep='first')

    return data


# ------------------------------------------------------------------
# Crawling
# ------------------------------------------------------------------

HEADERS = {'User-Agent': 'Mozilla/5.0'}


def clean_body(con):
    """Article body (#bo_v_con) → text with paragraphs separated by newlines"""
    for s in con.find_all(string=True):
        s.replace_with(re.sub(r'\s+', ' ', s))     # collapse newlines and repeated whitespace within text
    for br in con.find_all('br'):
        br.replace_with('\n')
    for tag in con.find_all(['p', 'div', 'h1', 'h2', 'h3', 'h4', 'li']):
        tag.append('\n')                             # newline at the end of each paragraph
    lines = [line.strip() for line in con.get_text().split('\n')]
    return '\n'.join(line for line in lines if line)


def parse_article(soup):
    """One article page (soup) → one dict of article attributes"""
    row = {}

    # Category: <span class="bo_v_cate">[Campus]</span>
    cate = soup.select_one('#bo_v_title .bo_v_cate')
    row['category'] = cate.get_text(strip=True).strip('[]') if cate else None

    # Title: <span class="bo_v_tit">
    tit = soup.select_one('#bo_v_title .bo_v_tit')
    row['title'] = tit.get_text(strip=True).replace('\ufeff', '') if tit else None

    # Three spans inside <div class="info">: reporter / date / views
    spans = [s.get_text(' ', strip=True) for s in soup.select('#print_cont .top .info > span')]
    row['author'] = spans[0] if spans else None
    date = next((s for s in spans if re.match(r'\d{4}-\d{2}-\d{2}', s)), None)
    row['date'] = date[:10] if date else None                        # '2024-09-29 00:00:00' → '2024-09-29'
    hit = next((s for s in spans if s.lower().startswith('hit')), None)
    row['hit'] = int(re.sub(r'\D', '', hit)) if hit else None        # 'hit 3,030' → 3030

    # Body text and number of images in the body
    con = soup.select_one('#bo_v_con')
    row['n_images'] = len(con.find_all('img')) if con else 0
    row['body'] = clean_body(con) if con else None

    # Thumbnail: if there is none, the site logo fills the og:image slot
    og = soup.find('meta', property='og:image')
    row['has_thumbnail'] = og is not None and 'logo' not in og.get('content', '')

    return row


def crawl_articles(data):
    """Visit each URL in data['링크'] (link), extract the article attributes and return them joined to the right of data"""
    rows = {}

    for idx, url in data['링크'].items():
        try:
            res = requests.get(url, headers=HEADERS, timeout=10)
            res.raise_for_status()
            soup = BeautifulSoup(res.content, 'html.parser')
            rows[idx] = parse_article(soup)
        except Exception as e:
            print(idx, url, e)
        time.sleep(0.5)

    data = data.join(pd.DataFrame.from_dict(rows, orient='index'))
    data['crawled_at'] = pd.Timestamp.now().normalize()     # date the view counts were collected

    return data
