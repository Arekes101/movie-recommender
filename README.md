# Movie Recommender

Pick a film and get the five most similar ones, with posters. The app covers 4,806 films and runs in the browser with Streamlit.

## How it works

`data/similarity.pkl` holds a score for every pair of films, worked out in advance and stored as 8-bit integers to keep the file at about 13 MB. The app sorts the chosen film's row, takes the top five and fetches their posters from TMDB.

**Built with:** Python, Streamlit, pandas, NumPy, TMDB API

## Run it

You need Python 3.12.

```bash
git clone https://github.com/Arekes101/movie-recommender.git
cd movie-recommender
python -m venv .venv
.venv\Scripts\activate          # source .venv/bin/activate on macOS and Linux
pip install -r requirements.txt
streamlit run app.py
```

Posters need a free [TMDB API key](https://www.themoviedb.org/settings/api). Set it as the `TMDB_API_KEY` environment variable, or put it in `.streamlit/secrets.toml`:

```toml
TMDB_API_KEY = "your_key"
```

Without a key, the app still recommends films but shows no posters.

## Test

```bash
pip install -r requirements-dev.txt
pytest
```

## Changing the films

Each film in `data/movies.pkl` has a list of lowercase, stemmed words taken from its story, genres, cast and director. After changing the films, run `python build_similarity.py` to score them again.

The code that made the included scores is not in this repository. The script uses cosine similarity between word counts, which gives different results: most of the five recommendations change.

## Files

| File | Purpose |
| --- | --- |
| `app.py` | The page and the posters |
| `recommender.py` | Loads the data and picks similar films |
| `build_similarity.py` | Works out the scores |

This product uses the TMDB API but is not endorsed or certified by TMDB.

## License

[MIT](LICENSE)
