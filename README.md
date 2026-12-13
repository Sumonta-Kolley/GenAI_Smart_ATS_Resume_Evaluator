<div align="center">
 
# 🎯 Smart ATS: Resume Evaluator
 
### Paste a job description, upload your resume as a PDF, and let Google Gemini score the match, spot missing keywords and suggest how to improve your profile.
 
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Web%20App-FF4B4B?logo=streamlit&logoColor=white)
![Gemini](https://img.shields.io/badge/Google-Gemini%20AI-4285F4?logo=googlegemini&logoColor=white)
![PDF](https://img.shields.io/badge/Input-PDF%20Resume-C0392B)
![Output](https://img.shields.io/badge/Output-Structured%20JSON-2E8B57)
 
</div>
 
---
 
## 📑 Table of Contents
 
- [✨ Features](#-features)
- [🧭 How It Works](#-how-it-works)
- [🧰 Tech Stack](#-tech-stack)
- [📂 Project Structure](#-project-structure)
- [📊 Understanding the Results](#-understanding-the-results)
- [🚀 Getting Started (Step by Step)](#-getting-started-step-by-step)
- [🧪 How to Use the App](#-how-to-use-the-app)
- [💡 Tips for Better Results](#-tips-for-better-results)
- [⚙️ Customising the Project](#️-customising-the-project)
- [🧯 Troubleshooting](#-troubleshooting)
- [🔒 Privacy and Responsible Use](#-privacy-and-responsible-use)
- [📌 Known Limitations](#-known-limitations)
- [🗺️ Ideas for Improvement](#️-ideas-for-improvement)
- [📄 License](#-license)
 
---
 
## ✨ Features
 
| | Feature | Description |
|---|---|---|
| 📋 | **Job description input** | Paste any job description into a text box. |
| 📄 | **PDF resume upload** | Upload a text-based PDF. The app reads every page and shows a preview of the extracted text. |
| 🎯 | **JD match score** | Gemini gives a match percentage between 0 and 100. |
| 🏷️ | **Missing keywords** | Skills and keywords from the job description that your resume lacks, shown as tags. |
| 📝 | **Profile summary** | A short evaluation with concrete suggestions to improve your resume. |
| 🚦 | **Colour-coded tiers** | Strong, Moderate or Needs Alignment, so you see the result at a glance. |
| ⬇️ | **Downloadable report** | Save the evaluation as a `.json` file. |
| 🛡️ | **Friendly checks** | Clear messages for password-protected PDFs, scanned PDFs, missing text and API errors. |
| 🔁 | **Reset button** | Clears the job description and previous results in one click. |
 
---
 
## 🧭 How It Works
 
```mermaid
flowchart LR
    R["📄 Resume PDF"] --> X["PyPDF2<br/>extract text"]
    J["📋 Job description"] --> P["Build ATS prompt"]
    X --> P
    P --> G["🤖 Google Gemini<br/>(JSON response)"]
    G --> PA["Parse and validate JSON"]
    PA --> UI["📊 Score + missing keywords<br/>+ summary + download"]
```
 
1. **Read the resume.** PyPDF2 pulls the text from every page of your PDF.
2. **Build the prompt.** The app puts your resume text and the job description into a prompt that asks Gemini to act as an ATS specialist.
3. **Ask Gemini for JSON.** The request asks for a strict JSON answer with three fields: `JD Match`, `MissingKeywords` and `Profile Summary`. A low temperature (`0.3`) keeps the answers more consistent.
4. **Clean up the answer.** The app handles replies wrapped in code fences, converts the score to a number between 0 and 100, and falls back to showing the raw reply if the JSON can't be read.
5. **Show the report.** The score, tier, keyword tags and summary appear on screen, with a download button.
 
---
 
## 🧰 Tech Stack
 
| Tool | Used for |
|---|---|
| **Python** | Application logic |
| **Streamlit** | Web interface, file upload, buttons and downloads |
| **PyPDF2** | Reading text from PDF resumes |
| **google-genai** | Calling Google Gemini |
| **python-dotenv** | Loading the API key from `.env` |
 
---
 
## 📂 Project Structure
 
```text
smart-ats-resume-evaluator/
├── app.py               # 🖥️ The whole Streamlit application
├── requirements.txt     # 📋 Dependencies
├── .env                 # 🔑 Your API key (create this yourself, never upload it)
├── .gitignore           # 🚫 Keeps .env out of GitHub
├── LICENSE              # 📄 MIT License
└── README.md
```
 
> 📝 If your Python file has a different name (for example `app_a0d738.py`), rename it to `app.py` to match the run command below.
 
---
 
## 📊 Understanding the Results
 
### The match score and tiers
 
| Score | Tier | Colour | What it suggests |
|---|---|---|---|
| **75% – 100%** | Strong Match | 🟢 Green | Your resume already covers most of what the job asks for. |
| **50% – 74%** | Moderate Match | 🟠 Amber | A fair fit. Adding missing keywords and evidence could help. |
| **0% – 49%** | Needs Alignment | 🔴 Red | Large gaps. Consider tailoring the resume, or whether the role is the right target. |
 
### What Gemini returns
 
```json
{
  "JD Match": "72%",
  "MissingKeywords": ["Docker", "CI/CD", "REST APIs"],
  "Profile Summary": "A concise evaluation with concrete improvement suggestions."
}
```
 
| Field | Meaning |
|---|---|
| `JD Match` | The estimated match, shown as a percentage. |
| `MissingKeywords` | Skills or terms in the job description that the resume doesn't mention. |
| `Profile Summary` | Plain-language feedback and suggestions. |
 
> ⚠️ The score is an **AI estimate**, not the result of a real company's hiring software. See [Known Limitations](#-known-limitations).
 
---
 
## 🚀 Getting Started (Step by Step)
 
### ✅ Prerequisites
 
- **Python 3.10 or newer**
- **pip**
- A **Gemini API key** from [Google AI Studio](https://aistudio.google.com/app/apikey)
 
---
 
### Step 1 · Get the project
 
```bash
git clone <your-repository-url>
cd smart-ats-resume-evaluator
```
 
Or download the ZIP and extract it.
 
---
 
### Step 2 · Create a virtual environment
 
**Windows (PowerShell)**
 
```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```
 
**macOS / Linux**
 
```bash
python3 -m venv .venv
source .venv/bin/activate
```
 
✅ You should see `(.venv)` at the start of your prompt.
 
---
 
### Step 3 · Install dependencies
 
Create a file named `requirements.txt` with these lines:
 
```text
streamlit
PyPDF2
google-genai
python-dotenv
```
 
Then install:
 
```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```
 
> The app uses newer Streamlit features (`st.html` and `width="stretch"` on buttons), so use a **recent Streamlit version**. If you see errors about these, run `pip install --upgrade streamlit`.
 
---
 
### Step 4 · Add your API key 🔑
 
Create a file named **`.env`** in the same folder as `app.py` with this:
 
```env
GEMINI_API_KEY=your_api_key_here
GEMINI_MODEL=gemini-3.5-flash
```
 
- You can use `GOOGLE_API_KEY` instead of `GEMINI_API_KEY`. The app accepts either.
- `GEMINI_MODEL` is optional. If you leave it out, the app uses its built-in default. You can also change the model inside the app's sidebar.
- No quotes and no spaces around `=`.
- The file name starts with a dot and has no other extension (not `.env.txt`).
 
> 🔒 **Never upload `.env` to GitHub.** Add it to `.gitignore` first (see the Troubleshooting section).
 
---
 
### Step 5 · Launch the app 🚀
 
```bash
streamlit run app.py
```
 
Open the URL Streamlit prints (usually **http://localhost:8501**).
 
> If `streamlit` isn't found, use `python -m streamlit run app.py`.
 
---
 
## 🧪 How to Use the App
 
1. **Check the banner** at the top. It shows whether the API key is found, which model is selected and the name of your uploaded PDF.
2. **Paste the job description** in the left box. A character counter shows how much you've entered.
3. **Upload your resume** (PDF) on the right. A green box confirms how many pages and characters were read. Open **Preview Extracted Resume Text** to check that the text came through correctly.
4. Click **🚀 Analyze Resume Match**. Wait a few seconds.
5. **Read the report:** the score and tier, the missing keywords and the profile summary.
6. Click **⬇️ Download Report (.json)** to save it, or open **View Structured JSON Output** to see the raw data.
7. Use **🗑️ Reset** to clear the job description and results before trying another role.
 
**Sidebar:** change the Gemini model name and see the scoring guide.
 
---
 
## 💡 Tips for Better Results
 
- 📝 **Paste the full job description**, including requirements and responsibilities, not just the title.
- 📄 **Use a text-based PDF.** If you can select and copy text in your PDF, it will work. A scanned photo of a resume will not.
- 👀 **Check the text preview.** If the preview looks scrambled, your resume layout (columns, tables, icons) may confuse automatic readers, and real ATS software too.
- 🏷️ **Use missing keywords honestly.** Add a keyword only if you genuinely have that skill, and show it with real projects or experience.
- 🔁 **Run it more than once.** AI scores can vary a little between runs, so look at the overall pattern.
- 🎯 **Tailor per role.** Save one resume version for each type of job you apply to.
 
---
 
## ⚙️ Customising the Project
 
| What to change | Where |
|---|---|
| **Gemini model** | `GEMINI_MODEL` in `.env`, or the sidebar field in the app |
| **Answer consistency** | `temperature=0.3` in `get_gemini_response()` (lower is steadier) |
| **The ATS prompt** | `build_ats_prompt()`. For example, change the expertise list to suit non-technical jobs. |
| **Score tiers** | `score_palette()` (thresholds 75 and 50) and the guide text in `render_sidebar()` |
| **Colours** | The `THEME` dictionary at the top of the file |
| **Preview length** | `extracted_text[:2500]` |
 
---
 
## 🧯 Troubleshooting
 
| Problem | Fix |
|---|---|
| Banner says **API Key Missing** | Create `.env` next to `app.py` with `GEMINI_API_KEY=...`, make sure it isn't named `.env.txt`, then restart the app. |
| "API key is missing" error when analysing | Same fix as above. |
| "Gemini error: ..." with `API key not valid` | Copy a fresh key from Google AI Studio and check for extra spaces or quotes. |
| "Gemini error: ..." mentioning the model | The model name may not be available to you. Change it in the sidebar or in `.env`. |
| Quota or rate-limit error | Wait a minute and try again, or check your usage limits in Google AI Studio. |
| "No extractable text was found in this PDF" | The PDF is a scanned image. Export your resume as a text PDF from Word or Google Docs. |
| "This PDF is password-protected" | Remove the password and upload an unlocked copy. |
| Extracted text looks jumbled | Your resume uses columns, tables or graphics. Try a simpler single-column layout. |
| "Could not parse structured JSON from Gemini" | The app shows the raw reply instead. Click **Analyze** again. |
| `ModuleNotFoundError` | Activate your virtual environment and run `pip install -r requirements.txt`. |
| Errors about `st.html` or `width="stretch"` | Your Streamlit is too old. Run `pip install --upgrade streamlit`. |
| `streamlit` not recognised | Use `python -m streamlit run app.py`. |
 
### Keep your key private (`.gitignore`)
 
Create a `.gitignore` file containing:
 
```text
.venv/
__pycache__/
*.pyc
.env
```
 
---
 
## 🔒 Privacy and Responsible Use
 
- 📤 **Your resume text and the job description are sent to Google's Gemini service** to produce the evaluation. A resume often contains your name, phone number and email, so only use the app if you're comfortable with that.
- 🙈 The app does not save your resume. Results stay in your browser session, and the downloaded report contains only the score, keywords and summary, not your resume text.
- 🚫 Don't upload other people's resumes without their permission.
- ⚖️ Don't use this score as the only basis for hiring decisions. AI estimates can be wrong and biased.
 
---
 
## 📌 Known Limitations
 
- 🤖 **It's an AI opinion, not a real ATS.** Companies use different systems with their own rules. A high score here doesn't guarantee a high score elsewhere.
- 🎲 **Scores can change between runs**, even for the same resume and job description.
- 💻 **Tuned for technical roles.** The prompt lists software engineering, data science, data analytics and big data. Results for other fields may be less accurate.
- 📄 **PDF only.** Word documents and scanned images aren't supported.
- 🔤 **Plain text only.** Formatting, layout and design aren't evaluated, so the tool can't tell you how an ATS would handle your resume's layout.
- 🌐 **Needs an internet connection** and a valid Gemini API key.
- 🟢 **"API Ready" only means a key exists.** The banner doesn't check that the key actually works.
- 📚 **PyPDF2 is no longer actively developed.** Its work continues in the `pypdf` package (see Ideas below).
- 🎓 This is a learning project, not a professional recruitment tool.
 
---
 
## 🗺️ Ideas for Improvement
 
- [ ] Switch from `PyPDF2` to its successor, `pypdf`
- [ ] Support Word (`.docx`) resumes
- [ ] Add a section-by-section check (skills, experience, education)
- [ ] Compare several resume versions against one job description
- [ ] Save past evaluations and show a score history
- [ ] Add a downloadable PDF report
- [ ] Highlight where each matched keyword appears in the resume
- [ ] Add a "rewrite my summary" feature using the missing keywords
- [ ] Deploy on Streamlit Community Cloud (store the API key as a secret)
 
---
 
## 📄 License
 
This project is licensed under the [MIT License](LICENSE).
 
---
 
<div align="center">
 
**Built for learning 🎓 · Powered by Streamlit 🎈 and Google Gemini ✨ · Tailor smarter, apply better 🎯**
 
⭐ If this project helped you, consider giving it a star!
 
</div>
 
