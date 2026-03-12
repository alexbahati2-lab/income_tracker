# Deployment Guide for Render

This guide provides step-by-step instructions to deploy the Income Tracker Django app to Render.

## Prerequisites

- GitHub account with the repository
- Render account (https://render.com)

## Deployment Steps

### 1. Prepare Your Repository

Ensure the following files are in your repository:
- `build.sh` - Build script for migrations and static files
- `Procfile` - Process configuration (alternative to render.yaml)
- `render.yaml` - Render-specific deployment config (optional, advanced)
- `requirements.txt` - Python dependencies
- `.env.example` - Template for environment variables

### 2. Create a Render Web Service

1. Go to https://dashboard.render.com
2. Click "New +" and select "Web Service"
3. Connect your GitHub repository
4. Fill in the configuration:
   - **Name**: `income-tracker` (or your preferred name)
   - **Environment**: Python 3
   - **Build Command**: `./build.sh`
   - **Start Command**: `gunicorn income_tracker.wsgi:application --bind 0.0.0.0:$PORT --workers 1`
   - **Plan**: Free (or paid if needed)

### 3. Set Environment Variables

In Render dashboard, go to **Environment** and add:

```
DEBUG=False
SECRET_KEY=<generate a strong random key>
ALLOWED_HOSTS=<your-app-name>.onrender.com
DATABASE_URL=<automatically set if using Render PostgreSQL>
```

**Note**: Generate a secure SECRET_KEY using:
```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

### 4. Add PostgreSQL Database (Optional)

For production, use PostgreSQL instead of SQLite:

1. In Render dashboard, click "New +" and select "PostgreSQL"
2. Fill in the configuration:
   - **Name**: `income-tracker-db`
   - **Database**: `income_tracker`
   - **Plan**: Free
3. Render will automatically set `DATABASE_URL` environment variable

### 5. Deploy

1. Commit all changes to your GitHub repository
2. Push to your main branch
3. Render will automatically trigger a build and deploy
4. Monitor the deployment logs in the Render dashboard

### 6. Post-Deployment

After successful deployment:

1. Visit `https://<your-app-name>.onrender.com`
2. Create a superuser for admin access:
   ```bash
   # In Render Shell (if available)
   python manage.py createsuperuser
   ```
3. Access admin panel at `/admin`

## Environment Variables Reference

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `DEBUG` | No | False | Set to "False" in production |
| `SECRET_KEY` | Yes | None | Django secret key (must be set in production) |
| `ALLOWED_HOSTS` | No | localhost,127.0.0.1 | Comma-separated list of allowed hosts |
| `DATABASE_URL` | No | sqlite:///db.sqlite3 | Database connection URL |

## Troubleshooting

### Static Files Not Loading
- Run `python manage.py collectstatic --noinput` in build script
- Ensure `STATIC_ROOT` is set to `staticfiles/`
- Verify WhiteNoise middleware is enabled

### Database Migrations Fail
- Check `DATABASE_URL` is correctly set
- Verify `build.sh` includes `python manage.py migrate`
- Review logs in Render dashboard

### Secret Key Issues
- Generate new key: `python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"`
- Update in Render environment variables
- Redeploy application

### CSRF Token Errors
- Ensure `CSRF_COOKIE_SECURE = True` in production
- Add your domain to `ALLOWED_HOSTS`
- Clear browser cookies and try again

## Database Migration to PostgreSQL

If switching from SQLite to PostgreSQL:

1. Create a PostgreSQL database on Render
2. Update `DATABASE_URL` environment variable
3. Run migrations: `python manage.py migrate`
4. Create superuser if needed: `python manage.py createsuperuser`
5. Dump data from SQLite (if needed) and import to PostgreSQL

## Security Checklist

- [ ] Set `DEBUG = False` in production
- [ ] Generate unique `SECRET_KEY` for production
- [ ] Use PostgreSQL instead of SQLite in production
- [ ] Set `SECURE_SSL_REDIRECT = True`
- [ ] Enable `SESSION_COOKIE_SECURE` and `CSRF_COOKIE_SECURE`
- [ ] Add your domain to `ALLOWED_HOSTS`
- [ ] Review security headers in `settings.py`
- [ ] Keep `requirements.txt` updated with latest versions

## Local Development Setup

1. Copy `.env.example` to `.env`
2. Update values in `.env`
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run migrations:
   ```bash
   python manage.py migrate
   ```
5. Start development server:
   ```bash
   python manage.py runserver
   ```

## Useful Commands

```bash
# Create superuser
python manage.py createsuperuser

# Collect static files
python manage.py collectstatic

# Run migrations
python manage.py migrate

# Create new migration
python manage.py makemigrations

# Check deployment settings
python manage.py check --deploy
```

## Support

For more information:
- [Render Docs](https://render.com/docs)
- [Django Deployment Checklist](https://docs.djangoproject.com/en/stable/howto/deployment/checklist/)
- [WhiteNoise Docs](http://whitenoise.evans.io/)
