"""
User-related database operations: registration, watchlist, ratings
"""
from db import execute_query


def register_user(username, email=None):
    """Register a new user."""
    query = "INSERT INTO users (username, email) VALUES (%s, %s)"
    return execute_query(query, (username, email))


def get_user(username):
    """Get user by username."""
    query = "SELECT * FROM users WHERE username = %s"
    result = execute_query(query, (username,), fetch=True)
    return result[0] if result else None


def get_or_create_user(username):
    """Get existing user or create a new one."""
    user = get_user(username)
    if user:
        return user
    user_id = register_user(username)
    return get_user(username)


# ─────────────────────────────────────────────
# WATCHLIST
# ─────────────────────────────────────────────

def add_to_watchlist(user_id, movie_id):
    """Add a movie to user's watchlist."""
    query = "INSERT IGNORE INTO watchlist (user_id, movie_id) VALUES (%s, %s)"
    return execute_query(query, (user_id, movie_id))


def remove_from_watchlist(user_id, movie_id):
    """Remove a movie from user's watchlist."""
    query = "DELETE FROM watchlist WHERE user_id = %s AND movie_id = %s"
    return execute_query(query, (user_id, movie_id))


def mark_as_watched(user_id, movie_id):
    """Mark a movie as watched."""
    query = "UPDATE watchlist SET watched = TRUE WHERE user_id = %s AND movie_id = %s"
    return execute_query(query, (user_id, movie_id))


def get_watchlist(user_id):
    """Get user's watchlist with movie details."""
    query = """
        SELECT m.id, m.title, g.name AS genre, m.release_year,
               m.rating, m.director, w.watched, w.added_at
        FROM watchlist w
        JOIN movies m ON w.movie_id = m.id
        JOIN genres g ON m.genre_id = g.id
        WHERE w.user_id = %s
        ORDER BY w.added_at DESC
    """
    return execute_query(query, (user_id,), fetch=True)


# ─────────────────────────────────────────────
# RATINGS & REVIEWS
# ─────────────────────────────────────────────

def rate_movie(user_id, movie_id, rating, review=None):
    """Rate a movie and optionally add a review."""
    query = """
        INSERT INTO user_ratings (user_id, movie_id, rating, review)
        VALUES (%s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE rating = %s, review = %s, rated_at = CURRENT_TIMESTAMP
    """
    return execute_query(query, (user_id, movie_id, rating, review, rating, review))


def get_user_ratings(user_id):
    """Get all ratings by a user."""
    query = """
        SELECT m.title, g.name AS genre, ur.rating, ur.review, ur.rated_at
        FROM user_ratings ur
        JOIN movies m ON ur.movie_id = m.id
        JOIN genres g ON m.genre_id = g.id
        WHERE ur.user_id = %s
        ORDER BY ur.rated_at DESC
    """
    return execute_query(query, (user_id,), fetch=True)


def get_movie_reviews(movie_id):
    """Get all user reviews for a movie."""
    query = """
        SELECT u.username, ur.rating, ur.review, ur.rated_at
        FROM user_ratings ur
        JOIN users u ON ur.user_id = u.id
        WHERE ur.movie_id = %s
        ORDER BY ur.rated_at DESC
    """
    return execute_query(query, (movie_id,), fetch=True)


def recommend_from_watchlist(user_id, limit=5):
    """Recommend movies based on user's highly-rated movies (collaborative style)."""
    # Find genres user rated highly
    query = """
        SELECT m.genre_id, AVG(ur.rating) AS avg_rating
        FROM user_ratings ur
        JOIN movies m ON ur.movie_id = m.id
        WHERE ur.user_id = %s
        GROUP BY m.genre_id
        ORDER BY avg_rating DESC
        LIMIT 2
    """
    fav_genres = execute_query(query, (user_id,), fetch=True)
    if not fav_genres:
        return []

    genre_ids = [g['genre_id'] for g in fav_genres]
    placeholders = ','.join(['%s'] * len(genre_ids))

    # Get already-rated movie IDs to exclude
    rated = execute_query(
        "SELECT movie_id FROM user_ratings WHERE user_id = %s",
        (user_id,), fetch=True
    )
    rated_ids = [r['movie_id'] for r in rated] if rated else [0]
    rated_placeholders = ','.join(['%s'] * len(rated_ids))

    query = f"""
        SELECT m.id, m.title, g.name AS genre, m.release_year,
               m.rating, m.director, m.duration_min
        FROM movies m
        JOIN genres g ON m.genre_id = g.id
        WHERE m.genre_id IN ({placeholders})
          AND m.id NOT IN ({rated_placeholders})
        ORDER BY m.rating DESC
        LIMIT %s
    """
    params = genre_ids + rated_ids + [limit]
    return execute_query(query, params, fetch=True)
