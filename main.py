import os
import sys
from db import execute_script, get_connection
from movies import (
    search_movies, get_movies_by_genre, get_movies_by_rating,
    get_movies_by_year, get_top_movies, get_movie_details,
    get_all_genres, recommend_by_genre_and_rating, recommend_similar,
    recommend_by_director, recommend_hidden_gems, add_movie, get_movie_stats
)
from users import (
    get_or_create_user, add_to_watchlist, remove_from_watchlist,
    mark_as_watched, get_watchlist, rate_movie, get_user_ratings,
    get_movie_reviews, recommend_from_watchlist
)
from display import (
    clear, header, section, success, error, info,
    print_movie_table, print_movie_detail, print_watchlist,
    print_stats, menu, prompt, pause, C
)
from config import APP_CONFIG

# ─────────────────────────────────────────────
# SETUP
# ─────────────────────────────────────────────

def setup_database():
    print(f"\n  {C.CYAN}Setting up database...{C.RESET}")
    schema_path = os.path.join(os.path.dirname(__file__), 'database', 'schema.sql')
    if execute_script(schema_path):
        success("Database ready!")
        return True
    else:
        error("Database setup failed. Check config.py and MySQL connection.")
        return False


def check_connection():
    """Verify MySQL connection."""
    conn = get_connection()
    if conn:
        conn.close()
        return True
    return False


# ─────────────────────────────────────────────
# BROWSE MENUS
# ─────────────────────────────────────────────

def browse_menu(user):
    while True:
        header("Browse Movies")
        choice = menu([
            "Top Rated Movies",
            "Browse by Genre",
            "Browse by Rating",
            "Browse by Year",
            "Search by Title / Director",
            "View Movie Details",
        ], "Browse Options")

        if choice == 1:
            movies = get_top_movies(15)
            print_movie_table(movies, "Top 15 Movies")
            view_details_prompt(user)

        elif choice == 2:
            genres = get_all_genres()
            if genres:
                section("Available Genres")
                for i, g in enumerate(genres, 1):
                    print(f"    {C.CYAN}{i}.{C.RESET}  {g['name']}")
                name = prompt("\n  Enter genre name")
                if name:
                    movies = get_movies_by_genre(name)
                    print_movie_table(movies, f" {name} Movies")
                    view_details_prompt(user)

        elif choice == 3:
            min_r = prompt("Minimum rating (e.g. 7.5)", "7.0")
            max_r = prompt("Maximum rating (e.g. 10.0)", "10.0")
            try:
                movies = get_movies_by_rating(float(min_r), float(max_r))
                print_movie_table(movies, f"Movies rated {min_r}–{max_r}")
                view_details_prompt(user)
            except (ValueError, TypeError):
                error("Invalid rating entered.")

        elif choice == 4:
            year = prompt("Enter year (e.g. 2019)")
            if year:
                movies = get_movies_by_year(year)
                print_movie_table(movies, f"Movies from {year}")
                view_details_prompt(user)

        elif choice == 5:
            keyword = prompt("Search keyword")
            if keyword:
                movies = search_movies(keyword)
                print_movie_table(movies, f"Results for '{keyword}'")
                view_details_prompt(user)

        elif choice == 6:
            view_details_prompt(user, ask_first=True)

        elif choice == 0:
            break
        pause()


def view_details_prompt(user, ask_first=False):

    if ask_first:
        movie_id = prompt("Enter Movie ID to view details")
    else:
        movie_id = prompt("Enter Movie ID for details (or press Enter to skip)")

    if not movie_id:
        return

    try:
        movie_id = int(movie_id)
    except ValueError:
        error("Invalid ID.")
        return

    movie = get_movie_details(movie_id)
    if not movie:
        error("Movie not found.")
        return

    print_movie_detail(movie)

    # Reviews
    reviews = get_movie_reviews(movie_id)
    if reviews:
        section("User Reviews")
        for r in reviews[:5]:
            stars = '★' * int(r['rating'])
            print(f"  {C.CYAN}{r['username']}{C.RESET}  {C.YELLOW}{stars} {r['rating']}{C.RESET}")
            if r['review']:
                print(f"  {C.DIM}  \"{r['review']}\"{C.RESET}")
        print()

    if user:
        action = menu([
            "Add to Watchlist",
            "Rate this Movie",
            "Get Similar Recommendations",
        ], "What would you like to do?")

        if action == 1:
            add_to_watchlist(user['id'], movie_id)
            success(f"'{movie['title']}' added to your watchlist!")
        elif action == 2:
            rating = prompt("Your rating (1.0 – 10.0)")
            review = prompt("Short review (optional)")
            try:
                rate_movie(user['id'], movie_id, float(rating), review)
                success("Rating saved!")
            except (ValueError, TypeError):
                error("Invalid rating.")
        elif action == 3:
            recs = recommend_similar(movie_id)
            print_movie_table(recs, f"🎯 Similar to '{movie['title']}'")


# ─────────────────────────────────────────────
# RECOMMENDATIONS MENU
# ─────────────────────────────────────────────

def recommendations_menu(user):
    while True:
        header("Recommendations")
        choice = menu([
            "By Genre & Rating",
            "By Director",
            "Hidden Gems (Underrated)",
            "Based on My Ratings" + ("" if user else " (Login required)"),
            "Similar to a Movie",
        ], "Recommendation Type")

        if choice == 1:
            genres = get_all_genres()
            section("Available Genres")
            for i, g in enumerate(genres, 1):
                print(f"    {C.CYAN}{i}.{C.RESET}  {g['name']}")
            genre = prompt("\n  Genre name")
            min_r = prompt("Minimum rating", "7.0")
            if genre:
                try:
                    movies = recommend_by_genre_and_rating(genre, float(min_r))
                    print_movie_table(movies, f"Top {genre} picks")
                except ValueError:
                    error("Invalid rating.")

        elif choice == 2:
            director = prompt("Director name")
            if director:
                movies = recommend_by_director(director)
                print_movie_table(movies, f"Movies by '{director}'")

        elif choice == 3:
            min_year = prompt("From year", "2000")
            try:
                movies = recommend_hidden_gems(int(min_year))
                print_movie_table(movies, "Hidden Gems")
            except ValueError:
                error("Invalid year.")

        elif choice == 4:
            if not user:
                error("Please login first.")
            else:
                movies = recommend_from_watchlist(user['id'])
                if movies:
                    print_movie_table(movies, "Picked for You")
                else:
                    info("Rate some movies first for personalized picks!")

        elif choice == 5:
            movie_id = prompt("Enter Movie ID")
            if movie_id:
                try:
                    movies = recommend_similar(int(movie_id))
                    print_movie_table(movies, "Similar Movies")
                except ValueError:
                    error("Invalid ID.")

        elif choice == 0:
            break
        pause()


# ─────────────────────────────────────────────
# USER PROFILE MENU
# ─────────────────────────────────────────────

def profile_menu(user):
    while True:
        header(f"My Profile — {user['username']}")
        choice = menu([
            "My Watchlist",
            "Mark Movie as Watched",
            "Remove from Watchlist",
            "My Ratings & Reviews",
            "Rate a Movie",
        ], "Profile Options")

        if choice == 1:
            movies = get_watchlist(user['id'])
            print_watchlist(movies)

        elif choice == 2:
            movies = get_watchlist(user['id'])
            print_watchlist(movies)
            movie_id = prompt("Enter Movie ID to mark as watched")
            if movie_id:
                try:
                    mark_as_watched(user['id'], int(movie_id))
                    success("Marked as watched!")
                except ValueError:
                    error("Invalid ID.")

        elif choice == 3:
            movies = get_watchlist(user['id'])
            print_watchlist(movies)
            movie_id = prompt("Enter Movie ID to remove")
            if movie_id:
                try:
                    remove_from_watchlist(user['id'], int(movie_id))
                    success("Removed from watchlist.")
                except ValueError:
                    error("Invalid ID.")

        elif choice == 4:
            ratings = get_user_ratings(user['id'])
            if not ratings:
                info("You haven't rated any movies yet.")
            else:
                section("My Ratings")
                for r in ratings:
                    stars = '★' * int(float(r['rating']))
                    print(f"  {C.BOLD}{r['title']}{C.RESET}  {C.YELLOW}{stars} {r['rating']}/10{C.RESET}")
                    if r['review']:
                        print(f"  {C.DIM}  \"{r['review']}\"{C.RESET}")
                print()

        elif choice == 5:
            movie_id = prompt("Movie ID to rate")
            rating   = prompt("Your rating (1–10)")
            review   = prompt("Short review (optional)")
            if movie_id and rating:
                try:
                    rate_movie(user['id'], int(movie_id), float(rating), review)
                    success("Rating saved!")
                except ValueError:
                    error("Invalid input.")

        elif choice == 0:
            break
        pause()


# ─────────────────────────────────────────────
# ADD MOVIE (ADMIN)
# ─────────────────────────────────────────────

def add_movie_menu():
    header("Add New Movie")
    genres = get_all_genres()
    section("Genres")
    for g in genres:
        print(f"    {C.CYAN}{g['id']}.{C.RESET}  {g['name']}")

    title      = prompt("Title")
    genre_id   = prompt("Genre ID")
    year       = prompt("Release Year")
    rating     = prompt("Rating (0–10)")
    director   = prompt("Director")
    duration   = prompt("Duration (minutes)")
    description = prompt("Short Description")
    language   = prompt("Language", "English")

    if title and genre_id and year and rating:
        try:
            movie_id = add_movie(
                title, int(genre_id), int(year), float(rating),
                director, int(duration or 0), description, language
            )
            if movie_id:
                success(f"Movie '{title}' added with ID {movie_id}!")
            else:
                error("Failed to add movie.")
        except ValueError:
            error("Invalid input values.")
    else:
        error("Title, Genre, Year, and Rating are required.")
    pause()


# ─────────────────────────────────────────────
# MAIN MENU
# ─────────────────────────────────────────────

def main():
    clear()
    header("🎬 VK23 — Movie Recommendation App")

    # Connection check
    info("Connecting to MySQL...")
    if not check_connection():
        error("Cannot connect to MySQL. Update config.py with your credentials.")
        sys.exit(1)

    if not setup_database():
        sys.exit(1)

    # Login
    user = None
    section("Welcome")
    print(f"  {C.DIM}Login to access watchlist, ratings & personalized picks.{C.RESET}")
    username = prompt("Username (or press Enter to continue as Guest)")
    if username:
        user = get_or_create_user(username)
        success(f"Welcome, {C.BOLD}{user['username']}{C.RESET}{C.GREEN}!")

    # Main loop
    while True:
        clear()
        header("🎬 CineMatch")

        logged_in_msg = f"  {C.DIM}Logged in as: {C.CYAN}{user['username']}{C.RESET}" if user else f"  {C.DIM}Browsing as Guest{C.RESET}"
        print(logged_in_msg)

        stats = get_movie_stats()
        print(f"  {C.DIM}Movies: {stats['total_movies']} | Avg Rating: {stats['avg_rating']} | Top Genre: {stats['top_genre']}{C.RESET}\n")

        options = [
            "Browse Movies",
            "Get Recommendations",
            "Database Stats",
            "Add New Movie",
        ]
        if user:
            options.insert(2, f"My Profile ({user['username']})")

        choice = menu(options, "Main Menu")

        if choice == 1:
            browse_menu(user)
        elif choice == 2:
            recommendations_menu(user)
        elif choice == 3 and user:
            profile_menu(user)
        elif (choice == 3 and not user) or (choice == 4 and user):
            clear()
            header("Database Stats")
            print_stats(stats)
            pause()
        elif (choice == 4 and not user) or (choice == 5 and user):
            clear()
            add_movie_menu()
        elif choice == 0:
            clear()
            print(f"\n  {C.YELLOW}Thanks for using CineMatch! Happy watching 🍿{C.RESET}\n")
            sys.exit(0)
        else:
            error("Invalid choice.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n  {C.YELLOW}Goodbye! {C.RESET}\n")
        sys.exit(0)
