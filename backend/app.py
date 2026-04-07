from flask import Flask, send_file, request
from flask_socketio import SocketIO, send, join_room, emit
import sqlite3
import datetime

app = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins="*")

# ---------------- DATABASE SETUP ---------------- #

def init_db():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS messages(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        room TEXT,
        username TEXT,
        message TEXT,
        time TEXT
    )
    """)

    conn.commit()
    conn.close()

init_db()

# ---------------- SERVE CHAT PAGE ---------------- #

@app.route("/")
def home():
    return send_file("chat.html")

# ---------------- JOIN ROOM ---------------- #

@socketio.on("join")
def handle_join(data):

    username = data["username"]
    room = data["room"]

    join_room(room)

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT username, message, time FROM messages WHERE room=?",
        (room,)
    )

    rows = cursor.fetchall()

    for row in rows:
        emit("message", f"{row[0]} ({row[2]}): {row[1]}", to=request.sid)

    conn.close()

    emit("message", f"{username} joined {room}", to=room)

# ---------------- HANDLE MESSAGE ---------------- #

@socketio.on("message")
def handle_message(data):

    username = data["username"]
    room = data["room"]
    msg = data["message"]

    now = datetime.datetime.now().strftime("%H:%M")

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO messages (room, username, message, time) VALUES (?, ?, ?, ?)",
        (room, username, msg, now)
    )

    conn.commit()
    conn.close()

    emit("message", f"{username} ({now}): {msg}", to=room)

# ---------------- START SERVER ---------------- #

if __name__ == "__main__":
    socketio.run(app, debug=True)