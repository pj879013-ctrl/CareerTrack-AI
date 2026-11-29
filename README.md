
# 💼 CareerTrack AI

### AI-Powered Job Application Tracker & Resume Intelligence Platform
## 🌐 Live Demo

🚀 **Try CareerTrack AI:** [Launch Live App](https://careertrack-ai-twuskt27vhydviardkqbbu.streamlit.app/
)

Explore the AI-powered career dashboard, resume analyzer,
job matcher, and skill gap analysis.

CareerTrack AI is a Python and Streamlit-based application designed to help users organize job applications, analyze resumes, compare resumes with job descriptions, and identify skill gaps.

## 🚀 Features

### 📊 Career Dashboard
- Track total job applications.
- Monitor interviews and offers.
- View application status charts.
- Review recent applications.

### 📋 Job Application Tracker
- Add job applications.
- Edit application details.
- Delete applications.
- Store records using SQLite.
- Export application records to CSV.

### 📄 AI Resume Analyzer
- Upload PDF and DOCX resumes.
- Extract resume text.
- Detect technical and professional skills.
- View resume statistics.

### 🤖 AI Job Matcher
- Compare resumes with job descriptions.
- TF-IDF text vectorization.
- Cosine similarity score.
- Identify matching skills.

### 🎯 Skill Gap Analysis
- Identify required skills.
- Detect skills not found in the resume.
- Calculate skill coverage.
- Generate learning suggestions.
- Visualize skill comparisons.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming |
| Streamlit | Web application |
| Pandas | Data processing |
| NumPy | Numerical operations |
| Scikit-learn | Machine learning and text similarity |
| Plotly | Interactive charts |
| SQLite | Database |
| PyPDF2 | PDF extraction |
| python-docx | DOCX extraction |

## 📂 Project Structure

```text
CareerTrack_AI/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
└── careertrack.db
```

The database file is generated locally and excluded from GitHub.

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Open the project folder

```bash
cd CareerTrack_AI
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the application

```bash
streamlit run app.py
```

The application will open in your browser.

## 🧠 Machine Learning Approach

CareerTrack AI uses:

- TF-IDF (Term Frequency–Inverse Document Frequency)
- Cosine Similarity
- Keyword-based skill detection

The match percentage represents text similarity, not a prediction of job selection or interview success.

## ☁️ Deployment

The application can be deployed using Streamlit Community Cloud.

1. Push the project to GitHub.
2. Sign in to Streamlit Community Cloud.
3. Select the GitHub repository.
4. Choose `app.py` as the main file.
5. Deploy the application.

## 👩‍💻 Author

CareerTrack AI – AI/ML Portfolio Project

## 📜 License

This project is available for educational and portfolio purposes.
