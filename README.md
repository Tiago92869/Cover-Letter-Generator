# AI Cover Letter Generator

A modern, privacy-friendly desktop application for generating tailored cover letters using AI. Designed for developers and job seekers who want fast, high-quality, and customizable cover letters with full control over their data.

---

## Table of Contents
- [Features](#features)
- [Getting Started](#getting-started)
- [How to Use](#how-to-use)
- [Configuration & Storage Files](#configuration--storage-files)
- [API Key Setup](#api-key-setup)
- [Adding New Themes (Templates)](#adding-new-themes-templates)
- [Tips & Best Practices](#tips--best-practices)
- [Screenshots](#screenshots)

---

## Features
- Paste any job description and generate a tailored cover letter in seconds
- Add custom notes (e.g., Company, Recipient, special instructions)
- Choose from multiple visual templates (themes) for PDF export
- Add and manage your projects (tech stack, summary) via UI or JSON
- Refine and revise generated letters with AI
- Download as PDF
- All personal data stored locally (never sent to a server)

---

## Getting Started
1. **Clone or download this repository**
2. **Install Python 3.10+** and dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. **Run the application:**
   ```bash
   python run.py
   ```

---

## How to Use

### 1. Input Tab
- **Job Description:** Paste the full job description from any job posting.
- **Notes:** Add custom instructions, or specify the Company and Recipient (e.g., `Company: Example Corp\nRecipient: Jane Doe`).
- **Separator Line Color:** Pick a color for the template's separator line (accepts hex or color names).
- **Generate Letter:** Click to create your cover letter.

### 2. Templates Tab
- **Choose Template:** Select a visual style for your cover letter. (See [Adding New Themes](#adding-new-themes-templates) to add your own.)
- **Projects:** Add your projects (name, tech stack, summary) to personalize your letter. Projects can be added via the UI or directly in the JSON file (see [Configuration & Storage Files](#configuration--storage-files)).

### 3. Settings Tab
- **API Key:** Enter your OpenAI API key. The key is stored securely in your system's credential manager and never saved in plain text.

### 4. Refine & Download
- **Refine Letter:** After generation, request changes or improvements using the "Refine your letter" prompt.
- **Download PDF:** Save your finished cover letter as a PDF.

---

## Configuration & Storage Files
All user data is stored locally in the `app/storage/` folder. You can edit these files directly for advanced customization:

- **default_profile.json**: Your name, contact info, and location. _Update this with your real details._
- **candidate_background.md**: A short narrative about your background, experience, and skills. _Update with your own story._
- **github_projects.json**: List of your projects (name, tech stack, summary). _Add via UI or edit directly._
- **prompt_context.json**: Contains "must include" points and important writing rules for the AI. _Customize to guide the letter's tone and content._

**Example structure:**
```json
// default_profile.json
{
  "name": "Alex Carter",
  "email": "alex.carter@example.com",
  "phone": "+1 (555) 010-2048",
  "location": "Toronto M5V 2T6"
}
```

---

## API Key Setup
- Go to the **Settings** tab
- Paste your OpenAI API key (starts with `sk-...`)
- Click **Save Key**
- The key is stored securely and never written to disk in plain text

---

## Adding New Themes (Templates)
- Visual templates are stored in: `app/templates/`
- To add a new theme:
  1. Create a new HTML file in `app/templates/` (e.g., `my_theme_cover_letter.html`)
  2. Follow the structure of existing templates (Jinja2 syntax)
  3. Restart the app; your theme will appear in the Templates dropdown
- **Note:** Adding new templates currently requires editing code/files; there is no UI for this yet.

---

## Tips & Best Practices
- **Job Description:** Paste the full text from the job posting. The AI will extract relevant details.
- **Notes:** Use for specifying Company, Recipient, or any special instructions (e.g., `Company: Acme Inc\nRecipient: John Smith`).
- **Projects:** Add via UI or directly in `github_projects.json` for more control.
- **Privacy:** All your data stays on your device. No information is sent to any server except the job description and context sent to OpenAI for letter generation.

---

## Screenshots

### Main Page
![Main Page](images/MainPage.png)

### Templates Tab
![Templates Tab](images/TemplatesPage.png)

### Settings Tab
![Settings Tab](images/Settings.png)

### Input Tab
![Input Tab](images/InputPage.png)

### Generated Cover Letter
![Generated Cover Letter](images/CoverLetterGenerated.png)

---