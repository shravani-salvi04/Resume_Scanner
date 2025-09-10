# ResumeScanner – AI-Powered Resume Insights Tool

## 1. Overview

ResumeScanner is a Flask-based AI application designed to analyze resumes and provide structured insights for recruiters. The tool extracts key candidate information such as skills, education, work experience, certifications, and languages, helping recruiters make faster and more informed decisions.

## 2. Features

* Upload PDF resumes and automatically extract textual content.
* Generate structured JSON profiles with candidate details:

  * Name, Email, Phone
  * Skills
  * Education
  * Work Experience (company, role, duration, description)
  * Certifications
  * Languages
* Provide recruiter-friendly insights summarizing candidate strengths.
* REST API endpoints for resume upload and profile extraction.

## 3. Tech Stack

| Component         | Technology                           |
| ----------------- | ------------------------------------ |
| Backend           | Flask, Python                        |
| AI Model          | Ollama LLM (Llama 3.2) via LangChain |
| PDF Processing    | pdfplumber                           |
| Prompt Management | LangChain ChatPromptTemplate         |

## 4. Installation Instructions

1. Clone the repository:

```
git clone <repo_url>
cd resume-scanner
```

2. Create and activate a virtual environment:

```
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
.venv\Scripts\activate     # Windows
```

3. Install dependencies:

```
pip install -r requirements.txt
```

## 5. Usage

1. Run the Flask app:

```
python app.py
```

2. API Endpoints:

* **Home:** `/`

  * Placeholder endpoint, returns 400 response.
* **Upload Resume:** `/upload` \[POST]

  * Upload a PDF resume via form-data (`resume` field).
  * Returns extracted text from the PDF.
* **Create Resume Profile:** `/resume_profile` \[POST]

  * Send JSON with `resume_text`.
  * AI parses the text and returns a structured JSON profile.

**Example Request:**

```
{
  "resume_text": "Full text of the uploaded resume here"
}
```

**Example Response:**

```
{
  "message": "Resume profile created successfully!",
  "data": {
    "Name": "John Doe",
    "Email": "john.doe@example.com",
    "Phone": "1234567890",
    "Skills": ["Python", "Flask", "MongoDB"],
    ...
  }
}
```

## 6. Future Enhancements

* Support multiple file formats (DOCX, TXT).
* Candidate scoring and skill matching insights.
* Front-end interface for recruiters.
* Cloud deployment with secure resume storage.

## 7. License

This project is open-source and available under the MIT License.
