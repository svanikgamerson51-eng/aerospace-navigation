"""
app.py — the website.
All the maths happens in Python (navigation_math.py).
The web page only sends the angles and shows the answers + the 3D gimbal.

Run on your laptop:   python app.py      then open http://localhost:5000
Online (Render):      gunicorn app:app
"""

import os
import socket

from flask import Flask, jsonify, render_template, request

from navigation_math import solve

app = Flask(__name__)


def _num(data, key, default=0.0, lo=-1e7, hi=1e7):
    """Read a number safely from the request."""
    try:
        value = float(data.get(key, default))
    except (TypeError, ValueError):
        value = default
    if value != value:  # NaN check
        value = default
    return max(lo, min(hi, value))


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/compute", methods=["POST"])
def compute():
    data = request.get_json(silent=True) or {}
    roll = _num(data, "roll", 0, -180, 180)
    pitch = _num(data, "pitch", 0, -90, 90)
    yaw = _num(data, "yaw", 0, -180, 180)
    start = (_num(data, "x0"), _num(data, "y0"), _num(data, "z0"))
    distance = _num(data, "distance", 1000, 0, 1e6)
    return jsonify(solve(roll, pitch, yaw, start=start, distance=distance))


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
