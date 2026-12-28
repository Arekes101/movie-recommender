import numpy as np
import pandas as pd
import pytest

from build_similarity import score
from recommender import load_movies, load_similarity, recommend


@pytest.fixture(scope="module")
def data():
    return load_movies(), load_similarity()


def test_every_film_has_scores(data):
    movies, similarity = data
    assert similarity.shape == (len(movies), len(movies))
    assert {"movie_id", "title", "tags"} <= set(movies.columns)


def test_returns_the_best_matches_first_without_the_film_itself():
    movies = pd.DataFrame({"title": list("abcd")})
    similarity = np.array([[9, 1, 7, 3]] * 4, dtype=np.uint8)
    assert recommend(0, movies, similarity, count=2)["title"].tolist() == ["c", "d"]


def test_leaves_out_the_film_when_another_one_ties_with_it():
    movies = pd.DataFrame({"title": list("abc")})
    similarity = np.full((3, 3), 255, dtype=np.uint8)
    assert "b" not in recommend(1, movies, similarity)["title"].tolist()


def test_real_data_gives_five_other_films(data):
    movies, similarity = data
    for index in (0, 100, len(movies) - 1):
        picks = recommend(index, movies, similarity)
        assert len(picks) == 5
        assert movies.iloc[index]["movie_id"] not in picks["movie_id"].tolist()


def test_films_that_share_words_score_higher():
    scores = score(["space alien battle", "space alien romance", "cooking paris"])
    assert scores[0, 0] == 255
    assert scores[0, 1] > scores[0, 2] == 0
