"""Database helper for the News Portal app."""

import mysql.connector

DB_CONFIG = {
    "host": "127.0.0.1",
    "port": 3306,
    "user": "root",
    "password": "root",
    "database": "news_portal",
    "charset": "utf8mb4",
}


def get_conn():
    """Return a new MySQL connection."""
    return mysql.connector.connect(**DB_CONFIG)


def init_db():
    """Create all tables if they don't exist."""
    conn = get_conn()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS stories (
            id INT AUTO_INCREMENT PRIMARY KEY,
            title VARCHAR(255) NOT NULL,
            snippet TEXT,
            content LONGTEXT,
            category VARCHAR(100),
            image_url TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            author_id INT DEFAULT NULL
        ) CHARACTER SET utf8mb4
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(80) NOT NULL UNIQUE,
            email VARCHAR(120) NOT NULL UNIQUE,
            password_hash VARCHAR(255) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        ) CHARACTER SET utf8mb4
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS story_likes (
            user_id INT NOT NULL,
            story_id INT NOT NULL,
            PRIMARY KEY (user_id, story_id)
        ) CHARACTER SET utf8mb4
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS story_saves (
            user_id INT NOT NULL,
            story_id INT NOT NULL,
            PRIMARY KEY (user_id, story_id)
        ) CHARACTER SET utf8mb4
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS story_hidden (
            user_id INT NOT NULL,
            story_id INT NOT NULL,
            PRIMARY KEY (user_id, story_id)
        ) CHARACTER SET utf8mb4
    """)

    conn.commit()
    cur.close()
    conn.close()


def populate_db():
    """Populate the database with initial data from init.sql."""
    # Connect without database to allow CREATE DATABASE
    conn = mysql.connector.connect(
        host=DB_CONFIG["host"],
        port=DB_CONFIG["port"],
        user=DB_CONFIG["user"],
        password=DB_CONFIG["password"],
        charset=DB_CONFIG["charset"]
    )
    cur = conn.cursor()

    # Read and execute init.sql
    with open('init.sql', 'r', encoding='utf-8') as f:
        sql = f.read()

    # Split by semicolon to execute multiple statements
    statements = sql.split(';')
    for statement in statements:
        statement = statement.strip()
        if statement:
            cur.execute(statement)

    conn.commit()
    cur.close()
    conn.close()


