from flask import Flask, jsonify, request
import requests, os

app = Flask(__name__)

GATEWAY_URL = os.getenv("GATEWAY_URL", "http://gateway:7001")
SERVICES = ["http://service1:8001/ping", "http://service2:8002/ping", "http://service3:8003/ping"]

jwt_token = None

@app.route("/login", methods=["POST"])
def login():
    global jwt_token
    resp = requests.post(f"{GATEWAY_URL}/login", json={"username": "admin", "password": "1234"})
    if resp.status_code == 200:
        jwt_token = resp.json()["token"]
        return jsonify({"status": "ok", "token": jwt_token})
    return jsonify(resp.json()), resp.status_code

@app.route("/call_services")
def call_services():
    global jwt_token
    mode = request.args.get("mode", "valid")

    if not jwt_token:
        return jsonify({"error": "user not logged in"}), 401

    token_to_send = jwt_token
    if mode == "invalid":
        # manipula el token - cambia un caracter + x al final
        token_to_send = jwt_token[:-1] + "x"

    results = {}
    for url in SERVICES:
        try:
            r = requests.get(url, headers={"Authorization": f"Bearer {token_to_send}"}, timeout=2)
            results[url] = r.json()
        except Exception as e:
            results[url] = {"error": str(e)}

    return jsonify(results)

@app.route("/call_service/<int:service_id>/<mode>")
def call_service(service_id, mode):
    global jwt_token
    if not jwt_token:
        return jsonify({"error": "user not logged in"}), 401

    if service_id < 1 or service_id > len(SERVICES):
        return jsonify({"error": "invalid service id"}), 400

    token_to_send = jwt_token
    if mode == "invalid":
        token_to_send = jwt_token[:-1] + "x"

    url = SERVICES[service_id - 1]
    try:
        r = requests.get(url, headers={"Authorization": f"Bearer {token_to_send}"}, timeout=2)
        return jsonify(r.json())
    except Exception as e:
        return jsonify({"error": str(e)})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=7000)
