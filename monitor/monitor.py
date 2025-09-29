from flask import Flask, render_template, jsonify
import requests, os

app = Flask(__name__, template_folder="templates")

SERVICES = ["http://service1:8001/stats", "http://service2:8002/stats", "http://service3:8003/stats"]
USER_URL = os.getenv("USER_SERVICE", "http://user:7000")

@app.route("/")
def index():
    stats = {}
    for url in SERVICES:
        try:
            resp = requests.get(url, timeout=2)
            data = resp.json()
            stats[data["service"]] = {"valid": data["valid"], "invalid": data["invalid"]}
        except Exception as e:
            stats[url] = {"error": str(e)}
    return render_template("index.html", stats=stats)

@app.route("/simulate/<mode>")
def simulate(mode):
    # llama al user para disparar requests válidos o inválidos
    try:
        resp = requests.get(f"{USER_URL}/call_services?mode={mode}", timeout=3)
        return jsonify(resp.json())
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    
@app.route("/simulate_service/<int:service_id>/<mode>")
def simulate_service(service_id, mode):
    try:
        resp = requests.get(f"{USER_URL}/call_service/{service_id}/{mode}", timeout=3)
        return jsonify(resp.json())
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/login_user")
def login_user():
    try:
        resp = requests.post(f"{USER_URL}/login")
        return jsonify(resp.json())
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=9000)
