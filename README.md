# 🎓 TrackMyPlacement

A full-stack campus placement tracking web application designed in **Figma** and built with **Python, Streamlit, and SQLite**. It helps final-year students organize job applications, monitor upcoming test/interview deadlines, and visualize placement progress in one clean dashboard.

🔗 **Live Demo:** `[PASTE_YOUR_LIVE_STREAMLIT_URL_HERE]`

---

## ✨ Key Features

- **Home Dashboard:** Real-time KPI summary cards (*Total Applied, In Progress, Offers, Rejected*), an upcoming deadlines list, and an interactive status breakdown bar chart.
- **Add New Application:** Validated two-column form to log company name, job role, package (LPA), application status, applied date, next deadline, and preparation notes.
- **All Applications Table:** Live search by company/role/notes, status dropdown filtering, color-coded status pills, inline full-record editing, and safe two-step delete confirmation.
- **Secure SQLite Backend:** Persistent relational storage using parameterized SQL queries (`?` placeholders) to prevent SQL injection attacks.

---

## 🛠️ Tech Stack

| Layer | Technology |
| :--- | :--- |
| **UI/UX Design** | Figma (Wireframes, High-Fidelity UI & Interactive Prototype) |
| **Frontend Web App** | Python, Streamlit, Altair, Pandas, Custom CSS |
| **Backend & Database** | Python (`sqlite3`), SQLite (`placements.db`) |
| **Deployment** | GitHub & Streamlit Community Cloud |

---

## 🗄️ Database Schema (`applications` Table)

| Column | Type | Description |
| :--- | :--- | :--- |
| `id` | `INTEGER PRIMARY KEY` | Auto-increment unique application ID |
| `company_name` | `TEXT NOT NULL` | Recruiting company name |
| `job_role` | `TEXT NOT NULL` | Position applied for |
| `package_lpa` | `REAL` | Offered CTC in Lakhs Per Annum (LPA) |
| `status` | `TEXT NOT NULL` | `Applied`, `Online Test`, `Interview`, `Offer`, or `Rejected` |
| `applied_date` | `TEXT` | Application submission date (`YYYY-MM-DD`) |
| `next_deadline` | `TEXT` | Upcoming round or assessment date (`YYYY-MM-DD`) |
| `notes` | `TEXT` | Syllabus, portal links, or interview preparation notes |

---

## 📸 Application Screenshots

### 1. Home Dashboard
![Home Dashboard](screenshots/dashboard.png)

### 2. Add New Application Form
![Add Application Form](screenshots/add_form.png)

### 3. All Applications Table
![All Applications Table](screenshots/all_applications.png)

---

## 🚀 Run Locally

1. Clone this repository:
   ```bash
   git clone [https://github.com/YOUR_USERNAME/TrackMyPlacement.git](https://github.com/YOUR_USERNAME/TrackMyPlacement.git)
   cd TrackMyPlacement