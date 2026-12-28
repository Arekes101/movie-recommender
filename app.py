"""Movie Recommender: pick a film and see the five most similar ones."""

import os
import pickle
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import requests
import streamlit as st

DATA = Path(__file__).parent / "data"
TMDB_URL = "https://api.themoviedb.org/3/movie/{}"
IMAGE_URL = "https://image.tmdb.org/t/p/w500{}"
RESULTS = 5


def tmdb_key() -> str | None:
    """Read the key from the environment, or from Streamlit secrets when deployed."""
    if key := os.environ.get("TMDB_API_KEY"):
        return key
    try:
        return st.secrets.get("TMDB_API_KEY")
    except FileNotFoundError:
        return None


@st.cache_resource
def load_data() -> tuple[pd.DataFrame, np.ndarray]:
    with open(DATA / "movies.pkl", "rb") as file:
        movies = pd.DataFrame(pickle.load(file))
    # Scores are stored as uint8 to keep the file small. Only their order matters here.
    return movies, joblib.load(DATA / "similarity.pkl")


@st.cache_data(ttl=86_400, show_spinner=False)
def fetch_poster(movie_id: int) -> str | None:
    key = tmdb_key()
    if not key:
        return None
    try:
        response = requests.get(TMDB_URL.format(movie_id), params={"api_key": key}, timeout=10)
        response.raise_for_status()
        path = response.json().get("poster_path")
    except requests.RequestException:
        return None
    return IMAGE_URL.format(path) if path else None


def recommend(index: int, movies: pd.DataFrame, similarity: np.ndarray) -> pd.DataFrame:
    order = np.argsort(similarity[index], kind="stable")[::-1]
    return movies.iloc[[i for i in order if i != index][:RESULTS]]


st.set_page_config(page_title="Movie Recommender", page_icon="🎬", layout="wide")
st.title("Movie Recommender")
st.write("Pick a movie and get five similar ones.")

movies, similarity = load_data()
choice = st.selectbox("Search for a movie", range(len(movies)), format_func=lambda i: movies.iloc[i]["title"])

if st.button("Recommend", type="primary"):
    if not tmdb_key():
        st.info("Set TMDB_API_KEY to show posters.")
    picks = recommend(choice, movies, similarity)
    for column, movie in zip(st.columns(RESULTS), picks.itertuples()):
        with column:
            if poster := fetch_poster(int(movie.movie_id)):
                st.image(poster, use_container_width=True)
            st.markdown(f"**{movie.title}**")
