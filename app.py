from flask import Flask, render_template, request, redirect
from datetime import datetime
from db import get_connection

app = Flask(__name__)

@app.route("/")
def index():
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("""
                SELECT id, title, writer, created_at,
                    (SELECT COUNT(*) FROM comments WHERE post_id = posts.id) AS comment_count
                FROM posts
                ORDER BY id DESC
            """)
            posts = cursor.fetchall()
    finally:
        conn.close()
    return render_template("index.html", posts=posts)

@app.route("/write", methods=["GET", "POST"])
def write():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        writer = request.form.get("writer", "").strip()
        content = request.form.get("content", "").strip()

        if not title or not writer or not content:
            return "모든 항목을 입력해주세요", 400

        conn = get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    "INSERT INTO posts (title, writer, content) VALUES (%s, %s, %s)",
                    (title, writer, content)
                )
            conn.commit()
        finally:
            conn.close()
        return redirect("/")
    return render_template("write.html")

@app.route("/post/<int:post_id>")
def post_detail(post_id):
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT id, title, writer, content, created_at FROM posts WHERE id = %s",
                (post_id,)
            )
            post = cursor.fetchone()

            if post is None:
                return "존재하지 않는 글입니다", 404

            cursor.execute(
                "SELECT id, writer, content, created_at FROM comments "
                "WHERE post_id = %s ORDER BY id ASC",
                (post_id,)
            )
            comments = cursor.fetchall()
    finally:
        conn.close()

    return render_template("post.html", post=post, comments=comments)

@app.route("/post/<int:post_id>/comment", methods=["POST"])
def add_comment(post_id):
    writer = request.form.get("writer", "").strip()
    content = request.form.get("content", "").strip()

    if not writer or not content:
        return "작성자와 내용을 입력해주세요", 400

    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                "INSERT INTO comments (post_id, writer, content) VALUES (%s, %s, %s)",
                (post_id, writer, content)
            )
        conn.commit()
    finally:
        conn.close()
    return redirect(f"/post/{post_id}")

@app.route("/post/<int:post_id>/delete", methods=["POST"])
def delete_post(post_id):
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("DELETE FROM posts WHERE id = %s", (post_id,))
        conn.commit()
    finally:
        conn.close()
    return redirect("/")

@app.route("/post/<int:post_id>/edit", methods=["GET", "POST"])
def edit_post(post_id):
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            if request.method == "POST":
                title = request.form.get("title", "").strip()
                writer = request.form.get("writer", "").strip()
                content = request.form.get("content", "").strip()

                if not title or not writer or not content:
                    return "모든 항목을 입력해주세요", 400

                cursor.execute(
                    "UPDATE posts SET title = %s, writer = %s, content = %s WHERE id = %s",
                    (title, writer, content, post_id)
                )
                conn.commit()
                return redirect(f"/post/{post_id}")

            cursor.execute(
                "SELECT id, title, writer, content FROM posts WHERE id = %s",
                (post_id,)
            )
            post = cursor.fetchone()
    finally:
        conn.close()
    if post is None:
        return "존재하지 않는 글입니다", 404
    return render_template("edit.html", post=post)

if __name__ == "__main__":
    app.run(debug=True)