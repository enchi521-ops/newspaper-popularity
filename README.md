# What Determines the Views of University English Newspaper Articles?

A Python data analysis project that crawls the view counts and article attributes of 251 articles from the English section of the Kyung Hee University Media Portal (media.khu.ac.kr), and analyzes which articles get read the most and why view counts dropped starting in November 2025.

## Research Questions

1. Which article attributes (section, topic, length, photos, writing style, publication timing) are associated with view counts?
2. How well can the view count of a new article be predicted, and do text features improve the prediction?
3. Why did view counts drop in November 2025 and in summer 2026?
4. What can the newspaper change?

## Scope

- Articles: 251 articles published from the 2024-2 semester (2024-09) to the 2026 summer break (2026-09); 218 after outlier removal
- Views: **cumulative** view counts collected on a single day, 2026-12-01 (so each article has been online for a different length of time)
- No visitor count or traffic source data is available

## Methods

| Step | Description |
|---|---|
| 1 Data quality | Checks for missing values, duplicates and validity; removed 33 outliers using the IQR rule |
| 2 Exploratory analysis | Correlation analysis, Kruskal–Wallis tests, trends by semester, multiple regression on log views |
| 3 Text mining | Word frequencies, word clouds, TF-IDF, n-grams, LDA topics (6), readability and style metrics |
| 4 Predictive analysis | Linear regression, random forest, gradient boosting; 5-fold × 5-repeat cross-validation; permutation importance |
| 5 View decline | Defining the low-view period, regression decomposition adding hypothesis variables one at a time, controllable factors |
| 6 Conclusion | Evidence table compiling the results of each step, leading to insights and recommendations |

## Key Findings

- **Publication timing mattered more than the article itself.** Articles published in 2025-11 – 2026-03 and 2026-08 – 09 received **65.5% fewer views** even after controlling for all other variables. The exposure-time effect seen in Step 2 (+7.1% per month) almost disappeared once the low-view period was accounted for, falling to +0.4% (p = 0.568).
- **Among article attributes, section mattered most.** Compared with Campus: Culture +68.4%, Opinion +65.4%, Feature +63.9%, People +60.7% (all p < 0.05).
- **Articles published within 14 days before or after an article with 5,000+ views (20 such articles) were read 34.1% more** (p = 0.016). 85% of these high-view articles were Culture or Feature, and none fell in the low-view period.
- Topics differed in average popularity (Culture & trends 0.62 vs. Student elections 0.41, within-semester rank) but **did not improve prediction**. The best cross-validated R² was 0.559 (random forest), and adding topic and style features actually lowered it.
- Body length, number of photos, thumbnails and readability had almost no relationship with views.
- For print articles, those **uploaded later** within the same issue ranked higher (within-semester rank 0.60 vs. 0.38; p = 0.019 after controlling for section).
- All results are correlational and should not be interpreted as causal effects.

For details, see the [final report](reports/Final_Report.pdf) and the [step-by-step reports](reports/pdf/). For an overview of the results at a glance, download the [dashboard](reports/Dashboard.html) and open it in a browser (it works offline).

## Folder Structure

```
data/
  news_popularity_v3.csv   List of articles to crawl (semester, online/print, link)
  news_crawled.csv         Raw crawled data, 251 articles (output of notebook 00)
  news_cleaned.xlsx        Cleaned data (218 articles) and data quality tables (01)
  news_eda.xlsx ...        Result tables saved by each step's notebook (02 – 06)
notebooks/                 Analysis notebooks 00 – 06
src/
  00_Processing.py         Crawling functions (loaded via %run in notebook 00)
  build_dashboard.py       Builds reports/Dashboard.html from the result Excel files
  dashboard_template.html  Dashboard template
reports/
  Final_Report.pdf         Final report
  Dashboard.html           Results dashboard
  pdf/                     Step-by-step reports 01 – 06
  figures/                 Report figures
```

## Analysis Pipeline

| Notebook | What it does | Output (`data/`) |
|---|---|---|
| `00_Processing` | Crawls article pages from the article list and creates analysis variables (views per day, word count, etc.) | `news_crawled.csv` |
| `01_DataQuality` | Quality checks, standardizes semester labels, removes outliers (251 → 218) | `news_cleaned.xlsx` |
| `02_EDA` | Distributions, correlations, comparisons by section and channel, trends by semester, multiple regression | `news_eda.xlsx` |
| `03_TextMining` | Preprocessing, word frequencies, TF-IDF, n-grams, LDA topics, readability | `news_text.xlsx` |
| `04_PredictiveAnalysis` | Cross-validation of 3 models × 4 feature sets, contribution of text features, feature importance | `news_predict.xlsx` |
| `05_ViewDecline` | Monthly trends, low-view period, regression decomposition of candidate causes, section and upload order | `news_decline.xlsx` |
| `06_Conclusion` | Evidence table, insights I1 – I6, recommendations | `news_conclusion.xlsx` |

Each notebook saves its figures to `reports/figures/`.

## How to Run

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

- Run the notebooks in order starting from `01`, from inside the `notebooks/` folder (paths are relative to `../data/`).
- `00_Processing` re-crawls the website, so running it will overwrite `news_crawled.csv` with the view counts at that moment. The results in this repository are based on data collected on 2026-12-01.
- To refresh the dashboard after re-running the notebooks, run `python src/build_dashboard.py` from the project folder.

## About the Data

- Source: the English section board of the Kyung Hee University Media Portal (publicly available articles). View counts are the cumulative values displayed on each article page.
- Reporter names (`author`) have been replaced with pseudonyms in the form `Reporter 01`. Spelling variants for the same reporter (differences in capitalization or commas) are kept distinct, e.g. `reporter 01`, so that the label checks in notebook 01 produce the same results as with the raw data. Article bodies are left as published (to preserve the Step 3 text analysis results), so names in photo credit lines within the body ("Photo by …") have not been changed.
- The performance of individual reporters is not a subject of this analysis.
