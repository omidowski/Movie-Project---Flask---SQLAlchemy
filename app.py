import os
import requests
from flask import Flask, render_template, request, redirect, url_for, flash
from models import Movie
from data_manager import DataManager, DatabaseError


def load_env_file(path=".env"):
    if not os.path.exists(path):
        return

    with open(path, encoding="utf-8") as env_file:
        for line in env_file:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))

app = Flask(__name__)
load_env_file()
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///movieweb.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'supersecretkey')

try:
    data_manager = DataManager(app)
except DatabaseError:
    data_manager = DataManager()
    app.logger.exception("Application started without a ready database")

OMDB_API_KEY = (os.getenv("OMDB_API_KEY") or os.getenv("API_KEY", "")).strip()


def fetch_movie_from_omdb(title):
    if not OMDB_API_KEY or OMDB_API_KEY == "your_api_key_here":
        raise ValueError("OMDB_API_KEY fehlt. Bitte trage deinen API-Key in die .env Datei ein.")

    url = "http://www.omdbapi.com/"
    params = {
        "apikey": OMDB_API_KEY,
        "t": title
    }

    try:
        response = requests.get(url, params=params, timeout=5)
        response.raise_for_status()
        data = response.json()
    except requests.Timeout as exc:
        raise ValueError("Die OMDb API antwortet gerade nicht rechtzeitig.") from exc
    except requests.RequestException as exc:
        raise ValueError("Verbindung zur OMDb API fehlgeschlagen.") from exc
    except ValueError as exc:
        raise ValueError("Unerwartete Antwort von der OMDb API.") from exc

    if not isinstance(data, dict):
        raise ValueError("Unerwartetes Antwortformat von der OMDb API.")

    if data.get("Response") == "False":
        api_error = data.get("Error", "Film nicht gefunden.")
        if "invalid api key" in api_error.lower():
            raise ValueError("OMDB_API_KEY ist ungültig. Bitte prüfe den API-Key in der .env Datei.")
        raise ValueError(api_error)

    if not data.get("Title"):
        raise ValueError("Die OMDb API hat keinen Filmtitel zurückgegeben.")

    return data


@app.route('/')
def index():
    try:
        users = data_manager.get_users()
    except DatabaseError as e:
        flash(str(e), "error")
        users = []
    return render_template('index.html', users=users)


@app.route('/users', methods=['POST'])
def create_user():
    name = request.form.get('name', '').strip()

    if not name:
        flash("Name darf nicht leer sein", "error")
        return redirect(url_for('index'))

    try:
        data_manager.create_user(name)
    except DatabaseError as e:
        flash(str(e), "error")
    return redirect(url_for('index'))


@app.route('/users/<int:user_id>/movies')
def list_movies(user_id):
    try:
        movies = data_manager.get_movies(user_id)
    except DatabaseError as e:
        flash(str(e), "error")
        return redirect(url_for('index'))

    if movies is None:
        flash("User nicht gefunden", "error")
        return redirect(url_for('index'))

    return render_template('movies.html', movies=movies, user_id=user_id)


@app.route('/users/<int:user_id>/movies', methods=['POST'])
def add_movie(user_id):
    title = request.form.get('title', '').strip()

    if not title:
        flash("Titel darf nicht leer sein", "error")
        return redirect(url_for('list_movies', user_id=user_id))

    try:
        movie_data = fetch_movie_from_omdb(title)

        year = movie_data.get("Year", "")
        year = int(year[:4]) if year[:4].isdigit() else None

        movie = Movie(
            title=movie_data.get("Title"),
            director=movie_data.get("Director"),
            year=year,
            poster_url=movie_data.get("Poster"),
            user_id=user_id
        )

        data_manager.add_movie(movie)

    except (ValueError, DatabaseError) as e:
        flash(str(e), "error")

    return redirect(url_for('list_movies', user_id=user_id))


@app.route('/users/<int:user_id>/movies/<int:movie_id>/update', methods=['POST'])
def update_movie(user_id, movie_id):
    new_title = request.form.get('title', '').strip()

    if not new_title:
        flash("Titel darf nicht leer sein", "error")
        return redirect(url_for('list_movies', user_id=user_id))

    try:
        updated_movie = data_manager.update_movie(movie_id, new_title)
        if not updated_movie:
            flash("Film nicht gefunden", "error")
    except DatabaseError as e:
        flash(str(e), "error")
    return redirect(url_for('list_movies', user_id=user_id))


@app.route('/users/<int:user_id>/movies/<int:movie_id>/delete', methods=['POST'])
def delete_movie(user_id, movie_id):
    try:
        deleted = data_manager.delete_movie(movie_id)
        if not deleted:
            flash("Film nicht gefunden", "error")
    except DatabaseError as e:
        flash(str(e), "error")
    return redirect(url_for('list_movies', user_id=user_id))


if __name__ == '__main__':
    app.run(debug=True)
