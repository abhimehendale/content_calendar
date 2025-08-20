# 📌 Social Media Content Generator & Exporter

This app helps **social media managers** generate campaign ideas, captions, and hashtags with AI, manage clients, and export finalized content to **Google Sheets** or **CSV**.  

---

## 🚀 Features

- ✨ **Ideas & Captions**
  - Generate campaign themes, post ideas, captions, and hashtags.
  - **Clear** button to reset the editor.
  - **History tracking**: all generated sessions are stored; revisit and edit later.
  - Hashtags output in proper `#hashtag` format, ready to copy.

- 👥 **Clients**
  - Manage multiple client profiles.
  - Each client’s campaigns and exports are saved separately.

- 📤 **Export**
  - Export posts to **Google Sheets** (preferred) or download as CSV.
  - Select saved **history sessions** or current editor content.
  - Choose an existing spreadsheet by **pasting its URL or ID** (recommended to avoid Drive quota issues).
  - Success message + direct link to open the exported spreadsheet.

- 🛠️ **Google Service Account Integration**
  - Supports `.env`-based permanent setup.
  - Or paste a Base64 service account key into the UI for one-time use.
  - Exports into monthly tabs (`ClientName_YYYY_MM`).

---

## ⚙️ Setup Instructions

### 1. Clone the repository

```bash
git clone https://github.com/your-username/social-media-ai-app.git
cd social-media-ai-app
```

### 2. Create virtual environment & install dependencies

```bash
python3 -m venv .venv
source .venv/bin/activate  # macOS/Linux
.venv\Scripts\activate     # Windows

pip install -r requirements.txt
```

### 3. Configure environment variables

Create a `.env` file in the root folder:

```env
OPENAI_API_KEY=your-openai-key
DATABASE_URL=sqlite:///app.db

# Optional: put your service account in base64 here
GOOGLE_SERVICE_ACCOUNT_JSON_B64=your-base64-key
```

👉 To get Base64 of your JSON file:

```bash
base64 -i service_account.json | pbcopy   # macOS
base64 service_account.json | clip        # Windows (Git Bash)
```

Paste the result into `.env`.

### 4. Run the app

```bash
streamlit run streamlit_app.py
```

---

## 🔑 Google Sheets Setup

1. Create a **Google Cloud project** and enable:
   - Google Sheets API
   - Google Drive API
2. Create a **service account** and download the JSON key.
3. Convert it to Base64 and set `GOOGLE_SERVICE_ACCOUNT_JSON_B64` in `.env`.
4. In the Export page, you will see the **service account email**.  
   Share your target Google Sheet with this email as **Editor**.
5. Paste the sheet **URL or ID** into the Export page → Done ✅

⚠️ If you don’t provide a sheet, the app tries to create one owned by the service account (may fail if its Drive quota is full).

---

## 📂 Project Structure

```
.
├── core/
│   ├── db.py               # Database setup
│   ├── models.py           # SQLModel models
│   ├── export/
│   │   └── sheets.py       # Google Sheets export logic
│   └── config.py           # Environment config
├── pages/
│   ├── 01_Clients.py       # Manage clients
│   ├── 02_Ideas&Captions.py # Generate ideas & captions
│   └── 03_Export.py        # Export page
├── streamlit_app.py        # Main entrypoint
├── requirements.txt
└── README.md
```

---

## 💾 Database

- Uses **SQLite** by default (`app.db`).
- Each generated session (ideas, captions, hashtags) is stored and can be revisited.

---

## 🛡️ Notes

- The app never sends your service account key to anyone — it stays local.
- CSV export is available as fallback if Sheets is not configured.
- Use a dedicated service account for safety, not your personal Google account.

---

## ✅ Roadmap (Future Enhancements)

- 🔍 Search through past campaigns.
- 📊 Analytics dashboard (likes, reach, engagement).
- 🧹 Service account cleanup utility (delete old service-owned sheets).
- 🧠 Fine-tuned AI models for industry-specific captions.

---

## 👩‍💻 Author

Built for **social media managers** who want to save time and boost productivity with AI.
