# ESG_application
# Project Title

> A full-stack web application with a Django REST API backend and a React SPA frontend.

![Python](https://img.shields.io/badge/Python-3.11-blue?style=flat-square&logo=python)
![Django](https://img.shields.io/badge/Django-5.x-092E20?style=flat-square&logo=django)
![React](https://img.shields.io/badge/React-ES2022-61DAFB?style=flat-square&logo=react)
![Vite](https://img.shields.io/badge/Vite-bundler-646CFF?style=flat-square&logo=vite)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)

---

## Table of Contents

- [Project Overview](#project-overview)
- [Tech Stack](#tech-stack)
- [Prerequisites](#prerequisites)
- [Backend Setup](#backend-setup)
- [Frontend Setup](#frontend-setup)
- [Running the Application](#running-the-application)
- [Directory Structure](#directory-structure)
- [Contributing](#contributing)
- [License](#license)

---

## Project Overview

This application demonstrates a typical **client-server** architecture:

- **Backend** — Django REST API (`backend/`), SQLite database, and admin interface.
- **Frontend** — React SPA (`frontend/src/`) built with Vite, proxying API calls to Django.
- **Samples** — Example datasets and helper scripts in `samples/`.

---

## Tech Stack

| Layer | Technology |
|-------|------------|
| Backend | Python 3.11, Django 5.x, Django REST Framework |
| Database | SQLite (dev) — swappable for PostgreSQL |
| Frontend | JavaScript (ES2022), React, Vite, CSS Modules |
| Tooling | npm scripts, Python `venv`, Git |

---

## Prerequisites

Make sure you have the following installed before getting started:

- **Python** >= 3.10
- **Node.js** >= 18 and **npm**
- **Git**

---

## Backend Setup

```bash
# 1. Clone the repository
git clone https://github.com/your-username/your-repo.git
cd intenship_project

# 2. Create and activate a virtual environment
python -m venv venv

# On Linux / macOS
source venv/bin/activate

# On Windows
venv\Scripts\activate

# 3. Install Python dependencies
pip install -r requirements.txt

# 4. Apply migrations and start the dev server
python backend/manage.py migrate
python backend/manage.py runserver
```

The API will be available at `http://127.0.0.1:8000/`

---

## Frontend Setup

```bash
# From the project root
cd frontend

# Install dependencies
npm install

# Start the development server
npm run dev
```

The React app will be served at `http://localhost:5173/` and proxies API requests to the Django backend.

---

## Running the Application

1. **Start the backend** in one terminal (see [Backend Setup](#backend-setup)).
2. **Start the frontend** in a second terminal (see [Frontend Setup](#frontend-setup)).
3. Open your browser at `http://localhost:5173/` — the UI will communicate with the backend automatically.

---

## Directory Structure

```
intenship_project/
│
├── DECISIONS.md
├── MODEL.md
├── SOURCES.md
├── TRADEOFFS.md
├── README.md
│
├── backend/               # Django project
│   ├── manage.py
│   ├── db.sqlite3
│   └── emissions/         # App modules
│
├── frontend/              # React SPA
│   ├── package.json
│   ├── package-lock.json
│   ├── .gitignore
│   ├── public/
│   └── src/               # Source code
│
├── samples/               # Example data and scripts
│
└── venv/                  # Python virtual environment (not committed)
```

---

## Contributing

1. Fork the repository.
2. Create a feature branch: `git checkout -b feature/your-feature-name`
3. Commit your changes with clear messages.
4. Push the branch: `git push origin feature/your-feature-name`
5. Open a Pull Request — ensure all tests pass before requesting review.

---

## License

This project is licensed under the **MIT License**. See the [LICENSE](LICENSE) file for details.
