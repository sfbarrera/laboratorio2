from flask import Flask, request, jsonify
import jwt, datetime, os

app = Flask(__name__)
JWT_SECRET = os.getenv("JWT_SECRET", "mi_secreto_compartido")

VALID_USERNAME = "admin"
VALID_PASSWORD = "1234"

@app.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    if data and data.get("username") == VALID_USERNAME and data.get("password") == VALID_PASSWORD:
        token = jwt.encode({
            "user": data["username"],
            "exp": datetime.datetime.utcnow() + datetime.timedelta(minutes=5)
        }, JWT_SECRET, algorithm="HS256")
        return jsonify({"token": token})
    return jsonify({"error": "invalid credentials"}), 401

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=7001)
