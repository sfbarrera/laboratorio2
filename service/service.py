from flask import Flask, request, jsonify, Response
import jwt, os, datetime, csv, io

app = Flask(__name__)

SERVICE_NAME = os.getenv("SERVICE_NAME", "serviceX")
PORT = int(os.getenv("PORT", 8000))
JWT_SECRET = os.getenv("JWT_SECRET", "mi_secreto_compartido")

# contadores y eventos
valid_count = 0
invalid_count = 0
events = []  # lista de dicts con {timestamp, type, token_fragment}

@app.route("/ping")
def ping():
    global valid_count, invalid_count, events
    token = request.headers.get("Authorization", "").replace("Bearer ", "")

    now = datetime.datetime.utcnow().isoformat()
    try:
        decoded = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
        valid_count += 1
        events.append({"timestamp": now, "type": "valid", "token": token})
        print(f"[{SERVICE_NAME}] Token válido recibido de {decoded['user']} a las {now}")
        return jsonify({"service": SERVICE_NAME, "status": "ok", "valid": valid_count, "invalid": invalid_count})
    except Exception as e:
        invalid_count += 1
        events.append({"timestamp": now, "type": "invalid", "token": token, "error": str(e)})
        print(f"[{SERVICE_NAME}] Token inválido recibido a las {now} → {e}")
        return jsonify({"service": SERVICE_NAME, "status": "invalid_token", "valid": valid_count, "invalid": invalid_count}), 401

@app.route("/stats")
def stats():
    return jsonify({"service": SERVICE_NAME, "valid": valid_count, "invalid": invalid_count})

@app.route("/events.csv")
def download_csv():
    # genera csv en memoria
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=["timestamp", "type", "token", "error"])
    writer.writeheader()
    for e in events:
        writer.writerow(e)
    output.seek(0)
    return Response(output.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": f"attachment;filename={SERVICE_NAME}_events.csv"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=PORT)
