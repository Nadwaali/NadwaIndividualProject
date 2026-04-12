from flask import Flask, jsonify, request, session
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
import requests
import sqlite3

app = Flask(__name__)
app.secret_key = "7b53253ef787a7bbe67a91d27556671"
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

CORS(app, supports_credentials=True)

TWFY_API_KEY = "ECA8kKCuPjahBucokVDZHbKY"
DATABASE = "users.db"


def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            points INTEGER NOT NULL DEFAULT 0
        )
    """)

    # Add points column if database already existed before
    columns = [row["name"] for row in conn.execute("PRAGMA table_info(users)").fetchall()]
    if "points" not in columns:
        conn.execute("ALTER TABLE users ADD COLUMN points INTEGER NOT NULL DEFAULT 0")

    conn.commit()
    conn.close()




init_db()


@app.route("/hello")
def hello():
    return "Hello, Flask is working!"


@app.route("/lookup")
def lookup():
    postcode = request.args.get("postcode", "").strip()

    if not postcode:
        return jsonify({"error": "Please provide a postcode"}), 400

    url = f"https://api.postcodes.io/postcodes/{postcode}"
    response = requests.get(url, timeout=10)

    if response.status_code != 200:
        return jsonify({"error": "Postcode lookup failed"}), 500

    data = response.json()

    if not data.get("result"):
        return jsonify({"error": "Invalid postcode"}), 404

    return jsonify({
        "postcode": data["result"]["postcode"],
        "constituency": data["result"]["parliamentary_constituency"],
        "region": data["result"]["region"]
    })


@app.route("/mp")
def mp_lookup():
    postcode = request.args.get("postcode", "").strip()

    if not postcode:
        return jsonify({"error": "Please provide a postcode"}), 400

    postcode_url = f"https://api.postcodes.io/postcodes/{postcode}"
    postcode_response = requests.get(postcode_url, timeout=10)

    if postcode_response.status_code != 200:
        return jsonify({"error": "Postcode lookup failed"}), 500

    postcode_data = postcode_response.json()

    if not postcode_data.get("result"):
        return jsonify({"error": "Invalid postcode"}), 404

    constituency = postcode_data["result"]["parliamentary_constituency"]

    twfy_url = "https://www.theyworkforyou.com/api/getMP"
    twfy_params = {
        "key": TWFY_API_KEY,
        "constituency": constituency,
        "output": "js"
    }

    twfy_response = requests.get(twfy_url, params=twfy_params, timeout=10)
    print("Constituency:", constituency)
    print("TWFY status:", twfy_response.status_code)
    print("TWFY text:", twfy_response.text)

    if twfy_response.status_code != 200:
        return jsonify({
            "error": "TheyWorkForYou API request failed",
            "details": twfy_response.text
        }), 502

    mp_data = twfy_response.json()

    if not mp_data:
        return jsonify({"error": "No MP found for this constituency"}), 404

    party = mp_data.get("party")

    party_info = {
        "Labour": "Labour generally focuses on public services, social equality, and workers' rights.",
        "Conservative": "The Conservative Party often prioritises economic growth, lower taxes, and individual responsibility.",
        "Liberal Democrat": "The Liberal Democrats focus on civil liberties, education, and environmental policies.",
        "Green": "The Green Party emphasises environmental protection, sustainability, and social justice."
    }

    return jsonify({
        "postcode": postcode_data["result"]["postcode"],
        "constituency": constituency,
        "region": postcode_data["result"]["region"],
        "mp_name": mp_data.get("full_name"),
        "party": party,
        "party_info": party_info.get(party, "No additional information available."),
        "person_id": mp_data.get("person_id"),
        "member_id": mp_data.get("member_id")
    })


@app.route("/register", methods=["POST"])
def register():
    data = request.get_json()

    username = data.get("username", "").strip()
    password = data.get("password", "").strip()

    if not username or not password:
        return jsonify({"error": "Username and password are required."}), 400

    if len(username) < 3:
        return jsonify({"error": "Username must be at least 3 characters."}), 400

    if len(password) < 6:
        return jsonify({"error": "Password must be at least 6 characters."}), 400

    password_hash = generate_password_hash(password)

    try:
        conn = get_db_connection()
        conn.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            (username, password_hash)
        )
        conn.commit()
        conn.close()
        return jsonify({"message": "Account created successfully."}), 201
    except sqlite3.IntegrityError:
        return jsonify({"error": "Username already exists."}), 409


@app.route("/login", methods=["POST"])
def login():
    data = request.get_json()

    username = data.get("username", "").strip()
    password = data.get("password", "").strip()

    if not username or not password:
        return jsonify({"error": "Username and password are required."}), 400

    conn = get_db_connection()
    user = conn.execute(
        "SELECT * FROM users WHERE username = ?",
        (username,)
    ).fetchone()
    conn.close()

    if user is None:
        return jsonify({"error": "Invalid username or password."}), 401

    if not check_password_hash(user["password_hash"], password):
        return jsonify({"error": "Invalid username or password."}), 401

    session["user_id"] = user["id"]
    session["username"] = user["username"]

    return jsonify({
        "message": "Login successful.",
        "username": user["username"]
    })


@app.route("/me")
def me():
    if "user_id" not in session:
        return jsonify({"logged_in": False}), 200

    return jsonify({
        "logged_in": True,
        "username": session.get("username")
    })


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return jsonify({"message": "Logged out successfully."})


@app.route("/learn/parliament")
def learn_parliament():
    return jsonify({
        "title": "How Parliament Works",
        "intro": "Parliament is the main law-making body in the UK. It debates issues, examines the government, and passes laws.",
        "sections": [
            {
                "heading": "House of Commons",
                "text": "The House of Commons is made up of elected MPs who debate and vote on laws."
            },
            {
                "heading": "Members of Parliament",
                "text": "Each MP represents a constituency and speaks on behalf of local people."
            },
            {
                "heading": "Voting and Decisions",
                "text": "MPs vote on bills, amendments, and important national decisions."
            }
        ],
        "chart": {
            "title": "What Parliament Does",
            "labels": ["Debating laws", "Representing people", "Scrutinising government"],
            "data": [40, 35, 25]
        }
    })

@app.route("/learn/voting")
def learn_voting():
    return jsonify({
        "title": "Voting and Why It Matters",
        "points": [
            "Voting helps shape who represents you.",
            "MPs vote on laws and national issues.",
            "Your vote contributes to democratic decisions.",
            "Political awareness improves decision-making."
        ],
        "chart": {
            "title": "Why Voting Matters",
            "labels": [
                "Choose representatives",
                "Influence laws",
                "Hold government accountable"
            ],
            "data": [40, 35, 25]
        }
    })

@app.route("/points")
def get_points():
    if "user_id" not in session:
        return jsonify({"error": "Not logged in"}), 401

    conn = get_db_connection()
    user = conn.execute(
        "SELECT username, points FROM users WHERE id = ?",
        (session["user_id"],)
    ).fetchone()
    conn.close()

    return jsonify({
        "username": user["username"],
        "points": user["points"]
    })


@app.route("/award-points", methods=["POST"])
def award_points():
    if "user_id" not in session:
        return jsonify({"error": "Not logged in"}), 401

    data = request.get_json()
    amount = int(data.get("amount", 0))

    if amount <= 0:
        return jsonify({"error": "Invalid points amount"}), 400

    conn = get_db_connection()
    conn.execute(
        "UPDATE users SET points = points + ? WHERE id = ?",
        (amount, session["user_id"])
    )
    conn.commit()

    user = conn.execute(
        "SELECT points FROM users WHERE id = ?",
        (session["user_id"],)
    ).fetchone()
    conn.close()

    return jsonify({
        "message": f"{amount} points added",
        "points": user["points"]
    })

if __name__ == "__main__":
    app.run(debug=True, port=5050)