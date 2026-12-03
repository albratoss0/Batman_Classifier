import requests
import pandas as pd
from textblob import TextBlob
import matplotlib.pyplot as plt
import numpy as np

##-------Configurations-------##
OMDB_API_KEY = 'd646c2ce' 
TMDB_API_KEY = '6e727b6d4bbdd6b8650eb73800598779' 
# Every live-Action Batman films mapped to actor and TMDB ID 
BATMAN_FILMS = [
    {"title": "Batman", "year": 1966, "imdb_id": "tt0060153", "tmdb_id": 2661, "actor": "Adam West"},
    {"title": "Batman", "year": 1989, "imdb_id": "tt0096895", "tmdb_id": 268, "actor": "Michael Keaton"},
    {"title": "Batman Returns", "year": 1992, "imdb_id": "tt0103776", "tmdb_id": 364, "actor": "Michael Keaton"},
    {"title": "Batman Forever", "year": 1995, "imdb_id": "tt0112462", "tmdb_id": 414, "actor": "Val Kilmer"},
    {"title": "Batman & Robin", "year": 1997, "imdb_id": "tt0118688", "tmdb_id": 415, "actor": "George Clooney"},
    {"title": "Batman Begins", "year": 2005, "imdb_id": "tt0372784", "tmdb_id": 272, "actor": "Christian Bale"},
    {"title": "The Dark Knight", "year": 2008, "imdb_id": "tt0468569", "tmdb_id": 155, "actor": "Christian Bale"},
    {"title": "The Dark Knight Rises", "year": 2012, "imdb_id": "tt1345836", "tmdb_id": 49026, "actor": "Christian Bale"},
    {"title": "Batman v Superman: Dawn of Justice", "year": 2016, "imdb_id": "tt2975590", "tmdb_id": 209112, "actor": "Ben Affleck"},
    {"title": "Justice League", "year": 2017, "imdb_id": "tt0974015", "tmdb_id": 141052, "actor": "Ben Affleck"},
    {"title": "The Batman", "year": 2022, "imdb_id": "tt1877830", "tmdb_id": 414906, "actor": "Robert Pattinson"},
]
#-------Step 1: Collect Movie Data from OMDB API-------#
def get_omdb_data(imdb_id):
    """"Query OMDb API for a singel Movie By IMDb ID"""
    # Build the OMDb request URL using the film's IMDb ID and API key
    url = f"http://www.omdbapi.com/?i={imdb_id}&apikey={OMDB_API_KEY}"
    response = requests.get(url)
    data = response.json()

    # Extract Rotten Tomatoes and Metacritic scores from the Ratings array
    rt_score = None
    metacritic_score = None
    if "Ratings" in data:
      for rating in data["Ratings"]:
        if rating["Source"] == "Rotten Tomatoes":
            # Convert percentage string (e.g. "73%") to integer
            rt_score = int(rating["Value"].replace("%", ""))
        elif rating["Source"] == "Metacritic":
            # Extract numeric score from "score/100" format
            metacritic_score = int(rating["Value"].split("/")[0])

    # Parse box office revenue string (e.g. "$534,987,076") into an integer
    box_office = data.get("BoxOffice", None)
    if box_office != "N/A" and box_office:
       box_office = int(box_office.replace("$", "").replace(",", ""))
    else:
         box_office = None

    # Return normalized metrics, treating "N/A" IMDb ratings as None
    return {
       "imdb_rating": float(data.get("imdbRating", 0)) if
    data.get("imdbRating", "N/A") != "N/A" else None,
    "rt_score": rt_score,
    "metacritic_score": metacritic_score,
    "box_office": box_office,
    }

def collect_film_data():
    """Collect OMDb data for all Batman films."""
    records = []
    # Iterate through each configured Batman film and merge metadata with OMDb metrics
    for film in BATMAN_FILMS:
        print(f"Fetching OMDb data for: {film['title']} ({film['year']})")
        omdb_data = get_omdb_data(film["imdb_id"])
        record = {
            "title": film["title"],
            "year": film["year"],
            "actor": film["actor"],
            "imdb_id": film["imdb_id"],
            "tmdb_id": film["tmdb_id"],
            **omdb_data,
        }
        records.append(record)
    return pd.DataFrame(records)


#-------Main -------#
if __name__ == "__main__":
    print ("="*60)
    print ("Batman Performance Classifier")
    print ("Who is the Best Batman? Let's the data decide!")
    print ("="*60)

    # Step 1: Collect Movie Data 
    print ("\n[1/5]Collecting Film data from OMDB...")
    df = collect_film_data()
    print(f"\nCollected data for {len(df)} Batman films.")
    print(df[["title", "year", "actor", "imdb_rating", "rt_score", "metacritic_score", "box_office"]].to_string(index=False))

    #----Step 2: Pull Audience Reviews from TMDB API----#
    def get_tmdb_reviews(tmdb_id):
        """Fetch audiance reviews from TMDB for a single film """
        # Query TMDB's movie reviews endpoint using both API key and Bearer header
        url = f"https://api.themoviedb.org/3/movie/{tmdb_id}/reviews?api_key={TMDB_API_KEY}"
        headers = {"Authorization": f"Bearer {TMDB_API_KEY}"}
        response = requests.get(url, headers=headers)
        data = response.json()
        # Extract only the text content of each review
        reviews = []
        if "results" in data:
            for review in data["results"]:
                reviews.append(review["content"])
        return reviews

    def collect_tmdb_reviews(df):
        """Collect TMDB reviews for all films in the DataFrame."""
        # Map each film's IMDb ID to its list of TMDB review texts
        all_reviews = {}
        for _, row in df.iterrows():
            print(f"Fetching TMDB reviews for: {row['title']} ({row['year']})")
            reviews = get_tmdb_reviews(row["tmdb_id"])
            all_reviews[row["imdb_id"]] = reviews
        print (f"\nCollected reviews for {len(all_reviews)} Batman films.")
        return all_reviews

    print (df[["title", "year", "actor", "imdb_id", "rt_score"]].to_string(index=False))
    # Step 2: Collect TMDB Reviews
    print ("\n[2/5]Collecting TMDB reviews...")
    all_reviews = collect_tmdb_reviews(df)

    #----Step 3: Perform Sentiment Analysis on Reviews----#
    def analyze_sentiment(reviews):
        """Calculate average sentiment polarity for a list of reviews."""
        # Neutral fallback when a film has no reviews on TMDB
        if not reviews:
            return 0.0
        polarities = []
        # Compute TextBlob polarity (-1.0 negative to +1.0 positive) per review
        for review in reviews:
            blob = TextBlob(review)
            polarities.append(blob.sentiment.polarity)
        return sum(polarities) / len(polarities)

    def add_sentiment_scores(df, all_reviews):
        """Add sentiment scores to the DataFrame."""
        sentiments = []
        # Score each film based on its collected reviews
        for _, row in df.iterrows():
            reviews = all_reviews.get(row["imdb_id"], [])
            score = analyze_sentiment(reviews)
            sentiments.append(score)
        df["sentiment"] = sentiments
        return df

    # Step 3: Perform Sentiment Analysis on Reviews
    print("\n[3/5]Analyzing Sentiment of TMDB reviews...")
    df = add_sentiment_scores(df, all_reviews)
    print("\nSentiment by actor:")
    print(df.groupby("actor")["sentiment"].mean().sort_values(ascending=False).to_string())
#----Step 4: Weighted Performance Model ----#
def normalize_column(series):
    """Min-Max normalize a pandas Series to 0-100 scale."""
    min_val = series.min()
    max_val = series.max()
    # Guard against all-missing or constant columns to avoid division by zero / NaN
    if pd.isna(min_val) or pd.isna(max_val) or min_val == max_val:
        return pd.Series([50.0] * len(series), index=series.index)  # If all values are the same or missing, return 50
    return ((series - min_val) / (max_val - min_val)) * 100
def build_scoring_model(df):
    """Build weighted composite score for each film."""
    # Impute missing numeric values with the column median before normalizing to 0-100
    df["imdb_norm"] = normalize_column(df["imdb_rating"].fillna(df["imdb_rating"].median()))
    df["rt_norm"] = normalize_column(df["rt_score"].fillna(df["rt_score"].median()))
    df["metacritic_norm"] = normalize_column(df["metacritic_score"].fillna(df["metacritic_score"].median()))
    df["box_office_norm"] = normalize_column(df["box_office"].fillna(df["box_office"].median()))
    # Sentiment is -1 to 1, scale to 0-100
    df["sentiment_norm"] = ((df["sentiment"] + 1) / 2) * 100

    # Weights: critical reception matters most
    weights = {
        "rt_norm": 0.30,
        "sentiment_norm": 0.25,
        "imdb_norm": 0.20,
        "box_office_norm": 0.15,
        "metacritic_norm": 0.10,
    }

    # Combine normalized dimensions into a single weighted composite score (0-100)
    df["batman_score"] = sum(df[col] * weight for col, weight in weights.items())

    return df
def rank_actors(df):
    """Group by actor and compute average Batman Scores."""
    # Aggregate film scores, film counts, and titles per actor, sorted highest to lowest
    actor_scores = df.groupby("actor").agg(batman_score=("batman_score", "mean"), num_films=("title", "count"), films=("title", lambda x: ", ".join(x)),).sort_values(by="batman_score", ascending=False).reset_index()
    return actor_scores
if __name__ == "__main__":
    # Step 4: Build scoring model
    print("\n[4/5] Building weighted performance model...")
    df = build_scoring_model(df)
    actor_scores = rank_actors(df)

    # Display ranked leaderboard and overall winner
    print("\n" + "=" * 60)
    print("FINAL BATMAN RANKINGS")
    print("=" * 60)
    for i, row in actor_scores.iterrows():
        rank = actor_scores.index.get_loc(i) + 1
        medal = ["1st", "2nd", "3rd"][rank - 1] if rank <= 3 else f"{rank}th"
        print(f"  {medal} {row['actor']:20s} | Score: {row['batman_score']:.1f} | Films: {row['num_films']}")
    print("=" * 60)
    winner = actor_scores.iloc[0]
    print(f"\n  THE DATA HAS SPOKEN: {winner['actor'].upper()} IS THE BEST BATMAN")
    print(f"  Composite Score: {winner['batman_score']:.1f}/100")
    print(f"  Films: {winner['films']}")

#----Step 5: Visualize Results----#
def create_ranking_chart(actor_scores):
    """Create a horizontal bar chart ranking actors."""
    fig, ax = plt.subplots(figsize=(10, 6))
    # Map composite scores (0-100) onto a Red-Yellow-Green color gradient
    colors = plt.cm.RdYlGn(actor_scores["batman_score"] / 100)

    bars= ax.barh(actor_scores["actor"], 
                  actor_scores["batman_score"],
                    color=colors,
                    edgecolor='black',
                    linewidth=0.5)
    # Add score labels to bars
    for bar, score in zip(bars, actor_scores["batman_score"]):
        ax.text(
            bar.get_width() + 1,
            bar.get_y() + bar.get_height() / 2,
            f"{score:.1f}",
            va="center",
            fontweight="bold",
            fontsize=11,
        )

    # Configure axis labels, title, and place highest-ranked actor at the top
    ax.set_xlabel("Composite Batman Score (0-100)", fontsize=12)
    ax.set_title("Who Is the Best Batman? The Data Decides.", fontsize=14, fontweight="bold")
    ax.set_xlim(0, 105)
    ax.invert_yaxis()

    # Save the chart to disk and display it
    plt.tight_layout()
    plt.savefig("batman_rankings.png", dpi=150, bbox_inches="tight")
    plt.show()
    print("\nChart saved as batman_rankings.png")


if __name__ == "__main__":
    # Step 5: Visualize
    print("\n[5/5] Creating visualization...")
    create_ranking_chart(actor_scores)
    