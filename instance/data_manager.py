class DataManager:
    def __init__(self):
        # Beispiel-Daten (später durch Datenbank ersetzen)
        self.users = {
            1: {
                "name": "Alice",
                "movies": []
            },
            2: {
                "name": "Bob",
                "movies": []
            }
        }

    # 📌 Alle Nutzer abrufen
    def get_all_users(self):
        return self.users

    # 📌 Filme eines Nutzers abrufen
    def get_user_movies(self, user_id):
        return self.users[user_id]["movies"]

    # 📌 Film hinzufügen
    def add_movie(self, user_id, movie):
        self.users[user_id]["movies"].append(movie)

    # 📌 Film löschen
    def delete_movie(self, user_id, movie_name):
        movies = self.users[user_id]["movies"]
        self.users[user_id]["movies"] = [
            m for m in movies if m["title"] != movie_name
        ]

    # 📌 Film aktualisieren
    def update_movie(self, user_id, movie_name, new_data):
        for movie in self.users[user_id]["movies"]:
            if movie["title"] == movie_name:
                movie.update(new_data)

    # 📌 Nutzer hinzufügen
    def add_user(self, user_id, name):
        self.users[user_id] = {
            "name": name,
            "movies": []
        }