from flask import Flask, request, jsonify
import os, uuid, zipfile, subprocess, shutil

app = Flask(__name__)
JOBS_DIR = os.path.join(os.getcwd(), "jobs")
os.makedirs(JOBS_DIR, exist_ok=True)

@app.route("/upload", methods=["POST"])
def upload():
    if "project" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files["project"]
    job_id = str(uuid.uuid4())
    job_path = os.path.join(JOBS_DIR, job_id)
    os.makedirs(job_path, exist_ok=True)
    
    zip_path = os.path.join(job_path, "project.zip")
    file.save(zip_path)

    # Unzip project
    with zipfile.ZipFile(zip_path, "r") as zip_ref:
        zip_ref.extractall(job_path)

    # Look for main.py
    main_file = os.path.join(job_path, "main.py")
    req_file = os.path.join(job_path, "requirements.txt")
    if not os.path.exists(main_file):
        return jsonify({"error": "main.py not found in project"}), 400

    # Build docker run command
    cmd = [
        "docker", "run", "--rm",
        "--network", "none",
        "--memory", "512m",
        "-v", f"{job_path}:/workspace",
        "py-runner:1.0",
        "bash", "-c",
        f"pip install -r requirements.txt && python main.py"
    ]

    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        stdout = result.stdout
        stderr = result.stderr
        exit_code = result.returncode
    except subprocess.TimeoutExpired:
        stdout, stderr, exit_code = "", "timeout", 124

    # Cleanup job folder
    shutil.rmtree(job_path, ignore_errors=True)

    return jsonify({
        "exit_code": exit_code,
        "stdout": stdout,
        "stderr": stderr
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
