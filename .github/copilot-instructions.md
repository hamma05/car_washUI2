# HBIBWASH Copilot Instructions

## Technology and setup

- This is a Django 4.2 application with a React 18 booking wizard built by Vite.
- Python dependencies are in `requirements.txt`; Node dependencies are in `package.json`.
- Local development uses SQLite (`db.sqlite3`) and the Django server.
- Bootstrap the environment on Windows from the repository root:
  ```powershell
  py -m venv venv
  .\venv\Scripts\Activate.ps1
  py -m pip install -r requirements.txt
  npm install
  py manage.py migrate
  py manage.py runserver
  ```
- On other shells, `python`/`python3` may be used instead of `py`, matching the commands below.

## Build, validation, and tests

- Django system checks: `python manage.py check`
- Start the development server: `python manage.py runserver`
- Run all Django tests: `python manage.py test`
- Run one app test module: `python manage.py test bookings.tests`
- Run one test class or method:
  ```powershell
  python manage.py test bookings.tests.ClassName
  python manage.py test bookings.tests.ClassName.test_method
  ```
- Database migrations:
  ```powershell
  python manage.py makemigrations
  python manage.py migrate
  ```
- Frontend development server: `npm run dev`
- Frontend production build: `npm run build`
- Frontend preview: `npm run preview`
- Vite writes the production entry and CSS to `static/js/index-bundle.js` and `static/assets/index.css`; templates serve these committed artifacts through Django staticfiles. Do not edit generated bundles in `static/` when source is available in `assets/`.

## Runtime configuration

The settings loader supports a local `.env` file, but environment variables take precedence.

- `DJANGO_SECRET_KEY`
- `DJANGO_DEBUG`
- `DJANGO_ALLOWED_HOSTS`
- `DJANGO_CSRF_TRUSTED_ORIGINS`
- `SMTP_EMAIL`
- `SMTP_PASSWORD`
- `RECIPIENT_EMAIL`

Debug mode disables HTTPS redirects and secure-cookie/HSTS behavior. Keep `DJANGO_SECRET_KEY` set in production. Email notifications are sent only when `RECIPIENT_EMAIL` is configured.

## Architecture

- `carwash/` contains project settings and top-level URL routing.
- `services/` owns the public home page and active service catalog.
- `bookings/` owns booking data, validation, creation, confirmation, and notification email generation.
- `dashboard/` owns staff-only booking and service administration.
- `accounts/` owns staff login/logout.
- `api/` exposes a small DRF endpoint for booking data.
- `templates/` contains the shared base layout and server-rendered Django pages. `templates/base.html` defines navigation, messages, Tailwind CDN setup, and global layout.
- `assets/js/` contains the Vite/React source. The booking page mounts `BookingWizard` from `assets/js/main.jsx`.
- `static/` is the committed Vite/Django static output; `staticfiles/` is collected/static deployment output.
- `db.sqlite3` is the local database. Migration files in each app are the source of truth for schema changes.

The public booking flow is server-hybrid:

1. `/bookings/new/` renders `templates/bookings/create.html`.
2. The template passes active services, CSRF, and server-side validation data to the `#booking-app` React mount.
3. `BookingWizard` performs a client-side four-step flow and submits the Django form to `/bookings/new/`.
4. `BookingForm` resolves the submitted service name back to a `Service` model instance and creates/updates `Booking`.
5. Successful creation redirects to `/bookings/confirm/<pk>/` and attempts a recipient email notification.

## Repository conventions

- Keep public-facing copy, labels, validation messages, model status choices, and navigation in French.
- Public service lists and booking choices use `Service.objects.filter(is_active=True)`; staff can activate or hide services from the dashboard.
- Staff-only dashboard views must use `@staff_member_required`.
- Dashboard mutations should preserve the existing success/error Django `messages` pattern and redirect to the relevant named URL.
- `Booking.status` values are `pending`, `in_progress`, `done`, and `cancelled`; cancelled records are commonly excluded from public dashboard totals.
- `BookingForm` currently declares explicit French service choices and resolves a service by name in `save()`. If service names change or are added in migrations/forms, keep the form choices and React-provided active-service data consistent.
- The root URL module includes app URLconfs, but public home routing is owned by `services.urls`.
- For template React data, preserve JSON and CSRF values on `#booking-app` data attributes and escape them in `templates/bookings/create.html` rather than embedding executable data.
- Run `npm run build` after changing `assets/js/` or React component source, then keep the generated `static/` output in the same change set.
