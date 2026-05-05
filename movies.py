
from db import execute_query


# ─────────────────────────────────────────────
# SEARCH & BROWSE
# ─────────────────────────────────────────────

def search_movies(keyword):
    """Search movies by title or director."""
    query = """
        SELECT m.id, m.title, g.name AS genre, m.release_year,
               m.rating, m.director, m.duration_min, m.language
        FROM movies m
        JOIN genres g ON m.genre_id = g.id
        WHERE m.title LIKE %s OR m.director LIKE %s
        ORDER BY m.rating DESC
    """
    keyword = f"%{keyword}%"
    return execute_query(query, (keyword, keyword), fetch=True)


def get_movies_by_genre(genre_name):
    """Get all movies for a specific genre."""
    query = """
        SELECT m.id, m.title, g.name AS genre, m.release_year,
               m.rating, m.director, m.duration_min, m.language
        FROM movies m
        JOIN genres g ON m.genre_id = g.id
        WHERE g.name LIKE %s
        ORDER BY m.rating DESC
    """
    return execute_query(query, (f"%{genre_name}%",), fetch=True)


def get_movies_by_rating(min_rating, max_rating=10.0):
    """Get movies within a rating range."""
    query = """
        SELECT m.id, m.title, g.name AS genre, m.release_year,
               m.rating, m.director, m.duration_min, m.language
        FROM movies m
        JOIN genres g ON m.genre_id = g.id
        WHERE m.rating BETWEEN %s AND %s
        ORDER BY m.rating DESC
    """
    return execute_query(query, (min_rating, max_rating), fetch=True)


def get_movies_by_year(year):
    """Get movies released in a specific year."""
    query = """
        SELECT m.id, m.title, g.name AS genre, m.release_year,
               m.rating, m.director, m.duration_min, m.language
        FROM movies m
        JOIN genres g ON m.genre_id = g.id
        WHERE m.release_year = %s
        ORDER BY m.rating DESC
    """
    return execute_query(query, (year,), fetch=True)


def get_top_movies(limit=10):
    """Get top-rated movies."""
    query = """
        SELECT m.id, m.title, g.name AS genre, m.release_year,
               m.rating, m.director, m.duration_min, m.language
        FROM movies m
        JOIN genres g ON m.genre_id = g.id
        ORDER BY m.rating DESC
        LIMIT %s
    """
    return execute_query(query, (limit,), fetch=True)


def get_movie_details(movie_id):
    """Get full details of a movie including description."""
    query = """
        SELECT m.*, g.name AS genre,
               AVG(ur.rating) AS user_avg_rating,
               COUNT(ur.id) AS total_reviews
        FROM movies m
        JOIN genres g ON m.genre_id = g.id
        LEFT JOIN user_ratings ur ON m.id = ur.movie_id
        WHERE m.id = %s
        GROUP BY m.id
    """
    result = execute_query(query, (movie_id,), fetch=True)
    return result[0] if result else None


def get_all_genres():
    """Get all available genres."""
    query = "SELECT * FROM genres ORDER BY name"
    return execute_query(query, fetch=True)


# ─────────────────────────────────────────────
# RECOMMENDATIONS
# ─────────────────────────────────────────────

def recommend_by_genre_and_rating(genre_name, min_rating=7.0, limit=5):
    """Recommend top movies in a genre above a rating threshold."""
    query = """
        SELECT m.id, m.title, g.name AS genre, m.release_year,
               m.rating, m.director, m.duration_min
        FROM movies m
        JOIN genres g ON m.genre_id = g.id
        WHERE g.name LIKE %s AND m.rating >= %s
        ORDER BY m.rating DESC
        LIMIT %s
    """
    return execute_query(query, (f"%{genre_name}%", min_rating, limit), fetch=True)


def recommend_similar(movie_id, limit=5):
    """Recommend movies similar to a given movie (same genre, similar rating)."""
    # First get the movie's genre and rating
    movie = get_movie_details(movie_id)
    if not movie:
        return []

    query = """
        SELECT m.id, m.title, g.name AS genre, m.release_year,
               m.rating, m.director, m.duration_min
        FROM movies m
        JOIN genres g ON m.genre_id = g.id
        WHERE m.genre_id = %s
          AND m.id != %s
          AND m.rating BETWEEN %s AND %s
        ORDER BY ABS(m.rating - %s), m.rating DESC
        LIMIT %s
    """
    base_rating = float(movie['rating'])
    return execute_query(query, (
        movie['genre_id'],
        movie_id,
        max(0, base_rating - 2),
        min(10, base_rating + 2),
        base_rating,
        limit
    ), fetch=True)


def recommend_by_director(director_name, limit=5):
    """Recommend movies by a specific director."""
    query = """
        SELECT m.id, m.title, g.name AS genre, m.release_year,
               m.rating, m.director, m.duration_min
        FROM movies m
        JOIN genres g ON m.genre_id = g.id
        WHERE m.director LIKE %s
        ORDER BY m.rating DESC
        LIMIT %s
    """
    return execute_query(query, (f"%{director_name}%", limit), fetch=True)


def recommend_hidden_gems(min_year=2000, max_rating_threshold=7.5, limit=5):
    """Recommend underrated movies (good rating but less known)."""
    query = """
        SELECT m.id, m.title, g.name AS genre, m.release_year,
               m.rating, m.director, m.duration_min
        FROM movies m
        JOIN genres g ON m.genre_id = g.id
        WHERE m.release_year >= %s
          AND m.rating >= 7.0
          AND m.rating <= %s
        ORDER BY m.rating DESC
        LIMIT %s
    """
    return execute_query(query, (min_year, max_rating_threshold, limit), fetch=True)


# ─────────────────────────────────────────────
# ADMIN - ADD MOVIE
# ─────────────────────────────────────────────

def add_movie(title, genre_id, release_year, rating, director, duration_min, description, language='English'):
    """Add a new movie to the database."""
    query = """
        INSERT INTO movies (title, genre_id, release_year, rating, director, duration_min, description, language)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """
    return execute_query(query, (title, genre_id, release_year, rating, director, duration_min, description, language))


def get_movie_stats():
    """Get database statistics."""
    stats = {}

    result = execute_query("SELECT COUNT(*) AS total FROM movies", fetch=True)
    stats['total_movies'] = result[0]['total'] if result else 0

    result = execute_query("SELECT COUNT(*) AS total FROM genres", fetch=True)
    stats['total_genres'] = result[0]['total'] if result else 0

    result = execute_query("SELECT AVG(rating) AS avg FROM movies", fetch=True)
    stats['avg_rating'] = round(float(result[0]['avg'] or 0), 2) if result else 0

    result = execute_query("SELECT MAX(rating) AS max FROM movies", fetch=True)
    stats['highest_rated'] = float(result[0]['max'] or 0) if result else 0

    result = execute_query("""
        SELECT g.name, COUNT(m.id) AS count
        FROM genres g LEFT JOIN movies m ON g.id = m.genre_id
        GROUP BY g.id ORDER BY count DESC LIMIT 1
    """, fetch=True)
    stats['top_genre'] = result[0]['name'] if result else 'N/A'

    return stats
