from fastapi import FastAPI,UploadFile,File,Form
import pdfplumber
app=FastAPI()
SKILLS_DB = [
    "python", "sql", "machine learning", "deep learning",
    "data analysis", "excel", "power bi", "tableau",
    "communication", "teamwork", "fastapi", "docker",
    "nlp", "pandas", "numpy"
]
@app.get("/")
def home():
    return {"message":"Resume analyzer is running"}
def extract_skills(text):
    text=text.lower()
    found_skills=[]
    for skill in SKILLS_DB:
        if skill in text:
            found_skills.append(skill)
    return found_skills
def generate_suggestions(missing_skills):
    suggestions=[]
    for skill in missing_skills:
        suggestions.append(f"Consider learning {skill} and adding it to your resume.")
    return suggestions

@app.post("/analyze")
async def analyze_resume(file:UploadFile=File(...),job_description: str= Form(...)):
    text=""
    with pdfplumber.open(file.file) as pdf:
        for page in pdf.pages:
            text+=page.extract_text() or ""

    #Extract skills

    resume_skills=extract_skills(text)
    jd_skills=extract_skills(job_description)

    #matching logic
    matched_skills=list(set(resume_skills) & set(jd_skills))
    missing_skills=list(set(jd_skills)-set(resume_skills))

    if len(jd_skills)>0:
        match_score=(len(matched_skills)/len(jd_skills))*100
    else:
        match_score=0
    suggestions=generate_suggestions(missing_skills)
    return {
        "resume_skills":resume_skills,
        "job_skills":jd_skills,
        "matched_skills":matched_skills,
        "missing_skills":missing_skills,
        "match_score":round(match_score,2),
        "suggestions":suggestions
    }

