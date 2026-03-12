# Income Tracker

A simple Django web app for tracking personal income and expenses.

## Features

- Add income and expense records
- View transaction history
- See summary of income, expenses, and balance
- Visualize expenses by category with a bar chart
- Mobile-friendly interface using Bootstrap

## Technologies

- Django 6.0
- Bootstrap 5
- Chart.js
- SQLite (local) / PostgreSQL (production)

## Local Development

1. Clone or download the project.
2. Create a virtual environment: `python -m venv venv`
3. Activate: `venv\Scripts\activate` (Windows)
4. Install dependencies: `pip install -r requirements.txt`
5. Run migrations: `python manage.py migrate`
- Create a superuser (optional, for admin access): `python manage.py createsuperuser`
- Run server: `python manage.py runserver`

### Authentication

Users can register and log in to manage their finances. The app shows the logged-in username in the navbar and restricts the dashboard to authenticated users.

## Deployment on Render

1. Create a new Web Service on Render.
2. Connect your GitHub repo.
3. Set build command: `pip install -r requirements.txt`
4. Set start command: `gunicorn income_tracker.wsgi`
5. Add environment variables:
   - `DEBUG=False`
   - `SECRET_KEY=your-secret-key`
   - `ALLOWED_HOSTS=your-render-app-url`
   - `DATABASE_URL=your-postgresql-url` (if using PostgreSQL)

For free plan, you can use SQLite, but for persistence, use Render's free PostgreSQL database.

## Usage

- Open the app in your browser.
- Use the form to add new records.
- View summaries and charts on the right.