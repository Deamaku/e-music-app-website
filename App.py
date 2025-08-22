import os
from flask import Flask, render_template, request, redirect, url_for, send_from_directory, jsonify

app = Flask(__name__)

# ---------------- Upload Folder ----------------
UPLOAD_FOLDER = os.path.join(os.getcwd(), "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# ---------------- Routes ----------------
@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        if "songs" in request.files:
            files = request.files.getlist("songs")
            for file in files:
                if file.filename.endswith(".mp3"):
                    # Avoid overwriting by adding a number if file exists
                    filename = file.filename
                    counter = 1
                    while os.path.exists(os.path.join(app.config["UPLOAD_FOLDER"], filename)):
                        name, ext = os.path.splitext(file.filename)
                        filename = f"{name}_{counter}{ext}"
                        counter += 1
                    filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
                    file.save(filepath)
        return redirect(url_for("index"))

    # List uploaded songs
    songs = [f for f in os.listdir(app.config["UPLOAD_FOLDER"]) if f.endswith(".mp3")]
    return render_template("index.html", songs=songs)

# ---------------- Serve Uploaded Files ----------------
@app.route("/uploads/<filename>")
def uploaded_file(filename):
    return send_from_directory(app.config["UPLOAD_FOLDER"], filename)

# ---------------- Download Files ----------------
@app.route("/download/<filename>")
def download_file(filename):
    return send_from_directory(app.config["UPLOAD_FOLDER"], filename, as_attachment=True)

# ---------------- Delete Files ----------------
@app.route("/delete/<filename>", methods=["POST"])
def delete_file(filename):
    path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
    if os.path.exists(path):
        try:
            os.remove(path)
            return jsonify(success=True)
        except PermissionError:
            return jsonify(success=False, message="File is currently in use. Please stop the song before deleting.")
        except Exception as e:
            return jsonify(success=False, message=str(e))
    return jsonify(success=False, message="File not found")

# ---------------- Run App ----------------
if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=8000)
