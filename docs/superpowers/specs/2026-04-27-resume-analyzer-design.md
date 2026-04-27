# Resume Analyzer Design

## Goal

Reconstruct the missing Flask project described by the README so it can run locally and analyze a resume against a job description.

## Scope

- Build a single-page Flask web app.
- Accept PDF, DOCX, TXT, and pasted text inputs.
- Extract resume and job description text.
- Compute a match score with token overlap and cosine similarity.
- Show missing skills and practical improvement suggestions.
- Keep spaCy optional so setup is not blocked by model downloads.

## Architecture

- `analyzer.py` owns text normalization, keyword extraction, scoring, and suggestions.
- `document_utils.py` owns file extension validation and text extraction from PDF, DOCX, and TXT files.
- `app.py` owns Flask routing, upload handling, and rendering.
- `templates/index.html` owns the single-page UI.
- `static/style.css` owns styling.

## Error Handling

- Empty resumes or job descriptions return user-facing validation errors.
- Unsupported file types are rejected.
- PDF and DOCX extraction failures return clear messages instead of crashing the server.

## Testing

- Unit tests cover text normalization, keyword extraction, and scoring.
- A compile check verifies Python syntax for the app modules.
