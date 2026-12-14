
from flask import Flask, jsonify

app = Flask(__name__)

@app.route("/")
def home():
    return jsonify({
        "message": "PR Evaluation Application",
        "status": "running"
    }), 200

@app.route("/health")
def health():
    return jsonify({
        "status": "healthy"
    }), 200

@app.route("/api/status")
def status():
    return jsonify({
        "application": "PR Evaluation App",
        "status": "success"
    }), 200

    @app.route("/login")
def login():
    return jsonify({
        "message": "Login endpoint working",
        "status": "success"
    }), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

