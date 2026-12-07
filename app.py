"""
app.py — the website.
All the maths happens in Python (navigation_math.py).
The web page only sends the angles and shows the answers + the 3D gimbal.
Likes and reviews are saved by storage.py.

Run on your laptop:   python app.py      then open http://localhost:5000
Online (Render):      gunicorn app:app
"""

import hmac
import os
import socket

from flask import Flask, abort, jsonify, render_template, request

import storage
from navigation_math import solve, trajectory, worked_example

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 64 * 1024     # requests are tiny; block huge ones

try:
    storage.init()
    STORAGE_OK = True
except Exception as e:                          # site still works without likes/reviews
    print("Storage not available:", e)
    STORAGE_OK = False

EXAMPLE = worked_example(-15, 10, -30)


def _num(data, key, default=0.0, lo=-1e7, hi=1e7):
    """Read a number safely from the request."""
    try:
        value = float(data.get(key, default))
    except (TypeError, ValueError):
        value = default
    if value != value:  # NaN check
        value = default
    return max(lo, min(hi, value))


def _text(data, key, limit):
    value = data.get(key, "")
    if not isinstance(value, str):
        return ""
    return value.strip()[:limit]


@app.route("/")
def home():
    return render_template("index.html", ex=EXAMPLE)


@app.route("/api/compute", methods=["POST"])
def compute():
    data = request.get_json(silent=True) or {}
    roll = _num(data, "roll", 0, -180, 180)
    pitch = _num(data, "pitch", 0, -90, 90)
    yaw = _num(data, "yaw", 0, -180, 180)
    start = (_num(data, "x0"), _num(data, "y0"), _num(data, "z0"))
    distance = _num(data, "distance", 1000, 0, 1e6)
    return jsonify(solve(roll, pitch, yaw, start=start, distance=distance))


@app.route("/api/trajectory", methods=["POST"])
def flight_path():
    data = request.get_json(silent=True) or {}
    start = (_num(data, "x0"), _num(data, "y0"), _num(data, "z0"))
    legs = []
    for leg in (data.get("legs") or [])[:50]:          # at most 50 legs
        if not isinstance(leg, dict):
            continue
        legs.append({
            "roll": _num(leg, "roll", 0, -180, 180),
            "pitch": _num(leg, "pitch", 0, -90, 90),
            "yaw": _num(leg, "yaw", 0, -180, 180),
            "distance": _num(leg, "distance", 1000, 0, 1e6),
        })
    return jsonify(trajectory(legs, start))


# ---------------------------------------------------------------
# Likes and reviews (footer)
# ---------------------------------------------------------------
@app.route("/api/stats")
def get_stats():
    if not STORAGE_OK:
        return jsonify({"error": "unavailable"}), 503
    try:
        return jsonify(storage.stats())
    except Exception:
        return jsonify({"error": "unavailable"}), 503


@app.route("/api/like", methods=["POST"])
def like():
    if not STORAGE_OK:
        return jsonify({"error": "unavailable"}), 503
    try:
        return jsonify(storage.add_like())
    except Exception:
        return jsonify({"error": "unavailable"}), 503


@app.route("/api/review", methods=["POST"])
def review():
    if not STORAGE_OK:
        return jsonify({"error": "unavailable"}), 503
    data = request.get_json(silent=True) or {}
    if _text(data, "website", 200):                    # hidden field: only robots fill it
        return jsonify({"ok": True})
    try:
        rating = int(data.get("rating", 0))
    except (TypeError, ValueError):
        rating = 0
    if not 1 <= rating <= 5:
        return jsonify({"error": "Please choose 1 to 5 stars."}), 400
    name = _text(data, "name", 60)
    suggestion = _text(data, "suggestion", 1000)
    experience = _text(data, "experience", 1000)
    try:
        return jsonify(storage.add_review(name, rating, suggestion, experience))
    except Exception:
        return jsonify({"error": "unavailable"}), 503


@app.route("/reviews")
def read_reviews():
    """Private page for the team: /reviews?key=YOUR_ADMIN_KEY"""
    admin_key = os.environ.get("ADMIN_KEY", "")
    given = request.args.get("key", "")
    if not admin_key or not hmac.compare_digest(given, admin_key) or not STORAGE_OK:
        abort(404)
    return render_template("reviews.html", reviews=storage.list_reviews(), stats=storage.stats())


def _local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except OSError:
        return "127.0.0.1"


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print("\n  Open on this laptop:      http://localhost:%d" % port)
    print("  Phones on the same Wi-Fi: http://%s:%d\n" % (_local_ip(), port))
    app.run(host="0.0.0.0", port=port, debug=False)
