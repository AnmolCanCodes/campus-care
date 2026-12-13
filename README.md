# Campus Care

Campus Care is a FastAPI web application for college students to submit structured complaints and optionally post anonymous rants or confessions.

It combines a local SQLAlchemy database, a Jinja2 frontend, and Google Gemini models from Google AI Studio to turn a student's informal description into a reviewable formal complaint email.

## What the project does

### Formal complaints

1. A student enters their name, roll number, course, semester, email, category, subject, and issue description.
2. The server validates the form.
3. The Google AI Studio Gemini API generates a professional subject, priority, and email body.
4. The complaint and student details are stored in SQLite or PostgreSQL.
5. A result page shows the generated content and a `mailto:` link.
6. The student's own email application opens with the HOD address, subject, and body filled in. The app itself does not send the email.

Supported categories are Faculty, Infrastructure, Examination, Fees, Library, Computer Lab, Hostel, and Other.

### Anonymous rant and confession wall

The `/rantventkaro` page accepts a rant or confession without name, roll number, email, or course information. Posts are saved only with their text, type, and creation time, then shown on `/rants`.

## How it works

```text
Browser
  |
  | GET / POST
  v
FastAPI routes in app.py
  |
  +--> Jinja2 templates and static CSS/JavaScript
  |
  +--> Validation and business logic
  |
  +--> Google Gemini API through Google AI Studio (ai.py)
  |       |
  |       +--> subject, priority, email body
  |
  +--> SQLAlchemy database layer (database.py)
          |
          +--> students
          +--> complaints
          +--> rants
```

## Project workflow

### Complaint submission

```text
Student opens /complaint
  -> server validates all fields
  -> AI receives the issue and student context
  -> AI returns JSON: subject, priority, body
  -> student record is created or updated by roll number
  -> complaint record is saved
  -> browser redirects to /result?id=<complaint-id>
  -> result page builds a mailto URL for the HOD
```

If the AI token is missing or invalid, or the model/API request fails, the form remains available and returns a safe HTTP 503 error. No complaint record is saved when AI generation fails.

### Rant submission

```text
Student opens /rantventkaro
  -> enters 5 to 1000 characters
  -> selects rant or confession
  -> server validates the text and type
  -> record is saved in the rants table
  -> browser redirects back with a success status
```

## Technology Stack

### Backend

* Python
* FastAPI
* Uvicorn

### Frontend

* HTML
* CSS
* JavaScript
* Jinja2 Templates

### Database

* SQLite
* SQLAlchemy

### Artificial Intelligence

* Google AI Studio (Gemini)
* AI is used for complaint analysis and professional email generation.

### Environment Configuration

* python-dotenv

## Project Structure

```text
campus-care/
├── app.py                  # FastAPI routes and request handling
├── ai.py                   # Google AI Studio/Gemini complaint-generation integration
├── database.py             # SQLAlchemy engine, sessions, and schema setup
├── database_queries.py     # Read-only database inspection CLI
├── mailer.py               # mailto URL and email-body helpers
├── models.py               # Student, Complaint, and Rant SQLAlchemy models
├── requirements.txt        # Python dependencies
├── README.md
├── .env                    # Local secrets; not committed
├── database.db             # Local SQLite database
├── public/
│   └── static/
│       ├── css/style.css
│       └── js/script.js
└── templates/
    ├── base.html
    ├── index.html
    ├── complaint.html
    ├── result.html
    ├── rant.html
    └── rants.html
```

## Database Structure

### students

| Column | Type | Notes |
|---|---|---|
| id | Integer | Primary key |
| name | String | Required |
| roll_number | String | Unique, indexed |
| course | String | Required |
| semester | Integer | Required |
| email | String | Required |

### complaints

| Column | Type | Notes |
|---|---|---|
| id | Integer | Primary key |
| student_id | Integer | Foreign key to `students.id` |
| category | String | Complaint category |
| subject | String | Student-written subject |
| description | Text | Student-written description |
| ai_subject | String | AI-generated subject |
| priority | String | Low, Medium, or High |
| ai_email | Text | Generated email with student signature |
| created_at | DateTime | Submission time |

### rants

| Column | Type | Notes |
|---|---|---|
| id | Integer | Primary key |
| content | Text | Rant or confession text |
| kind | String | `rant` or `confession` |
| created_at | DateTime | Submission time |

The `rants` table intentionally has no foreign key or student-identifying fields.

## Inspecting Database Data

Use `database_queries.py` to inspect the project database. It does not create test data or test files.

```bash
python database_queries.py --counts
python database_queries.py --students
python database_queries.py --complaints
python database_queries.py --rants
python database_queries.py --limit 20
```

## Installation

```bash
python -m venv venv
source venv/bin/activate
python -m pip install -r requirements.txt
```

On Windows PowerShell:

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Environment Variables

Create or update `.env` in the project root:

```env
GOOGLE_AI_STUDIO=your_google_ai_studio_api_key
GOOGLE_AI_MODEL=gemini-3.5-flash-lite
HOD_EMAIL=hod@example.com
DATABASE_URL=
```

`DATABASE_URL` values:

* Leave it empty for local development. The application uses `database.db` in the project folder.
* Set a SQLite URL explicitly for a specific local file: `sqlite:////absolute/path/to/database.db`.
* Set a PostgreSQL URL for hosted or shared storage. `postgres://` and `postgresql://` URLs are normalized automatically to SQLAlchemy's psycopg2 format.
* On Vercel, an empty `DATABASE_URL` temporarily uses `/tmp/database.db`; use a persistent Postgres database for real data.

Never commit `.env` or a real API token.

## Running the Application

From the project root:

```bash
uvicorn app:app --reload
```

Open:

* Application: `http://127.0.0.1:8000`
* Complaint form: `http://127.0.0.1:8000/complaint`
* Anonymous page: `http://127.0.0.1:8000/rantventkaro`
* Rant wall: `http://127.0.0.1:8000/rants`

## Main API Routes

### Home

```text
GET /
```

Displays the main application page.

### Complaint

```text
GET /complaint
POST /complaint
```

Displays and processes the complaint form.

### AI Generation

```text
POST /generate
```

Sends the complaint information to the LLM and generates a professional complaint.

### Result

```text
GET /result
```

Displays the generated complaint and provides the option to send it through email.

### Rant & Vent

```text
GET /rantventkaro
POST /rantventkaro
```

Displays the anonymous rant page and stores submitted rants.

## Email Workflow

The application does not directly send emails through the Gmail API.

Instead, it generates a `mailto:` link containing:

```text
Recipient
Subject
Email Body
```

When the student clicks "Send to HOD", their default email client opens with the generated email.

The student remains responsible for reviewing and sending the email.

## AI Workflow

The student first writes the complaint in their own words.

For example:

```text
The computers in our lab are not working and
we have to share one computer between multiple
students during practical classes.
```

The backend sends the complaint to the LLM with instructions to:

1. Understand the complaint.
2. Generate a professional subject.
3. Suggest a priority.
4. Write a professional email.
5. Preserve the original facts.
6. Avoid inventing information.

The generated response is then shown to the student.

## Privacy

The formal complaint system stores the student information required for the complaint.

The Rant & Vent feature does not intentionally associate a rant with:

* Student name
* Roll number
* Course
* Semester
* Email

Students should not submit passwords, personal information, or sensitive information in anonymous rants.

## Objective

The main objective of this project is to provide students with a simple platform to communicate college-related issues in a structured and professional manner.

The AI component helps students transform informal descriptions into professional complaint emails, while the anonymous Rant & Vent feature provides a separate space for students to express their feelings.

## Disclaimer

This project is created for educational purposes as a BCA Minor Project.

AI-generated complaints should always be reviewed by the student before being sent to any college authority.
