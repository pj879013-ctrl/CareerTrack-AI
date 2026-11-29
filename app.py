
import streamlit as st
import pandas as pd
import plotly.express as px
import sqlite3
from datetime import date
import re
from io import BytesIO
from PyPDF2 import PdfReader
from docx import Document
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="CareerTrack AI",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# SQLITE DATABASE
# ==========================================

DB_NAME = "careertrack.db"


def get_connection():
    return sqlite3.connect(DB_NAME)


def initialize_database():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS applications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                company TEXT NOT NULL,
                role TEXT NOT NULL,
                location TEXT,
                application_date TEXT,
                status TEXT,
                job_link TEXT,
                notes TEXT
            )
        """)
        conn.commit()


def add_application(application):
    with get_connection() as conn:
        conn.execute("""
            INSERT INTO applications
            (company, role, location, application_date,
             status, job_link, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            application["Company"],
            application["Role"],
            application["Location"],
            application["Date"],
            application["Status"],
            application["Job Link"],
            application["Notes"]
        ))
        conn.commit()


def load_applications():
    with get_connection() as conn:
        df = pd.read_sql_query("""
            SELECT
                id AS ID,
                company AS Company,
                role AS Role,
                location AS Location,
                application_date AS Date,
                status AS Status,
                job_link AS 'Job Link',
                notes AS Notes
            FROM applications
            ORDER BY id DESC
        """, conn)

    return df.to_dict("records")
# ==========================================
# UPDATE APPLICATION
# ==========================================

def update_application(application_id, application):

    with get_connection() as conn:

        conn.execute("""
            UPDATE applications
            SET company = ?,
                role = ?,
                location = ?,
                application_date = ?,
                status = ?,
                job_link = ?,
                notes = ?
            WHERE id = ?
        """, (
            application["Company"],
            application["Role"],
            application["Location"],
            application["Date"],
            application["Status"],
            application["Job Link"],
            application["Notes"],
            application_id
        ))

        conn.commit()


# ==========================================
# DELETE APPLICATION
# ==========================================

def delete_application(application_id):

    with get_connection() as conn:

        conn.execute(
            "DELETE FROM applications WHERE id = ?",
            (application_id,)
        )

        conn.commit()
# ==========================================
# RESUME ANALYZER FUNCTIONS
# ==========================================

SKILLS_LIST = [
    "Python",
    "Java",
    "C",
    "C++",
    "HTML",
    "CSS",
    "JavaScript",
    "SQL",
    "MySQL",
    "MongoDB",
    "Machine Learning",
    "Deep Learning",
    "Artificial Intelligence",
    "Data Science",
    "Data Analysis",
    "Pandas",
    "NumPy",
    "Matplotlib",
    "Scikit-learn",
    "TensorFlow",
    "PyTorch",
    "Streamlit",
    "Flask",
    "Django",
    "Git",
    "GitHub",
    "Excel",
    "Power BI",
    "Tableau",
    "Natural Language Processing",
    "Computer Vision",
    "Statistics",
    "Communication",
    "Problem Solving"
]


def extract_resume_text(uploaded_file):

    file_bytes = uploaded_file.getvalue()
    file_name = uploaded_file.name.lower()

    if file_name.endswith(".pdf"):

        pdf = PdfReader(BytesIO(file_bytes))

        text = ""

        for page in pdf.pages:
            text += page.extract_text() or ""

        return text

    elif file_name.endswith(".docx"):

        document = Document(BytesIO(file_bytes))

        text = "\n".join(
            paragraph.text for paragraph in document.paragraphs
        )

        return text

    return ""


def detect_resume_skills(text):

    found_skills = []

    for skill in SKILLS_LIST:

        pattern = (
            r"(?<![a-zA-Z0-9])"
            + re.escape(skill)
            + r"(?![a-zA-Z0-9])"
        )

        if re.search(pattern, text, re.IGNORECASE):
            found_skills.append(skill)

    return found_skills
# ==========================================
# AI JOB MATCHING FUNCTION
# ==========================================

def calculate_job_match(resume_text, job_description):

    documents = [resume_text, job_description]

    vectorizer = TfidfVectorizer(
        stop_words="english",
        ngram_range=(1, 2)
    )

    tfidf_matrix = vectorizer.fit_transform(documents)

    similarity = cosine_similarity(
        tfidf_matrix[0:1],
        tfidf_matrix[1:2]
    )[0][0]

    match_percentage = round(similarity * 100, 2)

    resume_skills = detect_resume_skills(resume_text)
    job_skills = detect_resume_skills(job_description)

    matched_skills = [
        skill for skill in job_skills
        if skill in resume_skills
    ]

    missing_skills = [
        skill for skill in job_skills
        if skill not in resume_skills
    ]

    return (
        match_percentage,
        matched_skills,
        missing_skills,
        resume_skills,
        job_skills
    )
# Initialize database and load saved records
initialize_database()
applications = load_applications()

# ==========================================
# SESSION STATE
# ==========================================

if "flash_message" not in st.session_state:
    st.session_state.flash_message = None

# ==========================================
# CUSTOM CSS
# ==========================================


st.markdown("""
<style>

/* MAIN APPLICATION */

.stApp {
    background: #0B1120;
    color: #F8FAFC;
    font-family: 'Segoe UI', sans-serif;
}

/* MAIN CONTENT SPACING */

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1450px;
}

/* SIDEBAR */

[data-testid="stSidebar"] {
    background: #111B30;
    border-right: 1px solid #263750;
}

[data-testid="stSidebar"] h1 {
    color: #FFFFFF;
    font-size: 27px;
    font-weight: 800;
}

[data-testid="stSidebar"] p {
    color: #AAB8CC;
}

/* SIDEBAR NAVIGATION */

[data-testid="stSidebar"] [role="radiogroup"] {
    gap: 10px;
}

[data-testid="stSidebar"] [role="radiogroup"] label {
    background: transparent;
    padding: 10px 12px;
    border-radius: 10px;
    transition: 0.2s ease;
}

[data-testid="stSidebar"] [role="radiogroup"] label:hover {
    background: #243550;
}

/* HERO SECTION */

.hero {
    padding: 38px;
    border-radius: 22px;
    background: linear-gradient(120deg, #172B50, #35245E);
    border: 1px solid #46568B;
    margin-bottom: 30px;
    box-shadow: 0 10px 30px rgba(0,0,0,0.18);
}

.hero h1 {
    color: white;
    font-size: 38px;
    font-weight: 800;
}

.hero p {
    color: #C4D0E5;
    font-size: 17px;
    line-height: 1.7;
}

/* METRIC CARDS */

.metric-card {
    background: linear-gradient(145deg, #1B2941, #172338);
    border: 1px solid #30415E;
    padding: 25px;
    border-radius: 17px;
    min-height: 140px;
    transition: 0.25s ease;
}

.metric-card:hover {
    border-color: #7189E8;
    transform: translateY(-4px);
    box-shadow: 0 8px 22px rgba(0,0,0,0.2);
}

.metric-title {
    color: #AAB8CC;
    font-size: 14px;
}

.metric-value {
    font-size: 34px;
    font-weight: 800;
    color: white;
    margin-top: 10px;
}

/* FEATURE CARDS */

.feature-card {
    background: linear-gradient(145deg, #1B2941, #172338);
    border: 1px solid #30415E;
    padding: 25px;
    border-radius: 17px;
    min-height: 150px;
    transition: 0.25s ease;
}

.feature-card:hover {
    border-color: #7189E8;
    transform: translateY(-3px);
}

.feature-card h3 {
    color: white;
    font-size: 23px;
}

.feature-card p {
    color: #AAB8CC;
    font-size: 16px;
    line-height: 1.6;
}

/* HEADINGS */

h1, h2, h3 {
    color: #F8FAFC;
    font-weight: 750;
}

/* BUTTONS */

div.stButton > button,
div.stDownloadButton > button {
    background: linear-gradient(100deg, #6258D9, #477CE5);
    color: white;
    border-radius: 11px;
    border: none;
    padding: 11px 18px;
    font-weight: 700;
    transition: 0.2s ease;
}

div.stButton > button:hover,
div.stDownloadButton > button:hover {
    background: linear-gradient(100deg, #7569ED, #5890F5);
    color: white;
    border: none;
    transform: translateY(-2px);
}

/* INPUT FIELDS */

.stTextInput input,
.stTextArea textarea,
.stDateInput input,
.stSelectbox div[data-baseweb="select"] {
    background: #172338;
    color: white;
    border-radius: 10px;
}

/* DATA TABLE */

[data-testid="stDataFrame"] {
    border: 1px solid #30415E;
    border-radius: 12px;
    overflow: hidden;
}

/* ALERTS */

[data-testid="stAlert"] {
    border-radius: 12px;
}

/* DIVIDERS */

hr {
    border-color: #30415E;
}

/* RESPONSIVE LAYOUT */

@media (max-width: 768px) {

    .block-container {
        padding: 1rem;
    }

    .hero {
        padding: 22px;
    }

    .hero h1 {
        font-size: 27px;
    }

    .metric-card {
        padding: 17px;
    }

    .metric-value {
        font-size: 27px;
    }
}

</style>
""", unsafe_allow_html=True)

# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.markdown("# 💼 CareerTrack AI")
    st.caption("YOUR PERSONAL CAREER COMPANION")

    st.divider()

    page = st.radio(
        "NAVIGATION",
        [
            "Dashboard",
            "Add Application",
            "My Applications",
            "AI Job Matcher",
            "Resume Analyzer",
            "Skill Gap Analysis"
        ]
    )

    st.divider()

    st.info(
        "Organize your job search, "
        "understand your skills and prepare for opportunities."
    )

# ==========================================
# SUCCESS MESSAGE
# ==========================================

if st.session_state.flash_message:
    st.success(st.session_state.flash_message)
    st.session_state.flash_message = None

# ==========================================
# APPLICATION STATISTICS
# ==========================================

total = len(applications)

interviews = sum(
    1 for app in applications
    if app["Status"] == "Interview"
)

offers = sum(
    1 for app in applications
    if app["Status"] == "Offer"
)

pending = sum(
    1 for app in applications
    if app["Status"] == "Applied"
)

# ==========================================
# DASHBOARD
# ==========================================

if page == "Dashboard":

    st.markdown("""
    <div class="hero">
        <h1>Welcome to CareerTrack AI 👋</h1>
        <p>
        Your intelligent career companion.
        Track applications, analyze job opportunities
        and discover the skills you need to grow.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("📊 Career Overview")

    c1, c2, c3, c4 = st.columns(4, gap="medium")

    metrics = [
        ("Total Applications", total),
        ("Interviews", interviews),
        ("Offers", offers),
        ("Pending Applications", pending)
    ]

    for col, (label, value) in zip(
        [c1, c2, c3, c4], metrics
    ):
        with col:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-title">{label}</div>
                <div class="metric-value">{value}</div>
            </div>
            """, unsafe_allow_html=True)

    st.write("")

    left, right = st.columns(2)

    with left:

        st.subheader("📈 Application Status")

        if applications:

            status_df = pd.DataFrame(applications)

            status_counts = (
                status_df["Status"]
                .value_counts()
                .reset_index()
            )

            status_counts.columns = ["Status", "Count"]

            fig = px.pie(
                status_counts,
                names="Status",
                values="Count",
                hole=0.55,
                title="Application Distribution"
            )

            fig.update_layout(
                paper_bgcolor="#172338",
                plot_bgcolor="#172338",
                font_color="white"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        else:
            st.info(
                "Your application chart will appear "
                "after you add your first application."
            )

    with right:

        st.subheader("🚀 Career Tools")

        st.markdown("""
        <div class="feature-card">
            <h3>🤖 AI Job Matcher</h3>
            <p>Compare your resume with job descriptions.</p>
        </div>
        <br>
        <div class="feature-card">
            <h3>📄 Resume Analyzer</h3>
            <p>Extract skills and analyze your resume.</p>
        </div>
        <br>
        <div class="feature-card">
            <h3>🎯 Skill Gap Analysis</h3>
            <p>Discover skills you can work on next.</p>
        </div>
        """, unsafe_allow_html=True)

    st.divider()

    st.subheader("🕒 Recent Applications")

    if applications:

        recent_df = pd.DataFrame(applications)

        st.dataframe(
            recent_df.drop(columns=["ID"]).head(5),
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info(
            "No applications added yet. "
            "Use Add Application to get started."
        )

# ==========================================
# ADD APPLICATION
# ==========================================

elif page == "Add Application":

    st.title("➕ Add Job Application")

    st.write(
        "Record a job opportunity you have applied for."
    )

    with st.form("application_form"):

        company = st.text_input("Company Name")

        role = st.text_input("Job Role")

        location = st.text_input("Job Location")

        application_date = st.date_input(
            "Application Date",
            value=date.today()
        )

        status = st.selectbox(
            "Application Status",
            [
                "Applied",
                "Interview",
                "Offer",
                "Rejected",
                "Assessment"
            ]
        )

        job_link = st.text_input(
            "Job Posting URL (optional)"
        )

        notes = st.text_area("Notes (optional)")

        submitted = st.form_submit_button(
            "Save Application",
            use_container_width=True
        )

        if submitted:

            if not company.strip() or not role.strip():

                st.error(
                    "Please enter both company name and job role."
                )

            else:

                new_application = {
                    "Company": company.strip(),
                    "Role": role.strip(),
                    "Location": location.strip(),
                    "Date": application_date.strftime("%Y-%m-%d"),
                    "Status": status,
                    "Job Link": job_link.strip(),
                    "Notes": notes.strip()
                }

                add_application(new_application)

                st.session_state.flash_message = (
                    f"Application for {role} at {company} saved permanently!"
                )

                st.rerun()


# ==========================================
# MY APPLICATIONS
# ==========================================

elif page == "My Applications":

    st.title("📋 My Applications")

    if applications:

        df = pd.DataFrame(applications)

        st.subheader("📊 Application Records")

        st.dataframe(
            df.drop(columns=["ID"]),
            use_container_width=True,
            hide_index=True
        )

        csv = (
            df.drop(columns=["ID"])
            .to_csv(index=False)
            .encode("utf-8")
        )

        st.download_button(
            "⬇️ Download Applications CSV",
            data=csv,
            file_name="careertrack_applications.csv",
            mime="text/csv"
        )

        st.divider()

        # ----------------------------------
        # EDIT APPLICATION
        # ----------------------------------

        st.subheader("✏️ Edit Application")

        application_options = {
            f'{app["Company"]} - {app["Role"]} (ID: {app["ID"]})':
            app["ID"]
            for app in applications
        }

        selected_edit = st.selectbox(
            "Select application to edit",
            list(application_options.keys()),
            key="edit_application_select"
        )

        selected_id = application_options[selected_edit]

        selected_app = next(
            app for app in applications
            if app["ID"] == selected_id
        )

        with st.form("edit_application_form"):

            edit_company = st.text_input(
                "Company Name",
                value=selected_app["Company"]
            )

            edit_role = st.text_input(
                "Job Role",
                value=selected_app["Role"]
            )

            edit_location = st.text_input(
                "Job Location",
                value=selected_app["Location"] or ""
            )

            try:
                current_date = date.fromisoformat(
                    selected_app["Date"]
                )
            except (ValueError, TypeError):
                current_date = date.today()

            edit_date = st.date_input(
                "Application Date",
                value=current_date
            )

            statuses = [
                "Applied",
                "Interview",
                "Offer",
                "Rejected",
                "Assessment"
            ]

            current_status = selected_app["Status"]

            status_index = (
                statuses.index(current_status)
                if current_status in statuses
                else 0
            )

            edit_status = st.selectbox(
                "Application Status",
                statuses,
                index=status_index
            )

            edit_link = st.text_input(
                "Job Posting URL",
                value=selected_app["Job Link"] or ""
            )

            edit_notes = st.text_area(
                "Notes",
                value=selected_app["Notes"] or ""
            )

            update_clicked = st.form_submit_button(
                "💾 Update Application",
                use_container_width=True
            )

            if update_clicked:

                if not edit_company.strip() or not edit_role.strip():

                    st.error(
                        "Company name and job role are required."
                    )

                else:

                    updated_data = {
                        "Company": edit_company.strip(),
                        "Role": edit_role.strip(),
                        "Location": edit_location.strip(),
                        "Date": edit_date.strftime("%Y-%m-%d"),
                        "Status": edit_status,
                        "Job Link": edit_link.strip(),
                        "Notes": edit_notes.strip()
                    }

                    update_application(
                        selected_id,
                        updated_data
                    )

                    st.success(
                        "Application updated successfully!"
                    )

                    st.rerun()

        st.divider()

        # ----------------------------------
        # DELETE APPLICATION
        # ----------------------------------

        st.subheader("🗑️ Delete Application")

        delete_option = st.selectbox(
            "Select application to delete",
            list(application_options.keys()),
            key="delete_application_select"
        )

        delete_id = application_options[delete_option]

        confirm_delete = st.checkbox(
            "I confirm that I want to permanently delete this application.",
            key="confirm_delete"
        )

        if st.button(
            "🗑️ Delete Selected Application",
            disabled=not confirm_delete,
            use_container_width=True
        ):

            delete_application(delete_id)

            st.success(
                "Application deleted successfully!"
            )

            st.rerun()

        st.caption(
            "Deleted records cannot be recovered through this app."
        )

    else:

        st.info(
            "No applications available. "
            "Add your first job application."
        )

# ==========================================
# FUTURE AI MODULES
# ==========================================

elif page == "AI Job Matcher":

    st.title("🤖 AI Job Matcher")

    st.write(
        "Compare your resume with a job description "
        "and discover how closely your experience matches."
    )

    st.divider()

    st.subheader("📄 Upload Your Resume")

    uploaded_resume = st.file_uploader(
        "Upload PDF or DOCX Resume",
        type=["pdf", "docx"],
        key="matcher_resume"
    )

    st.divider()

    st.subheader("💼 Job Description")

    job_description = st.text_area(
        "Paste the complete job description here",
        height=250,
        placeholder=(
            "Example: We are looking for a Python Developer "
            "with knowledge of Python, SQL, Machine Learning, "
            "Pandas, NumPy and Scikit-learn..."
        )
    )

    st.write("")

    if st.button(
        "🚀 Analyze Job Match",
        use_container_width=True
    ):

        if uploaded_resume is None:

            st.error("Please upload your resume first.")

        elif not job_description.strip():

            st.error("Please enter a job description.")

        else:

            try:

                resume_text = extract_resume_text(
                    uploaded_resume
                )

                if not resume_text.strip():

                    st.error(
                        "No readable text found in your resume."
                    )

                else:

                    (
                        match_percentage,
                        matched_skills,
                        missing_skills,
                        resume_skills,
                        job_skills
                    ) = calculate_job_match(
                        resume_text,
                        job_description
                    )

                    st.divider()

                    st.subheader("📊 Job Match Results")

                    col1, col2 = st.columns(2)

                    with col1:

                        st.metric(
                            "Resume Match Score",
                            f"{match_percentage}%"
                        )

                        st.progress(
                            min(match_percentage / 100, 1.0)
                        )

                    with col2:

                        st.metric(
                            "Required Skills Found",
                            f"{len(matched_skills)}/{len(job_skills)}"
                        )

                    st.divider()

                    st.subheader("✅ Matching Skills")

                    if matched_skills:

                        st.success(
                            f"{len(matched_skills)} matching skills found."
                        )

                        for skill in matched_skills:
                            st.markdown(f"- ✅ {skill}")

                    else:

                        st.info(
                            "No matching skills were detected "
                            "from the current skill list."
                        )

                    st.divider()

                    st.subheader("🎯 Skills to Develop")

                    if missing_skills:

                        st.warning(
                            f"{len(missing_skills)} skills "
                            "from the job description were not "
                            "detected in your resume."
                        )

                        for skill in missing_skills:
                            st.markdown(f"- 📌 {skill}")

                    else:

                        st.success(
                            "All detected job skills are also "
                            "present in your resume."
                        )

                    st.divider()

                    st.subheader("💡 Improvement Suggestions")

                    if missing_skills:

                        st.write(
                            "Consider developing these skills "
                            "through coursework and practical projects:"
                        )

                        for skill in missing_skills:
                            st.markdown(
                                f"- Learn and practise **{skill}**."
                            )

                        st.info(
                            "Only include skills in your resume "
                            "when you genuinely have them."
                        )

                    else:

                        st.write(
                            "Continue building practical projects "
                            "and demonstrating your existing skills."
                        )

                    st.divider()

                    st.caption(
                        "Note: The match percentage measures text "
                        "similarity using TF-IDF and cosine similarity. "
                        "It is not a measure of actual job eligibility, "
                        "professional ability, or interview probability. "
                        "Skill detection is keyword-based."
                    )

            except Exception as e:

                st.error(
                    f"Unable to calculate job match: {str(e)}"
                )

elif page == "Resume Analyzer":

    st.title("📄 AI Resume Analyzer")

    st.write(
        "Upload your resume to extract information "
        "and identify your technical skills."
    )

    st.divider()

    uploaded_file = st.file_uploader(
        "Upload Your Resume",
        type=["pdf", "docx"],
        help="Supported formats: PDF and DOCX"
    )

    if uploaded_file is not None:

        st.success(f"Uploaded: {uploaded_file.name}")

        if st.button(
            "🔍 Analyze My Resume",
            use_container_width=True
        ):

            try:

                resume_text = extract_resume_text(uploaded_file)

                if not resume_text.strip():

                    st.error(
                        "No readable text found. "
                        "Please upload a text-based PDF or DOCX file."
                    )

                else:

                    skills = detect_resume_skills(resume_text)

                    word_count = len(resume_text.split())

                    st.divider()

                    st.subheader("📊 Resume Overview")

                    c1, c2, c3 = st.columns(3)

                    with c1:
                        st.metric(
                            "Total Words",
                            word_count
                        )

                    with c2:
                        st.metric(
                            "Skills Found",
                            len(skills)
                        )

                    with c3:
                        st.metric(
                            "File Type",
                            uploaded_file.name.split(".")[-1].upper()
                        )

                    st.divider()

                    st.subheader("💡 Detected Skills")

                    if skills:

                        st.success(
                            f"Found {len(skills)} skills in your resume."
                        )

                        skill_columns = st.columns(3)

                        for index, skill in enumerate(skills):

                            with skill_columns[index % 3]:
                                st.markdown(f"✅ **{skill}**")

                    else:

                        st.warning(
                            "No matching skills were detected. "
                            "Try uploading a resume with readable text."
                        )

                    st.divider()

                    st.subheader("📃 Extracted Resume Text")

                    with st.expander("View Resume Text"):

                        st.text_area(
                            "Extracted Content",
                            value=resume_text,
                            height=300
                        )

                    st.download_button(
                        "⬇️ Download Extracted Resume Text",
                        data=resume_text,
                        file_name="extracted_resume.txt",
                        mime="text/plain"
                    )

                    st.caption(
                        "This is a basic keyword-based skill analysis. "
                        "It does not verify skill proficiency or guarantee "
                        "job eligibility."
                    )

            except Exception as e:

                st.error(
                    f"Unable to analyze resume: {str(e)}"
                )


elif page == "Skill Gap Analysis":

    st.title("🎯 AI Skill Gap Analysis")

    st.write(
        "Discover which skills you already have "
        "and which skills you need to develop for your target job."
    )

    st.divider()

    st.subheader("📄 Upload Your Resume")

    uploaded_resume = st.file_uploader(
        "Upload your PDF or DOCX resume",
        type=["pdf", "docx"],
        key="skill_gap_resume"
    )

    st.divider()

    st.subheader("💼 Target Job Description")

    job_description = st.text_area(
        "Paste the job description",
        height=220,
        placeholder=(
            "Paste the required skills and qualifications "
            "from your target job description..."
        ),
        key="skill_gap_description"
    )

    if st.button(
        "🎯 Analyze My Skill Gaps",
        use_container_width=True
    ):

        if uploaded_resume is None:

            st.error("Please upload your resume.")

        elif not job_description.strip():

            st.error("Please enter a job description.")

        else:

            try:

                resume_text = extract_resume_text(
                    uploaded_resume
                )

                if not resume_text.strip():

                    st.error(
                        "No readable text found in your resume."
                    )

                else:

                    resume_skills = detect_resume_skills(
                        resume_text
                    )

                    required_skills = detect_resume_skills(
                        job_description
                    )

                    matched_skills = [
                        skill for skill in required_skills
                        if skill in resume_skills
                    ]

                    missing_skills = [
                        skill for skill in required_skills
                        if skill not in resume_skills
                    ]

                    total_required = len(required_skills)

                    if total_required > 0:

                        coverage = round(
                            len(matched_skills)
                            / total_required * 100,
                            2
                        )

                    else:

                        coverage = 0

                    st.divider()

                    st.subheader("📊 Skill Gap Overview")

                    c1, c2, c3 = st.columns(3)

                    with c1:
                        st.metric(
                            "Required Skills",
                            total_required
                        )

                    with c2:
                        st.metric(
                            "Skills You Have",
                            len(matched_skills)
                        )

                    with c3:
                        st.metric(
                            "Missing Skills",
                            len(missing_skills)
                        )

                    st.subheader("📈 Skill Coverage")

                    st.metric(
                        "Required Skill Coverage",
                        f"{coverage}%"
                    )

                    st.progress(coverage / 100)

                    st.divider()

                    # SKILL COMPARISON CHART

                    st.subheader("📊 Skills Comparison")

                    chart_data = pd.DataFrame({
                        "Category": [
                            "Available Skills",
                            "Missing Skills"
                        ],
                        "Count": [
                            len(matched_skills),
                            len(missing_skills)
                        ]
                    })

                    if total_required > 0:

                        fig = px.bar(
                            chart_data,
                            x="Category",
                            y="Count",
                            color="Category",
                            text="Count",
                            title="Your Skill Gap"
                        )

                        fig.update_layout(
                            paper_bgcolor="#172338",
                            plot_bgcolor="#172338",
                            font_color="white",
                            showlegend=False
                        )

                        st.plotly_chart(
                            fig,
                            use_container_width=True
                        )

                    st.divider()

                    # AVAILABLE SKILLS

                    st.subheader("✅ Skills You Already Have")

                    if matched_skills:

                        for skill in matched_skills:
                            st.markdown(f"- ✅ **{skill}**")

                    else:

                        st.info(
                            "No matching required skills "
                            "were detected in your resume."
                        )

                    st.divider()

                    # MISSING SKILLS

                    st.subheader("📌 Skills to Develop")

                    if missing_skills:

                        for skill in missing_skills:
                            st.markdown(f"- 📚 **{skill}**")

                    else:

                        st.success(
                            "All detected required skills "
                            "are present in your resume."
                        )

                    st.divider()

                    # LEARNING ROADMAP

                    st.subheader("🚀 Suggested Learning Roadmap")

                    if missing_skills:

                        for index, skill in enumerate(
                            missing_skills, start=1
                        ):

                            st.markdown(
                                f"**Priority {index}: {skill}**"
                            )

                            st.write(
                                f"Study the fundamentals of {skill}, "
                                f"then practise it through a small "
                                f"hands-on project."
                            )

                    else:

                        st.success(
                            "Continue strengthening your existing "
                            "skills through practical projects."
                        )

                    st.divider()

                    st.caption(
                        "This analysis uses keyword-based skill "
                        "detection. A missing skill means it was "
                        "not detected in the uploaded resume; "
                        "it does not prove that you lack that skill."
                    )

            except Exception as e:

                st.error(
                    f"Skill gap analysis failed: {str(e)}"
                )


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.markdown(
    "<div style='text-align:center;color:#8292AC;'>"
    "CareerTrack AI | Build Your Career With Intelligence"
    "</div>",
    unsafe_allow_html=True
)
