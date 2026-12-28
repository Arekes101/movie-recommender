"""Work out the similarity scores again from the tags in data/movies.pkl.

Run this after changing the films. It replaces data/similarity.pkl.
"""

import joblib
import numpy as np
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from recommender import DATA, load_movies


def score(tags) -> np.ndarray:
    """Compare every pair of films by the words they share, from 0 to 255."""
    words = CountVectorizer(max_features=5000, stop_words="english", binary=True).fit_transform(tags)
    return np.rint(cosine_similarity(words) * 255).clip(0, 255).astype(np.uint8)


if __name__ == "__main__":
    movies = load_movies()
    joblib.dump(score(movies["tags"]), DATA / "similarity.pkl", compress=3)
    print(f"Scored {len(movies)} films.")
