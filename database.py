import sqlite3
import json

DB_NAME = "journeyai.db"


def get_connection():
    connection = sqlite3.connect(DB_NAME)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():

    conn = get_connection()

    conn.executescript("""
        CREATE TABLE IF NOT EXISTS customer_analysis (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER NOT NULL,
            session_data TEXT NOT NULL,
            risk_probability REAL,
            risk_level TEXT,
            friction TEXT,
            explanation TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER,
            feedback TEXT,
            sentiment TEXT,
            sentiment_score REAL,
            category TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS recovery (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER,
            friction TEXT,
            priority TEXT,
            action TEXT,
            message TEXT,
            status TEXT DEFAULT 'Pending',
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );
    """)

    conn.commit()
    conn.close()


def save_analysis(customer_id, data, result):

    conn = get_connection()

    cursor = conn.execute("""
        INSERT INTO customer_analysis (
            customer_id,
            session_data,
            risk_probability,
            risk_level,
            friction,
            explanation
        )
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        customer_id,
        json.dumps(data),
        result["risk"]["probability"],
        result["risk"]["risk_level"],
        json.dumps(result["friction"]),
        result["explanation"]
    ))

    analysis_id = cursor.lastrowid

    for item in result["recommendations"]:

        conn.execute("""
            INSERT INTO recovery (
                customer_id,
                friction,
                priority,
                action,
                message,
                status
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            customer_id,
            item["friction"],
            item["priority"],
            item["action"],
            item["message"],
            item["status"]
        ))

    conn.commit()
    conn.close()

    return analysis_id


def save_feedback(customer_id, result):

    conn = get_connection()

    conn.execute("""
        INSERT INTO feedback (
            customer_id,
            feedback,
            sentiment,
            sentiment_score,
            category
        )
        VALUES (?, ?, ?, ?, ?)
    """, (
        customer_id,
        result["feedback"],
        result["sentiment"],
        result["sentiment_score"],
        result["category"]
    ))

    conn.commit()
    conn.close()


def get_analyses():

    conn = get_connection()

    rows = conn.execute("""
        SELECT * FROM customer_analysis
        ORDER BY id DESC
    """).fetchall()

    conn.close()

    return [dict(row) for row in rows]


def get_feedback():

    conn = get_connection()

    rows = conn.execute("""
        SELECT * FROM feedback
        ORDER BY id DESC
    """).fetchall()

    conn.close()

    return [dict(row) for row in rows]


def get_recommendations():

    conn = get_connection()

    rows = conn.execute("""
        SELECT * FROM recovery
        ORDER BY id DESC
    """).fetchall()

    conn.close()

    return [dict(row) for row in rows]


def update_recovery_status(recovery_id, status):

    if status not in ["Pending", "In Progress", "Completed"]:
        raise ValueError("Invalid recovery status")

    conn = get_connection()

    conn.execute("""
        UPDATE recovery
        SET status = ?
        WHERE id = ?
    """, (status, recovery_id))

    conn.commit()
    conn.close()


if __name__ == "__main__":

    init_db()

    print("Database initialized successfully!")
    print("Database: journeyai.db")
    print("Tables created:")
    print("1. customer_analysis")
    print("2. feedback")
    print("3. recovery")