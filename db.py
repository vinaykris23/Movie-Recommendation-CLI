
import mysql.connector
from mysql.connector import Error
from config import DB_CONFIG


def get_connection():
    """Create and return a MySQL database connection."""
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        if conn.is_connected():
            return conn
    except Error as e:
        print(f"  ✗ Database Error: {e}")
        return None


def execute_query(query, params=None, fetch=False):
    """Execute a query and optionally return results."""
    conn = get_connection()
    if not conn:
        return None

    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(query, params or ())

        if fetch:
            result = cursor.fetchall()
            return result
        else:
            conn.commit()
            return cursor.lastrowid
    except Error as e:
        print(f"  ✗ Query Error: {e}")
        return None
    finally:
        if conn.is_connected():
            cursor.close()
            conn.close()


def deduplicate_movies():
    """Remove duplicate movie rows, keeping the one with the lowest id per title."""
    conn = get_connection()
    if not conn:
        return
    try:
        cursor = conn.cursor()
        cursor.execute("""
            DELETE m1 FROM movies m1
            INNER JOIN movies m2
            WHERE m1.id > m2.id AND m1.title = m2.title
        """)
        removed = cursor.rowcount
        conn.commit()
        if removed:
            print(f"  ✔ Removed {removed} duplicate movie(s).")
        else:
            print(f"  ✔ No duplicates found.")
    except Error as e:
        print(f"  Warning (dedup): {e}")
    finally:
        if conn.is_connected():
            cursor.close()
            conn.close()


def execute_script(sql_file_path):
    """
    Execute a SQL script file.
    - Skips INSERT seed statements if movies table already has data.
    - Deduplicates movies on every startup to clean up existing duplicates.
    """
    conn = get_connection()
    if not conn:
        return False

    try:
        cursor = conn.cursor()

        # Check if movies already seeded — skip INSERTs if so
        skip_inserts = False
        try:
            cursor.execute("SELECT COUNT(*) FROM movies")
            row = cursor.fetchone()
            if row and row[0] > 0:
                skip_inserts = True
        except Error:
            pass

        with open(sql_file_path, 'r') as f:
            sql = f.read()

        statements = [s.strip() for s in sql.split(';') if s.strip()]
        for statement in statements:
            is_insert = statement.upper().lstrip().startswith('INSERT')
            if is_insert and skip_inserts:
                continue  # Already seeded — don't add duplicates
            try:
                cursor.execute(statement)
                conn.commit()
            except Error as e:
                err = str(e).lower()
                if "already exists" not in err and "duplicate" not in err:
                    print(f"  Warning: {e}")

        # Always clean up any pre-existing duplicates
        deduplicate_movies()
        return True

    except Exception as e:
        print(f"  ✗ Script Error: {e}")
        return False
    finally:
        if conn.is_connected():
            cursor.close()
            conn.close()
