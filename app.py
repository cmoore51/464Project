"""
Flask News Website
==================

Run:
    python app.py

Then open:
    http://127.0.0.1:5000
"""

from flask import (
    Flask, jsonify, redirect, render_template,
    request, session, url_for, flash
)
from werkzeug.security import generate_password_hash, check_password_hash
import functools

from db import get_conn, init_db, populate_db

app = Flask(__name__)
app.secret_key = "change-me-in-production"  # TODO: use env var in production


# ---------------------------------------------------------------------------
# Auth helpers
# ---------------------------------------------------------------------------

def login_required(f):
    @functools.wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to continue.", "info")
            return redirect(url_for("page_login"))
        return f(*args, **kwargs)
    return decorated


def current_user():
    """Return basic user dict from session, or None."""
    if "user_id" in session:
        return {"id": session["user_id"], "username": session["username"]}
    return None


# ---------------------------------------------------------------------------
# Story DB helpers
# ---------------------------------------------------------------------------

def fetch_stories(limit=20, category=None, search=None, user_id=None, exclude_hidden=True):
    conn = get_conn()
    cur = conn.cursor(dictionary=True)

    sql = """
        SELECT s.id, s.title, s.snippet, s.content, s.category,
               s.image_url, s.created_at, s.author_id,
               u.username AS author_name,
               COUNT(DISTINCT l.user_id) AS like_count,
               COUNT(DISTINCT sv.user_id) AS save_count
        FROM stories s
        LEFT JOIN users u ON u.id = s.author_id
        LEFT JOIN story_likes l ON l.story_id = s.id
        LEFT JOIN story_saves sv ON sv.story_id = s.id
    """
    conditions = []
    params = []

    if exclude_hidden and user_id:
        sql += " LEFT JOIN story_hidden h ON h.story_id = s.id AND h.user_id = %s"
        params.append(user_id)
        conditions.append("h.story_id IS NULL")

    if category:
        conditions.append("s.category = %s")
        params.append(category)

    if search:
        conditions.append("(s.title LIKE %s OR s.snippet LIKE %s OR s.content LIKE %s)")
        like = f"%{search}%"
        params += [like, like, like]

    if conditions:
        sql += " WHERE " + " AND ".join(conditions)

    sql += " GROUP BY s.id ORDER BY s.created_at DESC LIMIT %s"
    params.append(limit)

    cur.execute(sql, tuple(params))
    stories = cur.fetchall()
    cur.close()
    conn.close()
    return stories


def fetch_story(story_id):
    conn = get_conn()
    cur = conn.cursor(dictionary=True)
    cur.execute("""
        SELECT s.id, s.title, s.snippet, s.content, s.category,
               s.image_url, s.created_at, s.author_id,
               u.username AS author_name,
               COUNT(DISTINCT l.user_id) AS like_count,
               COUNT(DISTINCT sv.user_id) AS save_count
        FROM stories s
        LEFT JOIN users u ON u.id = s.author_id
        LEFT JOIN story_likes l ON l.story_id = s.id
        LEFT JOIN story_saves sv ON sv.story_id = s.id
        WHERE s.id = %s
        GROUP BY s.id
    """, (story_id,))
    story = cur.fetchone()
    cur.close()
    conn.close()
    return story


def fetch_categories():
    conn = get_conn()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT DISTINCT category FROM stories ORDER BY category")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return [r["category"] for r in rows if r.get("category")]


def insert_story(title, snippet, content, category, image_url, author_id=None):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO stories (title, snippet, content, category, image_url, author_id)
        VALUES (%s, %s, %s, %s, %s, %s)
    """, (title, snippet, content, category, image_url, author_id))
    new_id = cur.lastrowid
    conn.commit()
    cur.close()
    conn.close()
    return new_id


def update_story(story_id, title, snippet, content, category, image_url, requestor_id):
    conn = get_conn()
    cur = conn.cursor()
    # Only allow author or admin (future) to edit
    cur.execute("""
        UPDATE stories
        SET title=%s, snippet=%s, content=%s, category=%s, image_url=%s
        WHERE id=%s AND (author_id=%s OR author_id IS NULL)
    """, (title, snippet, content, category, image_url, story_id, requestor_id))
    affected = cur.rowcount
    conn.commit()
    cur.close()
    conn.close()
    return affected > 0


def delete_story(story_id, requestor_id):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        "DELETE FROM stories WHERE id=%s AND (author_id=%s OR author_id IS NULL)",
        (story_id, requestor_id)
    )
    affected = cur.rowcount
    conn.commit()
    cur.close()
    conn.close()
    return affected > 0


def user_story_states(user_id, story_ids):
    """Return dicts of liked/saved/hidden story ids for a user."""
    if not user_id or not story_ids:
        return set(), set(), set()
    conn = get_conn()
    cur = conn.cursor()
    ids_placeholder = ",".join(["%s"] * len(story_ids))
    cur.execute(f"SELECT story_id FROM story_likes WHERE user_id=%s AND story_id IN ({ids_placeholder})",
                [user_id] + list(story_ids))
    liked = {r[0] for r in cur.fetchall()}
    cur.execute(f"SELECT story_id FROM story_saves WHERE user_id=%s AND story_id IN ({ids_placeholder})",
                [user_id] + list(story_ids))
    saved = {r[0] for r in cur.fetchall()}
    cur.execute(f"SELECT story_id FROM story_hidden WHERE user_id=%s AND story_id IN ({ids_placeholder})",
                [user_id] + list(story_ids))
    hidden = {r[0] for r in cur.fetchall()}
    cur.close()
    conn.close()
    return liked, saved, hidden


# ---------------------------------------------------------------------------
# User DB helpers
# ---------------------------------------------------------------------------

def find_user_by_username(username):
    conn = get_conn()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM users WHERE username=%s", (username,))
    user = cur.fetchone()
    cur.close()
    conn.close()
    return user


def create_user(username, email, password):
    conn = get_conn()
    cur = conn.cursor()
    pw_hash = generate_password_hash(password)
    cur.execute(
        "INSERT INTO users (username, email, password_hash) VALUES (%s, %s, %s)",
        (username, email, pw_hash)
    )
    conn.commit()
    cur.close()
    conn.close()


# ---------------------------------------------------------------------------
# Page routes
# ---------------------------------------------------------------------------

@app.get("/")
def page_home():
    user = current_user()
    uid = user["id"] if user else None
    stories = fetch_stories(limit=6, user_id=uid)
    categories = fetch_categories()
    story_ids = [s["id"] for s in stories]
    liked, saved, hidden = user_story_states(uid, story_ids)
    return render_template("index.html", stories=stories, categories=categories,
                           active_category=None, user=user,
                           liked=liked, saved=saved)


@app.get("/news")
def page_news():
    user = current_user()
    uid = user["id"] if user else None
    category = request.args.get("category")
    search = request.args.get("q")
    stories = fetch_stories(limit=50, category=category, search=search, user_id=uid)
    categories = fetch_categories()
    story_ids = [s["id"] for s in stories]
    liked, saved, hidden = user_story_states(uid, story_ids)
    return render_template("news.html", stories=stories, categories=categories,
                           active_category=category, search=search, user=user,
                           liked=liked, saved=saved)


@app.get("/story/<int:story_id>")
def page_story(story_id):
    user = current_user()
    uid = user["id"] if user else None
    story = fetch_story(story_id)
    if not story:
        return "Story not found", 404
    liked, saved, _ = user_story_states(uid, [story_id])
    return render_template("story.html", story=story, user=user,
                           liked=(story_id in liked), saved=(story_id in saved))


@app.get("/manage")
@login_required
def page_manage():
    user = current_user()
    conn = get_conn()
    cur = conn.cursor(dictionary=True)
    cur.execute("""
        SELECT id, title, category, created_at
        FROM stories
        WHERE author_id = %s
        ORDER BY created_at DESC
    """, (user["id"],))
    my_stories = cur.fetchall()
    cur.close()
    conn.close()
    return render_template("manage.html", stories=my_stories, user=user)


@app.get("/manage/edit/<int:story_id>")
@login_required
def page_edit_story(story_id):
    user = current_user()
    story = fetch_story(story_id)
    if not story:
        flash("Story not found.", "error")
        return redirect(url_for("page_manage"))
    if story["author_id"] != user["id"]:
        flash("You can only edit your own stories.", "error")
        return redirect(url_for("page_manage"))
    return render_template("edit_story.html", story=story, user=user)


@app.post("/manage/edit/<int:story_id>")
@login_required
def post_edit_story(story_id):
    user = current_user()
    title = request.form.get("title", "").strip()
    snippet = request.form.get("snippet", "").strip()
    content = request.form.get("content", "").strip()
    category = request.form.get("category", "").strip()
    image_url = request.form.get("image_url", "").strip()

    if not title or not content:
        flash("Title and content are required.", "error")
        return redirect(url_for("page_edit_story", story_id=story_id))

    ok = update_story(story_id, title, snippet, content, category, image_url, user["id"])
    if ok:
        flash("Story updated successfully.", "success")
    else:
        flash("Could not update story.", "error")
    return redirect(url_for("page_manage"))


@app.get("/upload")
@login_required
def page_upload():
    user = current_user()
    return render_template("upload.html", user=user)


@app.post("/upload")
@login_required
def post_upload():
    user = current_user()
    title = request.form.get("title", "").strip()
    snippet = request.form.get("snippet", "").strip()
    content = request.form.get("content", "").strip()
    category = request.form.get("category", "").strip()
    image_url = request.form.get("image_url", "").strip()

    if not title or not content:
        flash("Title and content are required.", "error")
        return redirect(url_for("page_upload"))

    new_id = insert_story(title, snippet, content, category, image_url, author_id=user["id"])
    flash("Story published!", "success")
    return redirect(url_for("page_story", story_id=new_id))


@app.get("/saved")
@login_required
def page_saved():
    user = current_user()
    conn = get_conn()
    cur = conn.cursor(dictionary=True)
    cur.execute("""
        SELECT s.id, s.title, s.snippet, s.category, s.image_url, s.created_at
        FROM stories s
        INNER JOIN story_saves sv ON sv.story_id = s.id
        WHERE sv.user_id = %s
        ORDER BY s.created_at DESC
    """, (user["id"],))
    stories = cur.fetchall()
    cur.close()
    conn.close()
    story_ids = [s["id"] for s in stories]
    liked, saved, _ = user_story_states(user["id"], story_ids)
    return render_template("saved.html", stories=stories, user=user,
                           liked=liked, saved=saved)


# ---------------------------------------------------------------------------
# Auth routes
# ---------------------------------------------------------------------------

@app.get("/login")
def page_login():
    if current_user():
        return redirect(url_for("page_home"))
    return render_template("login.html", user=None)


@app.post("/login")
def post_login():
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")
    user = find_user_by_username(username)
    if user and check_password_hash(user["password_hash"], password):
        session["user_id"] = user["id"]
        session["username"] = user["username"]
        flash(f"Welcome back, {user['username']}!", "success")
        return redirect(request.args.get("next") or url_for("page_home"))
    flash("Invalid username or password.", "error")
    return redirect(url_for("page_login"))


@app.get("/register")
def page_register():
    if current_user():
        return redirect(url_for("page_home"))
    return render_template("register.html", user=None)


@app.post("/register")
def post_register():
    username = request.form.get("username", "").strip()
    email = request.form.get("email", "").strip()
    password = request.form.get("password", "")
    confirm = request.form.get("confirm", "")

    if not username or not email or not password:
        flash("All fields are required.", "error")
        return redirect(url_for("page_register"))
    if password != confirm:
        flash("Passwords do not match.", "error")
        return redirect(url_for("page_register"))

    try:
        create_user(username, email, password)
    except Exception:
        flash("Username or email already taken.", "error")
        return redirect(url_for("page_register"))

    flash("Account created! Please log in.", "success")
    return redirect(url_for("page_login"))


@app.get("/logout")
def page_logout():
    session.clear()
    flash("You've been logged out.", "info")
    return redirect(url_for("page_home"))


# ---------------------------------------------------------------------------
# API routes
# ---------------------------------------------------------------------------

@app.get("/api/stories")
def api_stories():
    user = current_user()
    uid = user["id"] if user else None
    category = request.args.get("category")
    search = request.args.get("q")
    stories = fetch_stories(limit=50, category=category, search=search, user_id=uid)
    # Serialize datetimes
    for s in stories:
        if s.get("created_at"):
            s["created_at"] = s["created_at"].isoformat()
    return jsonify({"stories": stories})


@app.get("/api/stories/<int:story_id>")
def api_story_detail(story_id):
    story = fetch_story(story_id)
    if not story:
        return jsonify({"error": "Story not found"}), 404
    if story.get("created_at"):
        story["created_at"] = story["created_at"].isoformat()
    return jsonify(story)


@app.post("/api/stories")
def api_create_story():
    data = request.json
    title = data.get("title")
    snippet = data.get("snippet")
    content = data.get("content")
    category = data.get("category")
    image_url = data.get("image_url")
    user = current_user()

    if not title or not content:
        return jsonify({"error": "Missing required fields"}), 400

    new_id = insert_story(title, snippet, content, category, image_url,
                          author_id=user["id"] if user else None)
    return jsonify({"message": "Story created", "id": new_id})


@app.delete("/api/stories/<int:story_id>")
@login_required
def api_delete_story(story_id):
    user = current_user()
    ok = delete_story(story_id, user["id"])
    if ok:
        return jsonify({"message": "Deleted"})
    return jsonify({"error": "Not found or not authorized"}), 403


@app.post("/api/stories/<int:story_id>/like")
@login_required
def api_like_story(story_id):
    user = current_user()
    conn = get_conn()
    cur = conn.cursor()
    # Toggle
    cur.execute("SELECT 1 FROM story_likes WHERE user_id=%s AND story_id=%s",
                (user["id"], story_id))
    exists = cur.fetchone()
    if exists:
        cur.execute("DELETE FROM story_likes WHERE user_id=%s AND story_id=%s",
                    (user["id"], story_id))
        liked = False
    else:
        cur.execute("INSERT INTO story_likes (user_id, story_id) VALUES (%s, %s)",
                    (user["id"], story_id))
        liked = True
    conn.commit()
    cur.execute("SELECT COUNT(*) FROM story_likes WHERE story_id=%s", (story_id,))
    count = cur.fetchone()[0]
    cur.close()
    conn.close()
    return jsonify({"liked": liked, "count": count})


@app.post("/api/stories/<int:story_id>/save")
@login_required
def api_save_story(story_id):
    user = current_user()
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT 1 FROM story_saves WHERE user_id=%s AND story_id=%s",
                (user["id"], story_id))
    exists = cur.fetchone()
    if exists:
        cur.execute("DELETE FROM story_saves WHERE user_id=%s AND story_id=%s",
                    (user["id"], story_id))
        saved = False
    else:
        cur.execute("INSERT INTO story_saves (user_id, story_id) VALUES (%s, %s)",
                    (user["id"], story_id))
        saved = True
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({"saved": saved})


@app.post("/api/stories/<int:story_id>/hide")
@login_required
def api_hide_story(story_id):
    user = current_user()
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT 1 FROM story_hidden WHERE user_id=%s AND story_id=%s",
                (user["id"], story_id))
    exists = cur.fetchone()
    if exists:
        cur.execute("DELETE FROM story_hidden WHERE user_id=%s AND story_id=%s",
                    (user["id"], story_id))
        hidden = False
    else:
        cur.execute("INSERT INTO story_hidden (user_id, story_id) VALUES (%s, %s)",
                    (user["id"], story_id))
        hidden = True
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({"hidden": hidden})


# ---------------------------------------------------------------------------

if __name__ == "__main__":
    populate_db()
    app.run(debug=True, port=5000)