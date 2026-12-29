# AI-CV Screening System

An AI-powered resume screening application that extracts candidate information, analyzes job descriptions, and evaluates candidate suitability using **Gemini AI, NLP and semantic matching**.

Built with Python and Streamlit to help recruiters streamline resume screening and make more informed decisions.

## Features

- **Resume Processing:** Supports PDF, JPG and PNG, including scanned documents using OCR.
- **AI Information Extraction:** Extracts candidate details, skills, education, experience and projects using Gemini.
- **Job Description Analysis:** Identifies required skills, preferred skills, experience and education requirements.
- **NLP-Based Matching:** Combines exact matching, skill normalization, known technology relationships and semantic similarity.
- **Candidate Scoring:** Calculates weighted scores based on skills, experience, education and projects.
- **Decision Engine:** Categorizes candidates as Shortlisted or Manual Review, with configurable screening thresholds.
- **Recruiter Dashboard:** Displays screening statistics, candidate details, matching explanations and CSV exports.
- **Email Automation:** Supports recruiter notifications and candidate emails with dry-run mode.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application |
| Streamlit | Frontend |
| Gemini API | AI-based information extraction |
| Sentence Transformers | Semantic matching |
| PyMuPDF | PDF processing |
| Tesseract OCR | Scanned document extraction |
| OpenCV / Pillow | Image processing |
| Pydantic | Data validation |
| SQLAlchemy / SQLite | Database |
| Pandas | Data handling |
| Pytest | Testing |

## Architecture

```text
Resume Upload + Job Description
              |
              v
      Document Processing
          (PDF / OCR)
              |
              v
       Gemini Extraction
              |
              v
      Candidate Profile
              |
              v
       Hybrid NLP Matching
       /               \
Skill Normalization   Semantic Matching
       \               /
              |
              v
        Weighted Scoring
              |
              v
        Decision Engine
              |
       +------+------+
       |             |
       v             v
   SQLite DB     Email Service
       |
       v
 Streamlit Dashboard
```

## NLP-Based Matching

The system uses a hybrid approach to identify relevant skills even when resume terminology differs from the job description.

Example:

| Job Requirement | Resume Skill | Match |
|---|---|---|
| Python | Python | Exact |
| Django | Django | Exact |
| SQL | MySQL | Related |
| REST API | Django REST Framework | Related / Semantic |

**Semantic model:** `all-MiniLM-L6-v2`

The model runs locally after its initial download.

### Scoring Weights

| Component | Weight |
|---|---:|
| Required Skills | 50% |
| Preferred Skills | 15% |
| Experience | 20% |
| Education | 10% |
| Projects | 5% |

## Project Structure

```text
AI-CV-Screening/
├── app.py
├── config.py
├── requirements.txt
├── README.md
├── database/
├── schemas/
├── services/
│   ├── document_processing/
│   ├── extraction/
│   ├── matching/
│   │   ├── matching_engine.py
│   │   ├── skill_matcher.py
│   │   ├── skill_normalizer.py
│   │   └── semantic_matcher.py
│   ├── scoring/
│   └── email/
├── frontend/
├── data/
└── tests/
```

## Installation and Setup

**1. Clone the repository**

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd AI-CV-Screening
```

**2. Create and activate virtual environment**

```bash
python -m venv venv
venv\Scripts\activate
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

**4. Install Tesseract OCR**

https://github.com/UB-Mannheim/tesseract/wiki

**5. Configure `.env`**

```env
GOOGLE_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-2.5-flash
EMAIL_DRY_RUN=True
```

**6. Run the application**

```bash
streamlit run app.py
```

## Testing

Run all tests:

```bash
pytest -v
```

Run NLP matching tests:

```bash
python tests/test_nlp_matching.py
```

## Future Improvements

- Semantic matching for projects and work experience.
- Improved skill taxonomy and relationship mapping.
- Recruiter-configurable scoring weights.
- Candidate feedback and score calibration.
- Background processing for bulk resume uploads.
- Advanced screening analytics.

## Responsible AI

This application assists recruiters; it does not replace human decisions. Matching scores are estimates, and uncertain candidates should be reviewed by recruiters. Candidate data should be handled securely, and screening criteria should remain job-related and fair.

---

**Project:** AI-CV Screening System  
**Built with:** Python | Gemini AI | NLP | Sentence Transformers | OCR | SQLite | Streamlit