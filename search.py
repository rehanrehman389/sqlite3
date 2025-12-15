import sqlite3
import os

DB_NAME = "simple_search.db"


# ---------------------------
# 1. Connect to database
# ---------------------------
def get_connection():
    return sqlite3.connect(DB_NAME)


# ---------------------------
# 2. Create FTS table
# ---------------------------
def create_fts_table():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE VIRTUAL TABLE IF NOT EXISTS notes_fts
        USING fts5(title, content);
    """)

    conn.commit()
    conn.close()


# ---------------------------
# 3. Insert sample data
# ---------------------------
def insert_sample_data():
    conn = get_connection()
    cursor = conn.cursor()

    notes = [
        ("Login issue", "User cannot login after password reset"),
        ("Payment failed", "Card payment failed during checkout"),
        ("Password reset", "Steps to reset your password securely"),
        ("Login timeout", "Login page times out frequently"),
        ("Account locked", "Account gets locked after multiple login attempts"),
    ]

    cursor.executemany(
        "INSERT INTO notes_fts (title, content) VALUES (?, ?)",
        notes
    )

    conn.commit()
    conn.close()


# ---------------------------
# 4. Search function
# ---------------------------
def search(query):
    conn = get_connection()
    cursor = conn.cursor()

    sql = """
        SELECT
            title,
            content,
            bm25(notes_fts) AS score
        FROM notes_fts
        WHERE notes_fts MATCH ?
        ORDER BY score
    """

    cursor.execute(sql, (query,))
    results = cursor.fetchall()

    conn.close()
    return results


# ---------------------------
# 5. Search with highlight
# ---------------------------
def search_with_highlight(query):
    conn = get_connection()
    cursor = conn.cursor()

    sql = """
        SELECT
            highlight(notes_fts, 0, '[', ']') AS title,
            highlight(notes_fts, 1, '[', ']') AS content
        FROM notes_fts
        WHERE notes_fts MATCH ?
    """

    cursor.execute(sql, (query,))
    results = cursor.fetchall()

    conn.close()
    return results


# ---------------------------
# 6. Reset database (optional)
# ---------------------------
def reset_database():
    if os.path.exists(DB_NAME):
        os.remove(DB_NAME)


# ---------------------------
# 7. Run demo
# ---------------------------
def main():
    reset_database()
    create_fts_table()
    insert_sample_data()

    print("\n--- Search: 'login' ---")
    for row in search("login"):
        print(row)

    print("\n--- Search with highlight: 'login' ---")
    for row in search_with_highlight("login"):
        print(row)

    print("\n--- Prefix search: 'log*' ---")
    for row in search("password*"):
        print(row)


if __name__ == "__main__":
    main()
