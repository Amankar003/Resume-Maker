import streamlit as st
from fpdf import FPDF
import tempfile
import base64
from transformers import pipeline
from streamlit_quill import st_quill

# ------------------- Hugging Face Small Model (Fast & Concise) -------------------
@st.cache_resource
def get_generator():
    return pipeline('text-generation', model='EleutherAI/gpt-neo-125M')

generator = get_generator()

def enhance_text(user_text):
    if user_text.strip() == "":
        return ""
    result = generator(
        f"Rewrite the following text professionally and ATS-friendly. Keep it concise:\n{user_text}",
        max_new_tokens=50,
        do_sample=False,
        temperature=0
    )
    return result[0]['generated_text'].strip()

# ------------------- PDF Resume Class -------------------
class ATSResume(FPDF):
    def header(self):
        self.set_font('Arial', 'B', 20)
        self.cell(0, 10, self.name, ln=True, align='C')
        self.ln(2)

    def section_title(self, title, template_style="Classic"):
        if template_style == "Classic":
            self.set_font('Arial', 'B', 14)
            self.set_text_color(0, 0, 128)
        elif template_style == "Modern":
            self.set_font('Helvetica', 'B', 13)
            self.set_text_color(0, 0, 0)
        elif template_style == "Boxes":
            self.set_font('Times', 'B', 14)
            self.set_fill_color(230, 230, 250)
            self.cell(0, 8, title, ln=True, fill=True)
            self.set_font('Times', '', 12)
            return
        elif template_style == "TwoColumn":
            self.set_font('Helvetica', 'B', 14)
            self.set_text_color(0, 0, 128)
        elif template_style == "Creative":
            self.set_font('Arial', 'B', 14)
            self.set_text_color(100, 0, 100)

        self.ln(5)
        self.cell(0, 8, title, ln=True)
        self.set_font('Arial', '', 12)
        self.set_text_color(0, 0, 0)

    def add_bullets(self, items):
        for item in items:
            if item.strip() != "":
                self.cell(5)
                self.multi_cell(0, 8, f"- {item.strip()}")

# ------------------- Streamlit UI -------------------
st.title("📝 ATS-Friendly Resume Generator with AI Enhancement & Live Edit")

# ----- User Inputs -----
with st.form("resume_form"):
    name = st.text_input("Full Name", "Aman Kumar")
    email = st.text_input("Email", "aman.kumar@example.com")
    phone = st.text_input("Phone", "+91-9876543210")
    linkedin = st.text_input("LinkedIn URL", "https://www.linkedin.com/in/amankumar")
    github = st.text_input("GitHub URL", "https://github.com/Amankar003")
    portfolio = st.text_input("Portfolio URL (optional)", "https://amanportfolio.com")

    summary_input = st.text_area("Professional Summary", "Data Scientist with 2+ years experience...")
    skills_input = st.text_area("Skills (comma separated)", "Python, Machine Learning, SQL")
    edu_input = st.text_area("Education (separate entries with ;)", "B.Tech in Computer Science, ABC University, 2023")
    exp_input = st.text_area("Experience (separate entries with ;)", "Data Science Intern, Tech Solutions, 6 months, Built predictive models")
    proj_input = st.text_area("Projects (separate entries with ;)", "Loan Prediction - Developed ML model - Python")
    certs_input = st.text_area("Certifications (separate with ;)", "AWS Certified ML")
    langs_input = st.text_area("Languages Known (comma separated)", "English, Hindi")

    template_choice = st.selectbox(
        "Choose Resume Template", 
        ["Select your template", "Classic Simple", "Modern Minimalist", "Professional Boxes", "Two-Column", "Creative ATS"]
    )

    # Submit button
    submitted = st.form_submit_button("Enhance & Generate PDF")

# ----- Handle Submission -----
if submitted:
    if template_choice == "Select your template":
        st.error("❌ Please select a valid template!")
        st.stop()

    # --- AI Enhancement ---
    summary = st_quill(enhance_text(summary_input), key="summary_editor")
    skills = [st_quill(enhance_text(s.strip()), key=f"skill_{i}") for i, s in enumerate(skills_input.split(',')) if s.strip()!=""]
    edu = [st_quill(e.strip(), key=f"edu_{i}") for i, e in enumerate(edu_input.split(';')) if e.strip()!=""]
    exp = [st_quill(enhance_text(e.strip()), key=f"exp_{i}") for i, e in enumerate(exp_input.split(';')) if e.strip()!=""]
    proj = [st_quill(enhance_text(p.strip()), key=f"proj_{i}") for i, p in enumerate(proj_input.split(';')) if p.strip()!=""]
    certs = [st_quill(c.strip(), key=f"cert_{i}") for i, c in enumerate(certs_input.split(';')) if c.strip()!=""]
    langs = [st_quill(l.strip(), key=f"lang_{i}") for i, l in enumerate(langs_input.split(',')) if l.strip()!=""]

    # --- Generate PDF ---
    pdf = ATSResume()
    pdf.name = name
    pdf.add_page()
    template_map = {
        "Classic Simple": "Classic",
        "Modern Minimalist": "Modern",
        "Professional Boxes": "Boxes",
        "Two-Column": "TwoColumn",
        "Creative ATS": "Creative"
    }
    template_style = template_map[template_choice]

    # --- Contact ---
    pdf.section_title("Contact", template_style)
    pdf.cell(0, 8, f"Email: {email}", ln=True)
    pdf.cell(0, 8, f"Phone: {phone}", ln=True)
    pdf.cell(0, 8, f"LinkedIn: {linkedin}", ln=True)
    pdf.cell(0, 8, f"GitHub: {github}", ln=True)
    if portfolio.strip() != "":
        pdf.cell(0, 8, f"Portfolio: {portfolio}", ln=True)

    # --- Summary ---
    pdf.section_title("Professional Summary", template_style)
    pdf.add_bullets([summary])

    # --- Skills ---
    pdf.section_title("Skills", template_style)
    pdf.add_bullets(skills)

    # --- Education ---
    pdf.section_title("Education", template_style)
    pdf.add_bullets(edu)

    # --- Experience ---
    pdf.section_title("Experience", template_style)
    pdf.add_bullets(exp)

    # --- Projects ---
    pdf.section_title("Projects", template_style)
    pdf.add_bullets(proj)

    # --- Certifications ---
    if certs:
        pdf.section_title("Certifications", template_style)
        pdf.add_bullets(certs)

    # --- Languages ---
    pdf.section_title("Languages", template_style)
    pdf.add_bullets(langs)

    # --- Save PDF to temporary file ---
    tmp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
    pdf.output(tmp_file.name)

    # --- Show PDF in Streamlit ---
    with open(tmp_file.name, "rb") as f:
        base64_pdf = base64.b64encode(f.read()).decode('utf-8')
    st.markdown(
        f'<iframe src="data:application/pdf;base64,{base64_pdf}" width="700" height="800" type="application/pdf"></iframe>',
        unsafe_allow_html=True
    )

    # --- Download Button ---
    st.success("✅ Preview generated! Download if satisfied.")
    st.download_button(
        "📥 Download Resume",
        data=open(tmp_file.name, "rb"),
        file_name=f"{name}_Resume.pdf",
        mime="application/pdf"
    )
