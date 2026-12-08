# Mahmoud Ali — Python Backend Developer Portfolio

Bilingual cyberpunk portfolio built with Python, Flask, and SQLite.

## Requirements
- Python 3.9+
- pip

## Run on Windows
```bash
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000

## Admin dashboard
- URL: http://127.0.0.1:5000/admin/login
- Default username: `admin`
- Default password: `ChangeMe123!`

Change the admin password before publishing. You can set environment variables before running:

```powershell
$env:ADMIN_USERNAME="your-admin-name"
$env:ADMIN_PASSWORD="a-long-unique-password"
$env:SECRET_KEY="a-long-random-secret"
python app.py
```

## What the admin dashboard does
- Add and delete portfolio projects.
- View contact messages submitted through the website.
- Delete messages.

## Customize your profile
Edit `PROFILE` in `app.py` and replace the example email, GitHub, and LinkedIn URLs.
Replace the sample projects with real work before presenting the portfolio professionally.

## Important production notes
- The default admin credentials are for local testing only. Change them before exposing the site to the internet.
- Set a strong random `SECRET_KEY`, disable Flask debug mode, and use a production WSGI server for deployment.
- The contact form saves messages in `portfolio.db`. It does not send email automatically.
- Skill bars and sample project descriptions in the portfolio are placeholders; update them to reflect your actual experience.
