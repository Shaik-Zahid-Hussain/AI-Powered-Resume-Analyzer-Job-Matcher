from flask import Flask, render_template, request, redirect, url_for
import os
import fitz # PyMuPDF
from docx import Document
import spacy
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
import matplotlib
matplotlib.use('Agg') # Use a non-interactive backend to prevent GUI errors in Flask
import matplotlib.pyplot as plt
import io
import base64
import re # For regex-based entity extraction
from sentence_transformers import SentenceTransformer, util # For semantic similarity

app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Load spaCy model
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    print("SpaCy model 'en_core_web_sm' not found. Downloading...")
    os.system("python -m spacy download en_core_web_sm")
    nlp = spacy.load("en_core_web_sm")

# Load SentenceTransformer model for semantic similarity
# This model might need to be downloaded if not present
try:
    model = SentenceTransformer('all-MiniLM-L6-v2')
except Exception as e:
    print(f"SentenceTransformer model 'all-MiniLM-L6-v2' not found. Downloading... Error: {e}")
    # This will attempt to download the model if it's not available locally
    # Ensure internet connectivity for this step
    model = SentenceTransformer('all-MiniLM-L6-v2')


# Predefined list of skills (can be expanded)
# This list should ideally be loaded from a more comprehensive dataset or a database
COMMON_SKILLS = [
    "Python", "Java", "C++", "JavaScript", "React", "Angular", "Vue.js", "Node.js",
    "Django", "Flask", "Spring Boot", "SQL", "MySQL", "PostgreSQL", "MongoDB",
    "AWS", "Azure", "Google Cloud", "Docker", "Kubernetes", "Git", "GitHub",
    "Jira", "Agile", "Scrum", "Data Science", "Machine Learning", "Deep Learning",
    "TensorFlow", "PyTorch", "Keras", "NLP", "Computer Vision", "Statistics",
    "Excel", "Tableau", "Power BI", "Communication", "Teamwork", "Leadership",
    "Problem Solving", "Critical Thinking", "Adaptability", "Creativity",
    "Time Management", "Project Management", "Data Analysis", "Web Development",
    "Mobile Development", "API Development", "Microservices", "Cloud Computing",
    "Cybersecurity", "Network Security", "DevOps", "CI/CD", "Linux", "Windows",
    "Shell Scripting", "Data Structures", "Algorithms", "Object-Oriented Programming",
    "Frontend Development", "Backend Development", "Full Stack Development",
    "UI/UX Design", "Database Management", "Big Data", "Spark", "Hadoop",
    "ETL", "Data Warehousing", "Business Intelligence", "Technical Writing",
    "Public Speaking", "Mentoring", "Negotiation", "Customer Service", "Sales",
    "Marketing", "SEO", "SEM", "Social Media Marketing", "Content Creation",
    "Graphic Design", "Video Editing", "Photography", "Blockchain", "AI", "R",
    "Go", "Rust", "PHP", "Ruby", "Perl", "Swift", "Kotlin", "TypeScript", "HTML", "CSS"
]

# Common keywords for experience, education, certifications
EXPERIENCE_KEYWORDS = ["experience", "work history", "employment", "projects", "responsibilities"]
EDUCATION_KEYWORDS = ["education", "academic", "degree", "university", "college", "b.s.", "m.s.", "phd"]
CERTIFICATION_KEYWORDS = ["certifications", "licenses", "awards", "achievements"]
CONTACT_KEYWORDS = ["phone", "email", "linkedin", "github", "portfolio", "contact"]

# Ensure the upload folder exists
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

@app.route('/')
def index():
    # Initialize variables with default values for the initial page load
    overall_match_score = 0
    ats_friendly_score = 0
    feedback_report = []
    resume_skills = []
    job_skills = []
    skill_viz = None # Or a placeholder image base64 string if you have one

    return render_template('index.html',
                           overall_match_score=overall_match_score,
                           ats_friendly_score=ats_friendly_score,
                           feedback_report=feedback_report,
                           resume_skills=resume_skills,
                           job_skills=job_skills,
                           skill_viz=skill_viz)

@app.route('/about')
def about():
    developer_info = {
        "name": "Zahid Hussain",
        "role": "AI Engineer",
        "linkedin": "https://in.linkedin.com/in/shaikzahidhussain",
        "github": "https://github.com/Shaik-Zahid-Hussain",
        "email": "shaikzahidhussain6@gmail.com",
        "profile_pic": url_for('static', filename='favicon.jpg') # Assuming favicon.jpg is moved to static
    }
    return render_template('about.html', developer_info=developer_info)

@app.route('/contact')
def contact():
    contact_info = {
        "email": "shaikzahidhussain6@gmail.com",
        "phone": "+91-7569548494",
        "address": "Hyderabad, India" # Placeholder address
    }
    return render_template('contact.html', contact_info=contact_info)

@app.route('/analyze', methods=['POST'])
def analyze():
    if 'resume' not in request.files:
        return redirect(request.url)

    resume_file = request.files['resume']
    job_description_file = request.files.get('job_description_file')
    job_description_text = request.form.get('job_description_text')

    if resume_file.filename == '':
        return redirect(request.url)

    resume_text = ""
    job_description_content = ""

    # Process Resume
    if resume_file:
        resume_filename = os.path.join(app.config['UPLOAD_FOLDER'], resume_file.filename)
        resume_file.save(resume_filename)
        resume_text = extract_text_from_resume(resume_filename)
        os.remove(resume_filename) # Clean up uploaded file

    # Process Job Description
    if job_description_file and job_description_file.filename != '':
        job_description_filename = os.path.join(app.config['UPLOAD_FOLDER'], job_description_file.filename)
        job_description_file.save(job_description_filename)
        with open(job_description_filename, 'r', encoding='utf-8') as f:
            job_description_content = f.read()
        os.remove(job_description_filename) # Clean up uploaded file
    elif job_description_text:
        job_description_content = job_description_text

    # Extract entities from resume and job description
    resume_data = extract_resume_entities(resume_text, COMMON_SKILLS)
    job_data = extract_job_entities(job_description_content, COMMON_SKILLS)

    # --- Calculate Overall Job Match Score ---
    keyword_score = calculate_keyword_match_score(resume_data['skills'], job_data['skills'])
    semantic_score = calculate_semantic_similarity_score(resume_text, job_description_content)
    experience_score = calculate_experience_relevance_score(resume_data['experience'], job_data['experience'])
    education_score = calculate_education_score(resume_data['education'], job_data['education'], resume_data['certifications'], job_data['certifications'])
    
    # Placeholder for ATS score, will be calculated below
    ats_score = 0 

    overall_match_score = (
        0.35 * keyword_score +
        0.25 * semantic_score +
        0.20 * experience_score +
        0.05 * education_score +
        0.15 * ats_score # This will be updated after ats_score is calculated
    )

    # --- Calculate ATS-Friendly Score ---
    format_score = calculate_format_score(resume_text)
    heading_score = calculate_heading_score(resume_text)
    keyword_placement_score = calculate_keyword_placement_score(resume_text, job_data['skills'])
    layout_score = calculate_layout_simplicity_score(resume_text)
    contact_info_presence_score = calculate_contact_info_presence_score(resume_data['contact_info'])

    ats_score = (
        0.30 * format_score +
        0.25 * heading_score +
        0.20 * keyword_placement_score +
        0.15 * layout_score +
        0.10 * contact_info_presence_score
    )
    
    # Update overall_match_score with the calculated ats_score
    overall_match_score = (
        0.35 * keyword_score +
        0.25 * semantic_score +
        0.20 * experience_score +
        0.05 * education_score +
        0.15 * ats_score
    )

    # Generate detailed feedback
    feedback_report = generate_detailed_feedback(
        resume_data['skills'], job_data['skills'], 
        job_data['keywords'], # Assuming job_data['keywords'] will be populated
        format_score, heading_score, keyword_placement_score, layout_score
    )

    # Generate skill visualization (using extracted skills)
    skill_viz_base64 = generate_skill_visualization(resume_data['skills'], job_data['skills'])

    return render_template('index.html', 
                           overall_match_score=round(overall_match_score, 2),
                           ats_friendly_score=round(ats_score, 2),
                           feedback_report=feedback_report,
                           resume_skills=resume_data['skills'],
                           job_skills=job_data['skills'],
                           skill_viz=skill_viz_base64)

def extract_text_from_resume(filepath):
    text = ""
    if filepath.endswith('.pdf'):
        doc = fitz.open(filepath)
        for page in doc:
            text += page.get_text()
        doc.close()
    elif filepath.endswith('.docx'):
        # Using python-docx, PyMuPDF also supports docx but python-docx is often simpler for structured text
        doc = Document(filepath)
        for paragraph in doc.paragraphs:
            text += paragraph.text + "\n"
    elif filepath.endswith('.txt'):
        with open(filepath, 'r', encoding='utf-8') as f:
            text = f.read()
    return text

def extract_resume_entities(text, common_skills):
    doc = nlp(text)
    
    # Name (simple extraction: first line, or first few capitalized words)
    name_match = re.match(r"^[A-Z][a-z]+(?: [A-Z][a-z]+)+", text.strip())
    name = name_match.group(0) if name_match else "N/A"

    # Contact Info (email, phone, LinkedIn)
    email = re.search(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", text)
    phone = re.search(r"(\(?\d{3}\)?[-\.\s]?\d{3}[-\.\s]?\d{4}|\d{10})", text)
    linkedin = re.search(r"linkedin\.com/in/[\w-]+", text)
    contact_info = {
        "email": email.group(0) if email else "N/A",
        "phone": phone.group(0) if phone else "N/A",
        "linkedin": linkedin.group(0) if linkedin else "N/A"
    }

    # Skills (using existing extract_skills)
    skills = extract_skills(text, common_skills)

    # Work Experience, Education, Certifications (simplified keyword-based extraction for now)
    # For a robust solution, this would involve more advanced NER or rule-based parsing
    experience = extract_section_content(text, EXPERIENCE_KEYWORDS)
    education = extract_section_content(text, EDUCATION_KEYWORDS)
    certifications = extract_section_content(text, CERTIFICATION_KEYWORDS)

    return {
        "name": name,
        "contact_info": contact_info,
        "skills": skills,
        "experience": experience,
        "education": education,
        "certifications": certifications,
        "raw_text": text
    }

def extract_job_entities(text, common_skills):
    doc = nlp(text)
    
    # Skills (using existing extract_skills)
    skills = extract_skills(text, common_skills)
    
    # Keywords (can be more sophisticated, for now, just skills)
    keywords = skills 

    # Experience, Education, Certifications (simplified keyword-based extraction for now)
    experience = extract_section_content(text, EXPERIENCE_KEYWORDS)
    education = extract_section_content(text, EDUCATION_KEYWORDS)
    certifications = extract_section_content(text, CERTIFICATION_KEYWORDS)

    return {
        "skills": skills,
        "keywords": keywords,
        "experience": experience,
        "education": education,
        "certifications": certifications,
        "raw_text": text
    }

def extract_section_content(text, keywords):
    # Simple approach: find text after a keyword until another section-like keyword or end of document
    text_lower = text.lower()
    found_content = []
    for keyword in keywords:
        match = re.search(r"({})\s*[:\n\r]*(.*?)(?=\n\n|\Z)".format(re.escape(keyword)), text_lower, re.DOTALL | re.IGNORECASE)
        if match:
            content = match.group(2).strip()
            # Further refine content to exclude other section headers if present
            found_content.append(content)
    return " ".join(found_content) if found_content else ""


def extract_skills(text, skill_list):
    doc = nlp(text.lower())
    found_skills = []
    for skill in skill_list:
        if skill.lower() in doc.text:
            found_skills.append(skill)
    return sorted(list(set(found_skills)))

def calculate_keyword_match_score(resume_skills, job_skills):
    if not job_skills:
        return 0
    matched_keywords = set(skill.lower() for skill in resume_skills) & set(skill.lower() for skill in job_skills)
    score = (len(matched_keywords) / len(job_skills)) * 100 if job_skills else 0
    return round(score, 2)

def calculate_semantic_similarity_score(resume_text, job_description_text):
    if not resume_text or not job_description_text:
        return 0
    
    # Encode the texts
    resume_embedding = model.encode(resume_text, convert_to_tensor=True)
    job_embedding = model.encode(job_description_text, convert_to_tensor=True)
    
    # Compute cosine similarity
    similarity = util.pytorch_cos_sim(resume_embedding, job_embedding)
    return round(similarity.item() * 100, 2)

def calculate_experience_relevance_score(resume_experience, job_experience):
    if not job_experience:
        return 0
    # This is a very basic keyword overlap. For real-world, use NLP to compare job duties.
    resume_exp_doc = nlp(resume_experience.lower())
    job_exp_doc = nlp(job_experience.lower())
    
    common_words = set([token.text for token in resume_exp_doc if token.is_alpha and not token.is_stop]) & \
                   set([token.text for token in job_exp_doc if token.is_alpha and not token.is_stop])
    
    score = (len(common_words) / len(set([token.text for token in job_exp_doc if token.is_alpha and not token.is_stop]))) * 100 if job_exp_doc else 0
    return round(score, 2)

def calculate_education_score(resume_education, job_education, resume_certifications, job_certifications):
    # Simple check for presence of education/certifications
    edu_score = 0
    if resume_education and job_education:
        edu_score += 50
    if resume_certifications and job_certifications:
        edu_score += 50
    return edu_score

# --- ATS-Friendly Score Components ---
def calculate_format_score(resume_text):
    # Placeholder: Check for common "bad" formatting indicators (e.g., excessive special characters, tables)
    score = 100
    if re.search(r"[\t]{2,}", resume_text): # Multiple tabs might indicate poor formatting
        score -= 10
    if re.search(r"\|{2,}", resume_text): # Multiple pipes might indicate table-like structure
        score -= 10
    # More sophisticated checks would involve actual parsing of document structure
    return max(0, score)

def calculate_heading_score(resume_text):
    # Placeholder: Check for presence of common headings
    score = 0
    resume_lower = resume_text.lower()
    if re.search(r"education", resume_lower): score += 25
    if re.search(r"experience|work history", resume_lower): score += 25
    if re.search(r"skills", resume_lower): score += 25
    if re.search(r"contact|summary", resume_lower): score += 25
    return score

def calculate_keyword_placement_score(resume_text, job_skills):
    # Placeholder: Check if job skills appear early in the resume
    score = 0
    resume_lower = resume_text.lower()
    first_20_percent = resume_lower[:len(resume_lower)//5]
    
    for skill in job_skills:
        if skill.lower() in first_20_percent:
            score += (100 / len(job_skills)) if job_skills else 0
    return round(min(100, score), 2)

def calculate_layout_simplicity_score(resume_text):
    # Placeholder: Simpler layout is generally better for ATS
    # This is hard to quantify without actual layout analysis.
    # For now, penalize very long lines or very short lines (indicating poor structure)
    lines = resume_text.split('\n')
    avg_line_length = np.mean([len(line.strip()) for line in lines if line.strip()])
    
    score = 100
    if avg_line_length > 100 or avg_line_length < 20: # Arbitrary thresholds
        score -= 20
    return max(0, score)

def calculate_contact_info_presence_score(contact_info):
    score = 0
    if contact_info.get("email") != "N/A": score += 30
    if contact_info.get("phone") != "N/A": score += 30
    if contact_info.get("linkedin") != "N/A": score += 40
    return score

def generate_detailed_feedback(resume_skills, job_skills, job_keywords, format_score, heading_score, keyword_placement_score, layout_score):
    feedback = []

    # Missing Skills/Keywords
    missing_skills = list(set(job_skills) - set(resume_skills))
    if missing_skills:
        feedback.append("Missing important skills/keywords:")
        for skill in missing_skills[:5]: # Top 5 missing
            feedback.append(f"- {skill}")
    else:
        feedback.append("Your resume covers all key skills/keywords from the job description!")

    # ATS Readability Suggestions
    feedback.append("\nSuggestions to improve ATS readability:")
    if format_score < 100:
        feedback.append("- Avoid complex formatting like tables or excessive special characters.")
    if heading_score < 100:
        feedback.append("- Ensure clear and standard section headings (e.g., 'Education', 'Experience', 'Skills', 'Contact').")
    if keyword_placement_score < 100:
        feedback.append("- Place important keywords and skills prominently, especially in the top third of your resume.")
    if layout_score < 100:
        feedback.append("- Opt for a simple and clean layout that is easy for automated parsers to read.")
    
    # General improvements
    feedback.append("- Quantify your achievements with numbers and metrics in your experience section.")
    feedback.append("- Tailor your resume to each job description by using relevant keywords.")

    return feedback

def generate_skill_visualization(resume_skills, job_skills):
    all_unique_skills = sorted(list(set(resume_skills + job_skills)))
    
    resume_skill_counts = [1 if skill in resume_skills else 0 for skill in all_unique_skills]
    job_skill_counts = [1 if skill in job_skills else 0 for skill in all_unique_skills]

    x = np.arange(len(all_unique_skills))
    width = 0.35

    fig, ax = plt.subplots(figsize=(12, 6))
    rects1 = ax.bar(x - width/2, resume_skill_counts, width, label='Your Resume')
    rects2 = ax.bar(x + width/2, job_skill_counts, width, label='Job Description')

    ax.set_ylabel('Presence (1 = Yes, 0 = No)')
    ax.set_title('Skill Relevance Comparison')
    ax.set_xticks(x)
    ax.set_xticklabels(all_unique_skills, rotation=90, ha='right')
    ax.legend()
    fig.tight_layout()

    # Save plot to a BytesIO object and encode to base64
    buf = io.BytesIO()
    plt.savefig(buf, format='png')
    buf.seek(0)
    image_base64 = base64.b64encode(buf.getvalue()).decode('utf-8')
    plt.close(fig) # Close the figure to free memory
    return image_base64

if __name__ == '__main__':
    app.run(debug=True)
