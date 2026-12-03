# Who Is the Best Batman? Data Decides

**By Ashish Bhandari** | December 2026

![Batman Rankings](batman_rankings.png)

## The Mission: Letting Data Decide the Best Batman

This project is a Python data-analysis pipeline that evaluates all 11 live-action Batman films and uses critical ratings, box office revenue, and audience review sentiment to determine which actor delivered the best Batman performance.

---

## Setting Up the Python Environment

- **Python:** 3.11
- **Libraries:** `requests`, `pandas`, `textblob`, `matplotlib`, `numpy`
- **APIs Configured:** OMDb API key and TMDB API key / Read Access Token

---

## How It Works (5-Step Pipeline)

### 1. Collecting Batman Film Data from OMDb
Queries the OMDb API for all 11 live-action Batman films (1966–2022) and stores them in a `pandas` DataFrame with:
- `title`, `year`, `actor`
- `imdb_rating`, `rt_score` (Rotten Tomatoes), `metacritic_score`, and `box_office`

### 2. Pulling Audience Reviews from TMDB
Fetches audience reviews for each film from the TMDB API using Bearer token authentication in the request header (keeping credentials out of URLs and server/browser logs) and stores them keyed by IMDb ID.

### 3. Sentiment Analysis: What Audiences Really Think
Uses **TextBlob** polarity (`-1.0` to `+1.0`) to measure audience sentiment across each film's TMDB reviews and averages the sentiment per actor:

| Actor | Average Sentiment |
| :--- | :---: |
| Christian Bale | `0.197478` |
| Robert Pattinson | `0.180630` |
| Michael Keaton | `0.168375` |
| Ben Affleck | `0.161763` |
| George Clooney | `0.015349` |
| Adam West | `0.000000` |
| Val Kilmer | `-0.100216` |

Christian Bale achieved the highest audience sentiment score, reflecting strong audience appreciation for Christopher Nolan's darker, grounded Batman trilogy.

### 4. The Data-Backed Verdict (Weighted Performance Model)
Each metric is min-max normalized to a **0–100** scale (with median imputation for missing values and sentiment rescaled from `[-1, 1]` to `[0, 100]`), then combined into a weighted composite score:

| Scoring Dimension | Weight |
| :--- | :---: |
| Rotten Tomatoes Score (`rt_norm`) | `0.30` |
| Audience Review Sentiment (`sentiment_norm`) | `0.25` |
| IMDb Rating (`imdb_norm`) | `0.20` |
| Box Office Revenue (`box_office_norm`) | `0.15` |
| Metacritic Score (`metacritic_norm`) | `0.10` |

#### Final Batman Rankings

| Rank | Actor | Composite Score | Films |
| :---: | :--- | :---: | :---: |
| 1st | **Christian Bale** | **66.8** | 3 |
| 2nd | Robert Pattinson | 61.7 | 1 |
| 3rd | Michael Keaton | 53.4 | 2 |
| 4th | Adam West | 49.8 | 1 |
| 5th | Ben Affleck | 47.4 | 2 |
| 6th | Val Kilmer | 39.8 | 1 |
| 7th | George Clooney | 27.7 | 1 |

**Verdict:** The data crowns **Christian Bale** as the best Batman with a composite score of **66.8 / 100** (*Batman Begins*, *The Dark Knight*, *The Dark Knight Rises*).

### 5. Visualizing the Batman Rankings
Generates a color-coded (`RdYlGn`) horizontal bar chart with score annotations using `matplotlib` and saves it as `batman_rankings.png`.

---

## How to Run

1. Activate your Python virtual environment and install dependencies:
   ```bash
   pip install requests pandas textblob matplotlib numpy
   ```
2. Add your `OMDB_API_KEY` and `TMDB_API_KEY` in `batman_classifier.py`.
3. Run the script:
   ```bash
   python batman_classifier.py
   ```

---

## Future Work

- **Franchise Timeline & Trend Analysis:** *Does Batman get better with age, or did the franchise peak decades ago?* While the current bar chart answers **who** the best Batman is, a release-year timeline plotting each film's composite score against its release year with a fitted trend line would show **when** the best Batman films happened and whether the franchise is on an upward trajectory or coasting on past glory.
- **Expanding to Animated Films & Series:** In the near future, expand the dataset beyond live-action theatrical films to include animated Batman movies and Batman TV/animated series so the classifier can evaluate every portrayal across all media to find the definitive Batman.

---

## Reflections and Takeaways

- **Key Tools & Concepts:** Working with REST APIs (OMDb and TMDB), Bearer token authentication, `pandas` DataFrames, `TextBlob` sentiment analysis, and `matplotlib` visualization.
- **Time & Challenges:** Took approximately 1 hour to complete; the most challenging part was understanding how `TextBlob` sentiment polarity works and integrating it into the scoring pipeline.
- **Next Steps:** Continue building Python data-analysis skills, with a focus on **data sorting and cleaning**.
