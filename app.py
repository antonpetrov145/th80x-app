import threading, webbrowser

from flask import Flask, jsonify, render_template, request

import keyboard

HOST, PORT = "127.0.0.1", 5080  # localhost only: nobody else on the network can drive the keyboard
app = Flask(__name__)


@app.get("/")
def index():
    return render_template("index.html")


@app.post("/api/clock")
def set_clock():
    # Requiring JSON forces a CORS preflight, so other websites open in the browser can't trigger this.
    if not request.is_json:
        return jsonify(error="Expected JSON"), 415
    try:
        t = keyboard.set_clock()
    except keyboard.KeyboardNotFound as e:
        return jsonify(error=str(e)), 404
    except PermissionError:
        return jsonify(error="No permission to open the keyboard. See README: udev rule."), 403
    except OSError as e:
        return jsonify(error=f"Keyboard refused the command: {e}"), 500
    return jsonify(time=t.isoformat(timespec="seconds"))


if __name__ == "__main__":
    threading.Timer(1, webbrowser.open, [f"http://{HOST}:{PORT}"]).start()
    app.run(HOST, PORT, debug=False)
