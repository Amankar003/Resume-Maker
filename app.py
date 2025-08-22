import streamlit as st
from fpdf import FPDF
import tempfile
import base64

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
            self.cell(5)
            self.multi_cell(0, 8, f"- {item}")

# ------------------- Streamlit UI -------------------
st.title("📝 ATS-Friendly Resume Generator with Preview")

# ----- User Inputs -----
with st.form("resume_form"):
    name = st.text_input("Full Name")
    email = st.text_input("Email")
    phone = st.text_input("Phone")
    linkedin = st.text_input("LinkedIn URL")
    github = st.text_input("GitHub URL")
    portfolio = st.text_input("Portfolio URL (optional)")
    summary = st.text_area("Professional Summary")
    skills = st.text_area("Skills (comma separated)").split(',')
    edu = st.text_area("Education (Degree, Institution, Year; separate entries with ;)").split(';')
    exp = st.text_area("Experience (Role, Company, Duration, Achievements; separate achievements with ,)").split(';')
    proj = st.text_area("Projects (Name - Description - Tech; separate entries with ;)").split(';')
    certs = st.text_area("Certifications (separate with ;)").split(';')
    langs = st.text_area("Languages Known (comma separated)").split(',')

    template_choice = st.selectbox("Choose Resume Template", 
        ["Select your template", "Classic Simple", "Modern Minimalist", "Professional Boxes", "Two-Column", "Creative ATS"])

    submitted = st.form_submit_button("Generate Resume")

if submitted:
    if template_choice == "Select your template":
        st.error("❌ Please select a valid template!")
        st.stop()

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
    pdf.multi_cell(0, 8, summary)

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
    st.markdown(f'<iframe src="data:application/pdf;base64,{base64_pdf}" width="700" height="800" type="application/pdf"></iframe>', unsafe_allow_html=True)

    # --- Download Button ---
    st.success("✅ Preview generated! Download if satisfied.")
    st.download_button(
        "📥 Download Resume",
        data=open(tmp_file.name, "rb"),
        file_name=f"{name}_Resume.pdf",
        mime="application/pdf"
    )