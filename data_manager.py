from sqlalchemy.exc import SQLAlchemyError

from models import db, User, Movie


class DatabaseError(Exception):
    """Raised when a database operation cannot be completed safely."""


class DataManager:
    def __init__(self, app=None):
        if app:
            self.init_app(app)

    def init_app(self, app):
        db.init_app(app)
        try:
            with app.app_context():
                db.create_all()
        except SQLAlchemyError as exc:
            app.logger.exception("Database initialization failed")
            raise DatabaseError("Die Datenbank konnte nicht initialisiert werden.") from exc

    # User Methoden
    def create_user(self, name):
        try:
            new_user = User(name=name)
            db.session.add(new_user)
            db.session.commit()
            return new_user
        except SQLAlchemyError as exc:
            db.session.rollback()
            raise DatabaseError("Nutzer konnte nicht gespeichert werden.") from exc

    def get_users(self):
        try:
            return User.query.all()
        except SQLAlchemyError as exc:
            raise DatabaseError("Nutzer konnten nicht geladen werden.") from exc

    def get_user(self, user_id):
        try:
            return User.query.get(user_id)
        except SQLAlchemyError as exc:
            raise DatabaseError("Nutzer konnte nicht geladen werden.") from exc

    # Movie Methoden
    def get_movies(self, user_id):
        user = self.get_user(user_id)
        if not user:
            return None
        try:
            return Movie.query.filter_by(user_id=user_id).all()
        except SQLAlchemyError as exc:
            raise DatabaseError("Filme konnten nicht geladen werden.") from exc

    def add_movie(self, movie):
        try:
            db.session.add(movie)
            db.session.commit()
            return movie
        except SQLAlchemyError as exc:
            db.session.rollback()
            raise DatabaseError("Film konnte nicht gespeichert werden.") from exc

    def get_movie(self, movie_id):
        try:
            return Movie.query.get(movie_id)
        except SQLAlchemyError as exc:
            raise DatabaseError("Film konnte nicht geladen werden.") from exc

    def update_movie(self, movie_id, new_title):
        try:
            movie = self.get_movie(movie_id)
            if movie:
                movie.title = new_title
                db.session.commit()
                return movie
            return None
        except SQLAlchemyError as exc:
            db.session.rollback()
            raise DatabaseError("Film konnte nicht aktualisiert werden.") from exc

    def delete_movie(self, movie_id):
        try:
            movie = self.get_movie(movie_id)
            if movie:
                db.session.delete(movie)
                db.session.commit()
                return True
            return False
        except SQLAlchemyError as exc:
            db.session.rollback()
            raise DatabaseError("Film konnte nicht gelöscht werden.") from exc
