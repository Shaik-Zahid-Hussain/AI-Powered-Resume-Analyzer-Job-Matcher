# AI-Powered Resume Analyzer & Job Matcher

This web application analyzes a candidate's resume (PDF/DOCX) and matches it against a given job description, providing a match percentage, identifying missing skills, and suggesting resume improvements.

## Features

*   **Resume Upload:** Supports PDF and DOCX formats.
*   **Job Description Input:** Allows pasting text or uploading a text file.
*   **Text Extraction:** Uses PyMuPDF for efficient text extraction.
*   **NLP-Powered Analysis:** Leverages spaCy for identifying key skills, education, and experience.
*   **Skill Matching:** Compares resume features with job description keywords using TF-IDF and cosine similarity.
*   **Detailed Output:** Generates a similarity score, a list of missing/weak skills, and actionable resume improvement suggestions.
*   **Visualization:** (To be implemented) Dashboard for skill relevance.

## Tech Stack

*   **Backend:** Python, Flask
*   **NLP:** spaCy
*   **Document Parsing:** PyMuPDF
*   **Data Science:** scikit-learn, pandas, numpy
*   **Frontend:** HTML, CSS

## Folder Structure

```
project/
│── app.py
│── templates/
│    └── index.html
│── static/
│    └── style.css
│── models/
│── data/
│    └── sample_resumes/
│── requirements.txt
│── README.md
```

## Setup Guide

Follow these steps to set up and run the application locally:

1.  **Clone the repository:**
    ```bash
    git clone <repository_url>
    cd AI-Powered Resume Analyzer & Job Matcher/project
    ```
    (Note: Replace `<repository_url>` with the actual URL if this were a real repo.)

2.  **Create a virtual environment (recommended):**
    ```bash
    python -m venv venv
    ```

3.  **Activate the virtual environment:**
    *   **Windows:**
        ```bash
        .\venv\Scripts\activate
        ```
    *   **macOS/Linux:**
        ```bash
        source venv/bin/activate
        ```

4.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

5.  **Download spaCy English model:**
    ```bash
    python -m spacy download en_core_web_sm
    ```

6.  **Run the Flask application:**
    ```bash
    python app.py
    ```

7.  **Access the application:**
    Open your web browser and navigate to `http://127.0.0.1:5000/`.

## Usage

1.  Upload a resume (PDF or DOCX).
2.  Paste a job description or upload a `.txt` file containing it.
3.  Click "Analyze" to get the match results.

## Example Files

*   Place sample resume files (PDF/DOCX) in `data/sample_resumes/`.
*   Place sample job description text files in `data/`.
