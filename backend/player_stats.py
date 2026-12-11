from backend.database import connect

SEASON = "2025-26"

SOURCE = "https://pacifictigers.com/sports/womens-tennis/stats/2025-26"

PLAYER_STATS = [
    ("Kaylie Cao", 1, 3, 1, 1),
    ("Nahreen Cheam", 5, 8, 2, 3),
    ("Leyanne Hirota", 2, 11, 10, 8),
    ("Maggie Hoe", 1, 7, 5, 8),
    ("Eden Kanon", 1, 0, 0, 1),
    ("Pauline Lerminiaux", 0, 2, 1, 3),
    ("Milena Maiorova", 6, 5, 5, 8),
    ("Indiya McLeod", 11, 4, 8, 8),
    ("Shukan Parikh", 2, 0, 1, 1),
    ("Rayna Sugai", 5, 12, 4, 12),
    ("Cindy Ung", 5, 7, 5, 8),
]


def initialize_player_stats():
    with connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS season_player_stats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                season TEXT NOT NULL,
                player_name TEXT NOT NULL,
                singles_wins INTEGER NOT NULL,
                singles_losses INTEGER NOT NULL,
                doubles_wins INTEGER NOT NULL,
                doubles_losses INTEGER NOT NULL,
                source TEXT,
                UNIQUE(season, player_name)
            )
        """)

        for player in PLAYER_STATS:
            name, sw, sl, dw, dl = player
            conn.execute("""
                INSERT INTO season_player_stats (
                    season, player_name,
                    singles_wins, singles_losses,
                    doubles_wins, doubles_losses, source
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(season, player_name) DO UPDATE SET
                    singles_wins = excluded.singles_wins,
                    singles_losses = excluded.singles_losses,
                    doubles_wins = excluded.doubles_wins,
                    doubles_losses = excluded.doubles_losses,
                    source = excluded.source
            """, (SEASON, name, sw, sl, dw, dl, SOURCE))


def get_player_stats():
    with connect() as conn:
        return conn.execute("""
            SELECT * FROM season_player_stats
            WHERE season = ?
            ORDER BY player_name
        """, (SEASON,)).fetchall()
