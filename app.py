import streamlit as st
import pickle
import pandas as pd
import requests
import joblib
import numpy as np

# ==============================
# Constants
# ==============================
API_KEY = "6e26ad21dde86118055f23a72480977c"
BASE_URL = "https://api.themoviedb.org/3/movie/{}?api_key={}&language=en-US"
IMAGE_BASE_URL = "https://image.tmdb.org/t/p/w500"

# ==============================
# Helper Functions
# ==============================
def fetch_poster(movie_id):
    """Fetch movie poster from TMDB; fallback if not available."""
    try:
        url = BASE_URL.format(movie_id, API_KEY)
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        poster_path = data.get("poster_path")
        if poster_path:
            return IMAGE_BASE_URL + poster_path
        else:
            return "https://via.placeholder.com/500x750?text=No+Poster"
    except Exception:
        return "https://via.placeholder.com/500x750?text=Error"

def recommend(movie):
    """Return top 5 recommended movies and their posters."""
    movie_index = movies[movies['title'] == movie].index[0]
    distances = similarity[movie_index]
    movies_list = sorted(
        list(enumerate(distances)), reverse=True, key=lambda x: x[1]
    )[1:6]

    recommended_movies = []
    recommended_movies_poster = []
    for i in movies_list:
        movie_id = movies.iloc[i[0]].movie_id
        recommended_movies.append(movies.iloc[i[0]].title)
        recommended_movies_poster.append(fetch_poster(movie_id))
    return recommended_movies, recommended_movies_poster

# ==============================
# Load Data
# ==============================
# Load movie dictionary
movies_dict = pickle.load(open("movie_dict.pkl", "rb"))
movies = pd.DataFrame(movies_dict)

# Load highly compressed similarity (uint8)
similarity_uint8 = joblib.load("similarity_uint8.pkl")

# Rescale back to float32 for computations
sim_min = 0  # store these values when compressing
sim_max = 1  # store these values when compressing
similarity = similarity_uint8.astype(np.float32) / 255 * (sim_max - sim_min) + sim_min

# ==============================
# Streamlit UI
# ==============================
st.set_page_config(page_title="Movie Recommender", page_icon="🎬", layout="wide")

# Title
st.markdown(
    "<h1 style='text-align: center; color: #FF4B4B;'>🎬 Movie Recommender System</h1>",
    unsafe_allow_html=True,
)
st.write("### Pick a movie and get similar recommendations instantly!")

# Movie selector
selected_movie_name = st.selectbox(
    "Search for a movie:", movies["title"].values
)

# Recommend button
if st.button("🔍 Recommend"):
    names, posters = recommend(selected_movie_name)

    st.write("---")  # Divider line
    st.markdown("<h3 style='text-align: center;'>Recommended Movies</h3>", unsafe_allow_html=True)

    # Show five movies without loop
    col1, col2, col3, col4, col5 = st.columns(5)

    with col1:
        st.image(posters[0], use_container_width=True)
        st.markdown(f"<p style='text-align: center; font-weight: bold;'>{names[0]}</p>", unsafe_allow_html=True)

    with col2:
        st.image(posters[1], use_container_width=True)
        st.markdown(f"<p style='text-align: center; font-weight: bold;'>{names[1]}</p>", unsafe_allow_html=True)

    with col3:
        st.image(posters[2], use_container_width=True)
        st.markdown(f"<p style='text-align: center; font-weight: bold;'>{names[2]}</p>", unsafe_allow_html=True)

    with col4:
        st.image(posters[3], use_container_width=True)
        st.markdown(f"<p style='text-align: center; font-weight: bold;'>{names[3]}</p>", unsafe_allow_html=True)

    with col5:
        st.image(posters[4], use_container_width=True)
        st.markdown(f"<p style='text-align: center; font-weight: bold;'>{names[4]}</p>", unsafe_allow_html=True)
