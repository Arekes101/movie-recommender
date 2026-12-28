"""Load the film data and find similar films."""

import pickle
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

DATA = Path(__file__).parent / "data"
RESULTS = 5


def load_movies(path: Path = DATA / "movies.pkl") -> pd.DataFrame:
    with open(path, "rb") as file:
        return pd.DataFrame(pickle.load(file))


def load_similarity(path: Path = DATA / "similarity.pkl") -> np.ndarray:
    # Scores are stored as uint8 to keep the file small. Only their order matters here.
    return joblib.load(path)


def recommend(index: int, movies: pd.DataFrame, similarity: np.ndarray, count: int = RESULTS) -> pd.DataFrame:
    """Return the films most similar to the one in row `index`, best first."""
    order = np.argsort(similarity[index], kind="stable")[::-1]
    return movies.iloc[[i for i in order if i != index][:count]]
