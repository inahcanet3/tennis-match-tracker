from backend.database import connect

def get_opponents():
    with connect() as conn:
        return conn.execute("SELECT * FROM players ORDER BY name").fetchall()

def add_opponent(name, rating, notes=""):
    name = name.strip()
    if not name:
        raise ValueError("Please enter an opponent name.")
    if not 1 <= int(rating) <= 10:
        raise ValueError("Opponent rating must be from 1 to 10.")
    with connect() as conn:
        conn.execute(
            "INSERT INTO players(name, rating, notes) VALUES(?,?,?)",
            (name, float(rating), notes.strip())
        )

def add_match(played_on, opponent_name, result, score, my_rating, opponent_rating, notes=""):
    opponent_name = opponent_name.strip()
    score = score.strip()
    if not opponent_name or not score:
        raise ValueError("Opponent and score are required.")
    if result not in ("Win", "Loss"):
        raise ValueError("Choose Win or Loss.")
    my_rating, opponent_rating = int(my_rating), int(opponent_rating)
    if not (1 <= my_rating <= 10 and 1 <= opponent_rating <= 10):
        raise ValueError("Ratings must be from 1 to 10.")
    with connect() as conn:
        row = conn.execute("SELECT id FROM players WHERE name=?", (opponent_name,)).fetchone()
        if row:
            opponent_id = row["id"]
            conn.execute("UPDATE players SET rating=? WHERE id=?", (opponent_rating, opponent_id))
        else:
            cur = conn.execute(
                "INSERT INTO players(name, rating) VALUES(?,?)",
                (opponent_name, float(opponent_rating))
            )
            opponent_id = cur.lastrowid
        conn.execute("""
            INSERT INTO matches(played_on, opponent_id, result, score, my_rating, opponent_rating, notes)
            VALUES(?,?,?,?,?,?,?)
        """, (played_on, opponent_id, result, score, my_rating, opponent_rating, notes.strip()))

def get_matches():
    with connect() as conn:
        return conn.execute("""
            SELECT m.*, p.name AS opponent
            FROM matches m JOIN players p ON p.id=m.opponent_id
            ORDER BY m.played_on DESC, m.id DESC
        """).fetchall()

def get_stats():
    with connect() as conn:
        row = conn.execute("""
            SELECT COUNT(*) total,
                   SUM(CASE WHEN result='Win' THEN 1 ELSE 0 END) wins,
                   SUM(CASE WHEN result='Loss' THEN 1 ELSE 0 END) losses,
                   AVG(my_rating) avg_rating
            FROM matches
        """).fetchone()
    total = row["total"] or 0
    wins = row["wins"] or 0
    return {"total": total, "wins": wins, "losses": row["losses"] or 0,
            "win_pct": (wins / total * 100) if total else 0,
            "avg_rating": row["avg_rating"]}

def predict(opponent_name, opponent_rating):
    stats = get_stats()
    opponent_rating = float(opponent_rating)
    # A transparent baseline estimate: overall win rate adjusted by rating difference.
    baseline = stats["win_pct"] if stats["total"] else 50.0
    with connect() as conn:
        own_avg = conn.execute("SELECT AVG(my_rating) FROM matches").fetchone()[0]
    own_avg = float(own_avg) if own_avg is not None else 5.0
    adjustment = (own_avg - opponent_rating) * 5
    estimate = max(5, min(95, baseline + adjustment))
    return round(estimate), stats["total"], own_avg
