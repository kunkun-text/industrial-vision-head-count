import os
import uuid
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from halcon.runner import HalconRunner

app = Flask(__name__)
CORS(app)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, "..", "uploads")
RESULTS_DIR = os.path.join(BASE_DIR, "..", "results")
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(RESULTS_DIR, exist_ok=True)

halcon = HalconRunner()


@app.route("/api/upload", methods=["POST"])
def upload_image():
    if "image" not in request.files:
        return jsonify({"success": False, "message": "未找到上传文件"}), 400

    file = request.files["image"]
    if file.filename == "":
        return jsonify({"success": False, "message": "未选择文件"}), 400

    ext = file.filename.rsplit(".", 1)[-1].lower()
    if ext not in {"jpg", "jpeg", "png", "bmp", "tif", "tiff"}:
        return jsonify({"success": False, "message": "不支持的图片格式"}), 400

    filename = f"{uuid.uuid4().hex}.{ext}"
    save_path = os.path.join(UPLOAD_DIR, filename)
    file.save(save_path)

    # 调用 Halcon 处理，传入本地绝对路径
    success, count, error = halcon.count_heads(save_path)

    result = {
        "success": success,
        "filename": filename,
        "image_url": f"/uploads/{filename}",
        "local_path": save_path,
        "head_count": count if success else None,
        "message": f"检测到 {count} 个人头" if success else f"处理失败: {error}",
    }
    return jsonify(result)


@app.route("/uploads/<filename>")
def uploaded_file(filename):
    return send_from_directory(UPLOAD_DIR, filename)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
