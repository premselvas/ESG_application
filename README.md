# ESG_application
A brief description of what this project does. This repository contains a full‑stack web application with a Django backend and a modern JavaScript/React frontend.
---
## Table of Contents
- [Project Overview](#project-overview)
- [Tech Stack](#tech-stack)
- [Installation](#installation)
  - [Backend (Django)](#backend-django)
  - [Frontend (React)](#frontend-react)
- [Running the Application](#running-the-application)
- [Directory Structure](#directory-structure)
- [Contributing](#contributing)
- [License](#license)
---
## Project Overview
This application demonstrates a typical **client‑server** architecture:
- **Backend** – Django REST API (`backend/`), SQLite database, and admin interface.
- **Frontend** – React SPA (`frontend/src/`) built with Vite/webpack (see `package.json`).
- **Samples** – Example data and scripts in `samples/`.
---
## Tech Stack
|
 Layer 
|
 Technology 
|
|
-------
|
------------
|
|
 Backend 
|
 Python 3.11, Django 5.x, Django REST Framework 
|
|
 Database 
|
 SQLite (development), can be swapped for PostgreSQL 
|
|
 Frontend 
|
 JavaScript (ES2022), React, Vite (or Create‑React‑App), CSS Modules 
|
|
 DevOps 
|
 npm scripts, Python virtual environment (
`venv/`
), Git 
|
---
## Installation
### Prerequisites
- **Node.js** (>= 18) and npm
- **Python** (>= 3.10)
- **Git**
### Backend (Django)
```bash
# Clone the repo (if you haven't already)
git clone https://github.com/your-username/your-repo.git
cd intenship_project
# Create and activate a virtual environment
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/macOS
source venv/bin/activate
# Install Python dependencies (if a requirements.txt exists)
pip install -r requirements.txt
# Apply migrations and start the dev server
python backend/manage.py migrate
python backend/manage.py runserver
```
The API will be available at `http://127.0.0.1:8000/`.
### Frontend (React)
```bash
# From the project root
cd frontend
# Install npm dependencies
npm install
# Start the development server
npm run dev
```
The React app will be served (usually) at `http://localhost:5173/` and proxies API requests to the Django backend.
---
## Running the Application
1. **Start the backend** (as shown above). Keep this terminal open.
2. **Start the frontend** in a separate terminal.
3. Open your browser to the frontend URL. The UI will communicate with the backend API.
---
## Directory Structure
```
intenship_project/
│   DECISIONS.md
│   MODEL.md
│   SOURCES.md
│   TRADEOFFS.md
│   README.md   ← (this file)
│
├───backend/            # Django project
│   │   manage.py
│   │   db.sqlite3
│   └───emissions/      # app(s) and modules
│
├───frontend/           # React SPA
│   │   package.json
│   │   package-lock.json
│   │   .gitignore
│   ├───public/
│   └───src/            # source code
│
├───samples/            # Sample data / scripts
│
└───venv/               # Python virtual environment (not version‑controlled)
```
---
## Contributing
1. Fork the repository.
2. Create a feature branch (`git checkout -b feature/awesome-feature`).
3. Commit your changes with clear messages.
4. Push the branch and open a Pull Request.
5. Ensure both backend and frontend tests (if any) pass.
---
## License
Specify your license here (e.g., MIT, Apache 2.0). Replace this placeholder with the actual license text or a link to `LICENSE`.
