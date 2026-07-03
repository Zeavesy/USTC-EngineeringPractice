"""Flask 主入口"""

import os
from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename

from config import (
    DATABASE,
    UPLOAD_FOLDER,
    ALLOWED_EXTENSIONS,
    SUPPORTED_FRUITS,
    DEFAULT_THRESHOLD,
)
from db import init_db, close_db, save_detection, get_history, set_config, load_thresholds
from detector import detect, get_model
from alerter import check_and_alert

app = Flask(__name__)
app.config["DATABASE"] = DATABASE
app.teardown_appcontext(close_db)


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route("/")
def index():
    history = get_history()
    thresholds = load_thresholds(SUPPORTED_FRUITS, DEFAULT_THRESHOLD)
    return render_template(
        "index.html",
        fruits=SUPPORTED_FRUITS,
        thresholds=thresholds,
        history=history,
    )


@app.route("/upload", methods=["POST"])
def upload():
    if "file" not in request.files:
        return jsonify({"error": "未选择文件"}), 400

    file = request.files["file"]
    if file.filename == "":
        return jsonify({"error": "文件名为空"}), 400

    if not allowed_file(file.filename):
        return jsonify({"error": f"不支持的文件格式，允许: {ALLOWED_EXTENSIONS}"}), 400

    filename = secure_filename(file.filename)
    filepath = os.path.join(UPLOAD_FOLDER, filename)
    file.save(filepath)

    fruit_counts = detect(filepath, SUPPORTED_FRUITS)
    thresholds = load_thresholds(SUPPORTED_FRUITS, DEFAULT_THRESHOLD)
    alerts = check_and_alert(fruit_counts, thresholds, SUPPORTED_FRUITS)

    save_detection(filename, fruit_counts, thresholds, alerts)

    # 补充未检出的水果
    details = {}
    for name, label in SUPPORTED_FRUITS.items():
        details[name] = {
            "label": label,
            "count": fruit_counts.get(name, 0),
            "threshold": thresholds[name],
            "triggered": alerts[name]["triggered"],
        }

    return jsonify({"filename": filename, "fruits": details})


@app.route("/history")
def history():
    return jsonify(get_history())


@app.route("/config", methods=["POST"])
def update_config():
    data = request.get_json()
    if not data:
        return jsonify({"error": "无效的请求数据"}), 400

    for name in SUPPORTED_FRUITS:
        if name in data:
            set_config(f"threshold.{name}", int(data[name]))

    return jsonify({"status": "ok"})


with app.app_context():
    init_db()

if __name__ == "__main__":
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    app.run(debug=True, port=5000)
