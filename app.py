from pathlib import Path

from flask import Flask, render_template, request

from analyzer import analyze_match
from document_utils import DocumentExtractionError, extract_text_from_upload


app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024
BASE_DIR = Path(__file__).resolve().parent
SAMPLE_RESUME = BASE_DIR / "data" / "sample_resumes" / "sample_resume.txt"
SAMPLE_JOB = BASE_DIR / "data" / "sample_job_description.txt"


@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    error = None
    job_description = ""
    sample_mode = request.args.get("sample") == "1"

    if request.method == "GET" and sample_mode:
        try:
            resume_text = SAMPLE_RESUME.read_text(encoding="utf-8")
            job_description = SAMPLE_JOB.read_text(encoding="utf-8")
            result = analyze_match(resume_text, job_description)
        except OSError as exc:
            error = f"Sample files could not be loaded: {exc}"
    elif request.method == "POST":
        try:
            resume_text = _read_resume_text()
            job_text = _read_job_description()
            job_description = job_text
            if not resume_text.strip():
                raise ValueError("The resume appears to be empty.")
            if not job_text.strip():
                raise ValueError("Please paste or upload a job description.")
            result = analyze_match(resume_text, job_text)
        except (DocumentExtractionError, ValueError) as exc:
            error = str(exc)

    return render_template(
        "index.html",
        result=result,
        error=error,
        job_description=job_description,
        sample_mode=sample_mode,
    )


def _read_resume_text():
    upload = request.files.get("resume")
    if not upload or not upload.filename:
        raise ValueError("Please upload a resume file.")
    return extract_text_from_upload(upload)


def _read_job_description():
    pasted = request.form.get("job_description", "")
    upload = request.files.get("job_file")
    if upload and upload.filename:
        return extract_text_from_upload(upload)
    return pasted


if __name__ == "__main__":
    app.run(debug=True)
