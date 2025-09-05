import re
import pdfplumber, docx

def extract_text(file):
    if file.name.endswith(".pdf"):
        text = ""
        with pdfplumber.open(file) as pdf:
            for page in pdf.pages:
                text += page.extract_text() or ""
        return text
    elif file.name.endswith(".docx"):
        doc = docx.Document(file)
        return "\n".join([p.text for p in doc.paragraphs])
    return ""

def extract_section(text, section_headers, stop_headers=None):
    if stop_headers is None:
        stop_headers = ["PROJECTS", "EXPERIENCE", "CERTIFICATIONS", "EDUCATION", "SKILLS"]

    # Regex to capture section until a stop header or end of text
    pattern = rf"({'|'.join(section_headers)})(.*?)(?=(?:{'|'.join(stop_headers)})|$)"
    match = re.search(pattern, text, re.DOTALL | re.IGNORECASE)

    return match.group(2).strip() if match else ""

def clean_skills(skills_text):
    if not skills_text:
        return ""

    cleaned = re.sub(r"[|•\n;/]", ",", skills_text)
    cleaned = re.sub(r"\s+", " ", cleaned)
    parts = [s.strip() for s in cleaned.split(",") if s.strip()]
    return ", ".join(parts)

def clean_multiline(section_text):
    if not section_text:
        return ""
    lines = re.split(r"[\n•\-]", section_text)
    cleaned = [ln.strip(" :–-") for ln in lines if ln.strip()]
    return "\n".join(cleaned)

def extract_projects(text):
    """
    Extract only project titles (first line before description or 'View Project').
    """
    section = extract_section(
        text,
        ["PROJECTS"],
        ["EXPERIENCE", "CERTIFICATIONS", "EDUCATION", "SKILLS"]
    )
    if not section:
        return []

    # Regex to match project titles
    project_titles = re.findall(
        r"(^[A-Z][\w\s\-\+&:]+?)(?=\n|View Project)",
        section,
        re.MULTILINE
    )

    # Clean and strip
    projects = [p.strip() for p in project_titles if p.strip()]
    return projects

def parse_resume(file):
    text = extract_text(file)

    name = text.split("\n")[0].strip() if text else ""
    email = re.search(r'\S+@\S+', text)
    phone = re.search(r'\+?\d[\d\-\s]{8,}\d', text)

    # Extract sections
    raw_skills = extract_section(text, ["SKILLS", "TECHNICAL SKILLS", "TOOLS"])
    raw_experience = extract_section(text, ["EXPERIENCE", "WORK EXPERIENCE", "EMPLOYMENT HISTORY"])
    raw_education = extract_section(text, ["EDUCATION", "QUALIFICATIONS", "ACADEMIC BACKGROUND"])
    raw_projects = extract_projects(text)

    # Clean sections
    skills = clean_skills(raw_skills)

    # Education → first meaningful line
    education = "Not found"
    if raw_education:
        first_line = raw_education.split("\n")[0].strip()
        year_match = re.search(r"\b(20\d{2})\b", raw_education)
        education = f"{first_line} ({year_match.group(0)})" if year_match else first_line

    # Experience → first role only
    experience = "Not found"
    if raw_experience:
        lines = [l.strip() for l in raw_experience.split("\n") if l.strip()]
        experience = lines[0] if lines else "Not found"

    # Projects → one-liners
    projects = raw_projects if raw_projects else []

    return {
        "name": name,
        "email": email.group(0) if email else "",
        "phone": phone.group(0) if phone else "",
        "skills": skills,
        "experience": experience,
        "education": education,
        "projects": projects,
    }
