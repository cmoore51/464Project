"""
Flask News Website
==================

Run:
    python app.py

Then open:
    http://127.0.0.1:5000
"""

from flask import Flask, jsonify, render_template, request

from db import get_conn

app = Flask(__name__)


def fetch_stories(limit=20, category=None):
    """Fetch recent stories, optionally filtered by category."""
    conn = get_conn()
    cur = conn.cursor(dictionary=True)

    sql = """
        SELECT id, title, snippet, content, category, image_url, created_at
        FROM stories
    """
    params = []
    if category:
        sql += " WHERE category = %s"
        params.append(category)
    sql += " ORDER BY created_at DESC LIMIT %s"
    params.append(limit)

    cur.execute(sql, tuple(params))
    stories = cur.fetchall()

    cur.close()
    conn.close()
    return stories


def fetch_story(story_id):
    """Fetch a single story by id."""
    conn = get_conn()
    cur = conn.cursor(dictionary=True)
    cur.execute(
        """
        SELECT id, title, snippet, content, category, image_url, created_at
        FROM stories
        WHERE id = %s
        """,
        (story_id,),
    )
    story = cur.fetchone()
    cur.close()
    conn.close()
    return story


def fetch_categories():
    """Fetch categories used by stories."""
    conn = get_conn()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT DISTINCT category FROM stories ORDER BY category")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return [r["category"] for r in rows if r.get("category")]

def insert_story(title, snippet, content, category, image_url):
    """Insert a new story into the database."""
    conn = get_conn()
    cur = conn.cursor()

    cur.execute(
        """
        INSERT INTO stories (title, snippet, content, category, image_url)
        VALUES (%s, %s, %s, %s, %s)
        """,
        (title, snippet, content, category, image_url),
    )

    conn.commit()
    cur.close()
    conn.close()


@app.get("/")
def page_home():
    """Homepage showing featured stories."""
    stories = fetch_stories(limit=6)
    categories = fetch_categories()
    return render_template("index.html", stories=stories, categories=categories, active_category=None)


@app.get("/news")
def page_news():
    """Main news page showing stories with optional category filter."""
    category = request.args.get("category")
    stories = fetch_stories(limit=50, category=category)
    categories = fetch_categories()
    return render_template("news.html", stories=stories, categories=categories, active_category=category)


@app.get("/story/<int:story_id>")
def page_story(story_id):
    """Individual news article page."""
    story = fetch_story(story_id)
    if not story:
        return "Story not found", 404
    return render_template("story.html", story=story)


@app.get("/api/stories")
def api_stories():
    """Return stories as JSON."""
    category = request.args.get("category")
    stories = fetch_stories(limit=50, category=category)
    return jsonify({"stories": stories})


@app.get("/api/stories/<int:story_id>")
def api_story_detail(story_id):
    """Return one story as JSON."""
    story = fetch_story(story_id)
    if not story:
        return jsonify({"error": "Story not found"}), 404
    return jsonify(story)

@app.post("/api/stories")
def api_create_story():
    """Create a new story."""
    # debug print
    print("POST /api/stories called")
    data = request.json

    title = data.get("title")
    snippet = data.get("snippet")
    content = data.get("content")
    category = data.get("category")
    image_url = data.get("image_url")

    if not title or not content:
        return jsonify({"error": "Missing required fields"}), 400

    insert_story(title, snippet, content, category, image_url)

    return jsonify({"message": "Story created"})


if __name__ == "__main__":
    app.run(debug=True, port=5000)
