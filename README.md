# AI-Powered Resume Analyzer & Job Matcher

This Flask web application analyzes a candidate resume against a job description, then reports a match percentage, matched skills, missing or weak skills, and resume improvement suggestions.

## Project Screenshot

The app includes sample CV and job description data so you can preview the analyzer quickly.

![Sample CV and JD Match Results](docs/screenshots/sample-cv-jd-results.png)

## Features

* **Resume Upload:** Supports PDF, DOCX, and TXT formats.
* **Job Description Input:** Allows pasted text or uploaded PDF, DOCX, or TXT files.
* **Text Extraction:** Uses PyMuPDF for PDF parsing and python-docx for DOCX parsing.
* **NLP-Powered Analysis:** Extracts role keywords, tools, and skill phrases from resume and job description text.
* **Skill Matching:** Compares resume features with job description keywords using cosine similarity and keyword coverage.
* **Detailed Output:** Generates a match score, matched skills, missing skills, and actionable improvement suggestions.
* **Sample Preview:** Includes sample CV and job description files for a quick demo.

## Tech Stack

* **Backend:** Python, Flask
* **Document Parsing:** PyMuPDF, python-docx
* **Data Science:** scikit-learn, pandas, numpy
* **Testing:** pytest
* **Frontend:** HTML, CSS

## Folder Structure

```text
project/
|-- app.py
|-- analyzer.py
|-- document_utils.py
|-- templates/
|   `-- index.html
|-- static/
|   `-- style.css
|-- data/
|   |-- sample_job_description.txt
|   `-- sample_resumes/
|       `-- sample_resume.txt
|-- docs/
|   |-- screenshots/
|   |   `-- sample-cv-jd-results.png
|   `-- superpowers/
|-- tests/
|   `-- test_analyzer.py
|-- requirements.txt
`-- README.md
```

## Setup Guide

1. **Clone the repository:**

   ```bash
   git clone https://github.com/Zahid-Hussain-Shaik/AI-Powered-Resume-Analyzer-Job-Matcher.git
   cd AI-Powered-Resume-Analyzer-Job-Matcher
   ```

2. **Create a virtual environment:**

   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment:**

   Windows:

   ```bash
   .\venv\Scripts\activate
   ```

   macOS/Linux:

   ```bash
   source venv/bin/activate
   ```

4. **Install dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

5. **Run the Flask application:**

   ```bash
   python app.py
   ```

6. **Access the application:**

   Open `http://127.0.0.1:5000/` in your browser.

7. **Open the sample preview:**

   Open `http://127.0.0.1:5000/?sample=1` to view sample CV and job description results.

## Usage

1. Upload a resume in PDF, DOCX, or TXT format.
2. Paste a job description or upload a PDF, DOCX, or TXT job description file.
3. Click **Analyze Match** to get the result.

## Testing

Run the test suite with:

```bash
python -m pytest tests -v
```

## Deployment

For Render, use these settings:

```text
Build Command: pip install -r requirements.txt
Start Command: gunicorn app:app
```

The repository also includes `render.yaml` and `Procfile` with the same production start command.

## Example Files

* Sample resume: `data/sample_resumes/sample_resume.txt`
* Sample job description: `data/sample_job_description.txt`
