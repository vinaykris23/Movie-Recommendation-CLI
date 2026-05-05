# Movie Recommendation App
**Python + MySQL CLI Application**

---

## 📁 Project Structure

```
movie_app/
├── main.py              # Entry point & all menus
├── movies.py            # Movie queries & recommendations
├── users.py             # User, watchlist & ratings logic
├── db.py                # MySQL connection manager
├── display.py           # Colored CLI output helpers
├── config.py            # DB credentials & app settings
├── requirements.txt     # Python dependencies
└── database/
    └── schema.sql       # MySQL schema + seed data (35 movies)
```

---

## ⚙️ Setup Instructions

### 1. Install Python dependency
```bash
pip install -r requirements.txt
```

### 2. Configure MySQL credentials
Edit `config.py`:
```python
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',        # your MySQL username
    'password': 'secret',  # your MySQL password
    'database': 'movie_db',
    'port': 3306
}
```

### 3. Run the app
```bash
python main.py
```
The app will automatically create the database, tables, and seed 35 movies on first run.

---

## 🗃️ Database Schema

```
genres         → id, name
movies         → id, title, genre_id, release_year, rating, director, duration_min, description, language
users          → id, username, email, created_at
watchlist      → id, user_id, movie_id, added_at, watched
user_ratings   → id, user_id, movie_id, rating, review, rated_at
```

---

## ✨ Features

| Feature | Description |
|---|---|
| 🔍 Search | By title or director keyword |
| 🎭 Browse by Genre | Filter by any of 10 genres |
| ⭐ Browse by Rating | Set min/max rating range |
| 📅 Browse by Year | All movies from a given year |
| 🏆 Top Rated | Top N movies ranked by rating |
| 🤖 Smart Recommendations | By genre, director, similarity, or user taste |
| 💎 Hidden Gems | Underrated movies you may have missed |
| 📋 Watchlist | Add, remove, and track watched movies |
| ⭐ User Ratings | Rate movies and write reviews |
| ➕ Add Movies | Add new movies to the database |
| 📊 Stats | Live database statistics |

---

## 🔑 SQL Concepts Used

- `JOIN` (INNER, LEFT)
- `GROUP BY` + `AVG()`, `COUNT()`
- `INSERT ... ON DUPLICATE KEY UPDATE`
- `INSERT IGNORE`
- Subqueries and dynamic `IN` clauses
- Foreign keys & relational integrity
- `LIKE` for fuzzy search
- `BETWEEN` for range queries
- `ORDER BY` + `LIMIT`

---

## 🧪 Sample Usage

```
1. Run the app → python main.py
2. Enter a username to log in (auto-created if new)
3. Browse → Top Rated Movies → Enter a movie ID → Add to Watchlist
4. Recommendations → By Genre & Rating → "Sci-Fi" → min 8.0
5. My Profile → My Watchlist → Mark as Watched
```
