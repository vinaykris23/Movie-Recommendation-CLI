
import os


# ─────────────────────────────────────────────
# COLORS & STYLES (ANSI)
# ─────────────────────────────────────────────
class Colors:
    RESET   = '\033[0m'
    BOLD    = '\033[1m'
    DIM     = '\033[2m'

    BLACK   = '\033[30m'
    RED     = '\033[31m'
    GREEN   = '\033[32m'
    YELLOW  = '\033[33m'
    BLUE    = '\033[34m'
    MAGENTA = '\033[35m'
    CYAN    = '\033[36m'
    WHITE   = '\033[37m'

    BG_BLACK  = '\033[40m'
    BG_RED    = '\033[41m'
    BG_BLUE   = '\033[44m'
    BG_CYAN   = '\033[46m'


C = Colors


def clear():
    os.system('cls' if os.name == 'nt' else 'clear')


def header(title="🎬 CineMatch"):
    print(f"\n{C.BOLD}{C.CYAN}{'═' * 60}{C.RESET}")
    print(f"{C.BOLD}{C.YELLOW}  {title}{C.RESET}")
    print(f"{C.BOLD}{C.CYAN}{'═' * 60}{C.RESET}\n")


def section(title):
    print(f"\n{C.BOLD}{C.MAGENTA}  ◆ {title}{C.RESET}")
    print(f"  {C.DIM}{'─' * 50}{C.RESET}")


def success(msg):
    print(f"\n  {C.GREEN}✔  {msg}{C.RESET}")


def error(msg):
    print(f"\n  {C.RED}✗  {msg}{C.RESET}")


def info(msg):
    print(f"  {C.CYAN}ℹ  {msg}{C.RESET}")


def star_rating(rating):
    """Convert numeric rating to visual stars."""
    rating = float(rating or 0)
    full  = int(rating / 2)
    half  = 1 if (rating / 2 - full) >= 0.5 else 0
    empty = 5 - full - half
    return f"{'★' * full}{'½' * half}{'☆' * empty}"


def rating_color(rating):
    rating = float(rating or 0)
    if rating >= 8.5:
        return C.GREEN + C.BOLD
    elif rating >= 7.0:
        return C.YELLOW
    elif rating >= 5.5:
        return C.WHITE
    else:
        return C.RED


def print_movie_row(i, movie, show_watched=False):
    """Print a single movie as a formatted row."""
    rating = float(movie.get('rating') or 0)
    rc = rating_color(rating)
    watched = ''
    if show_watched:
        watched = f"  {C.GREEN}[✔ Watched]{C.RESET}" if movie.get('watched') else f"  {C.DIM}[Unwatched]{C.RESET}"

    print(
        f"  {C.DIM}{i:>2}.{C.RESET} "
        f"{C.BOLD}{C.WHITE}{movie['title']:<38}{C.RESET}"
        f"{rc}{rating:>4.1f}{C.RESET} {C.DIM}{star_rating(rating)}{C.RESET}"
        f"  {C.CYAN}{movie.get('genre', ''):<12}{C.RESET}"
        f"  {C.DIM}{movie.get('release_year', '')}{C.RESET}"
        f"{watched}"
    )


def print_movie_table(movies, title="Results", show_watched=False):
    """Print a list of movies in a formatted table."""
    if not movies:
        print(f"\n  {C.DIM}No movies found.{C.RESET}")
        return

    section(title)
    print(
        f"  {C.DIM}{'#':>2}  {'Title':<38}{'Rating':>6}  {'Genre':<12}  Year{C.RESET}"
    )
    print(f"  {C.DIM}{'─' * 70}{C.RESET}")
    for i, movie in enumerate(movies, 1):
        print_movie_row(i, movie, show_watched)
    print()


def print_movie_detail(movie):
    """Print full details of a movie."""
    if not movie:
        error("Movie not found.")
        return

    rating = float(movie.get('rating') or 0)
    rc = rating_color(rating)
    user_avg = movie.get('user_avg_rating')
    reviews = movie.get('total_reviews', 0)

    print(f"\n  {C.BOLD}{C.YELLOW}{'─' * 56}{C.RESET}")
    print(f"  {C.BOLD}{C.WHITE}  🎬 {movie['title']}{C.RESET}")
    print(f"  {C.BOLD}{C.YELLOW}{'─' * 56}{C.RESET}")
    print(f"  {C.DIM}Genre    :{C.RESET}  {C.CYAN}{movie.get('genre', 'N/A')}{C.RESET}")
    print(f"  {C.DIM}Director :{C.RESET}  {movie.get('director', 'N/A')}")
    print(f"  {C.DIM}Year     :{C.RESET}  {movie.get('release_year', 'N/A')}")
    print(f"  {C.DIM}Duration :{C.RESET}  {movie.get('duration_min', 'N/A')} min")
    print(f"  {C.DIM}Language :{C.RESET}  {movie.get('language', 'English')}")
    print(f"  {C.DIM}IMDb     :{C.RESET}  {rc}{rating:.1f}/10{C.RESET}  {C.DIM}{star_rating(rating)}{C.RESET}")
    if user_avg:
        print(f"  {C.DIM}User Avg :{C.RESET}  {C.GREEN}{float(user_avg):.1f}/10{C.RESET}  ({reviews} review{'s' if reviews != 1 else ''})")
    print(f"\n  {C.DIM}Synopsis:{C.RESET}")
    desc = movie.get('description', 'N/A')
    # Word wrap at 50 chars
    words = desc.split()
    line, lines = '', []
    for word in words:
        if len(line) + len(word) + 1 > 50:
            lines.append(line.strip())
            line = word + ' '
        else:
            line += word + ' '
    if line:
        lines.append(line.strip())
    for l in lines:
        print(f"  {C.DIM}  {l}{C.RESET}")
    print(f"\n  {C.BOLD}{C.YELLOW}{'─' * 56}{C.RESET}\n")


def print_watchlist(movies):
    """Print watchlist with watched status."""
    if not movies:
        print(f"\n  {C.DIM}Your watchlist is empty.{C.RESET}\n")
        return
    section("My Watchlist")
    print(f"  {C.DIM}{'#':>2}  {'Title':<38}{'Rating':>6}  {'Genre':<12}  Status{C.RESET}")
    print(f"  {C.DIM}{'─' * 75}{C.RESET}")
    for i, movie in enumerate(movies, 1):
        print_movie_row(i, movie, show_watched=True)
    print()


def print_stats(stats):
    """Display database statistics."""
    section("Database Stats")
    print(f"  🎬  Total Movies   :  {C.BOLD}{C.WHITE}{stats['total_movies']}{C.RESET}")
    print(f"  🎭  Genres         :  {C.BOLD}{C.WHITE}{stats['total_genres']}{C.RESET}")
    print(f"  ⭐  Average Rating :  {C.BOLD}{C.YELLOW}{stats['avg_rating']}{C.RESET}")
    print(f"  🏆  Highest Rated  :  {C.BOLD}{C.GREEN}{stats['highest_rated']}{C.RESET}")
    print(f"  🔥  Top Genre      :  {C.BOLD}{C.CYAN}{stats['top_genre']}{C.RESET}\n")


def menu(options, title="Choose an option"):
    """Display a numbered menu and return choice."""
    print(f"\n  {C.BOLD}{C.WHITE}{title}:{C.RESET}")
    for i, opt in enumerate(options, 1):
        print(f"    {C.CYAN}{i}.{C.RESET}  {opt}")
    print(f"    {C.DIM}0.  Back / Exit{C.RESET}")
    try:
        choice = input(f"\n  {C.BOLD}→ {C.RESET}").strip()
        return int(choice)
    except (ValueError, KeyboardInterrupt):
        return -1


def prompt(text, default=None):
    """Display an input prompt."""
    suffix = f" [{default}]" if default else ""
    try:
        val = input(f"  {C.CYAN}▸ {text}{suffix}: {C.RESET}").strip()
        return val if val else default
    except KeyboardInterrupt:
        return None


def pause():
    try:
        input(f"\n  {C.DIM}Press Enter to continue...{C.RESET}")
    except KeyboardInterrupt:
        pass
