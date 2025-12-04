# Vehicle Parking App

A full-stack web application for managing vehicle parking lots, spots, and reservations. Built with Flask (backend) and Vue.js (frontend), featuring role-based authentication, real-time spot availability, and automated reporting via Celery.

## Features

- **User Authentication**: JWT-based login and registration with role-based access (Admin/User).
- **Admin Dashboard**: Create, update, and delete parking lots with spot management.
- **User Dashboard**: View available parking lots and reserve spots.
- **Reservation System**: Real-time spot reservation and release with cost calculation based on duration.
- **Automated Tasks**: Daily reminders, monthly reports, and CSV export using Celery and Redis.
- **Responsive UI**: Bootstrap-styled Vue.js frontend for seamless user experience.

## Tech Stack

### Backend
- **Flask**: Web framework for API development.
- **SQLAlchemy**: ORM for database management (SQLite).
- **Flask-JWT-Extended**: JWT token handling for authentication.
- **Flask-Login**: Session management.
- **Flask-CORS**: Cross-origin resource sharing.
- **Celery**: Asynchronous task queue for background jobs.
- **Redis**: Message broker and result backend for Celery.

### Frontend
- **Vue.js 3**: Progressive JavaScript framework.
- **Vue Router**: Client-side routing.
- **Axios**: HTTP client for API requests.
- **Bootstrap 5**: CSS framework for responsive design.

### Other
- **SQLite**: Database for development.
- **Redis**: Required for Celery tasks.

## Project Structure

The project is organized into a backend and frontend structure, with additional configuration and documentation files at the root level. Below is a detailed explanation of the folder structure:

```
vehicle-parking-app/
├── README.md                 # This file: Project documentation, setup instructions, and API details.
├── TODO.md                   # Task list for development progress and pending features.
├── backend/                  # Contains all server-side code for the Flask application.
│   ├── api.py                # Defines API endpoints for parking lots, spots, and reservations.
│   ├── app.py                # Main Flask application entry point, configures routes and middleware.
│   ├── auth.py               # Handles user authentication, JWT token management, and role-based access.
│   ├── cache.py              # Caching module for Redis-backed caching with in-memory fallback.
│   ├── celery_app.py         # Configuration for Celery tasks, including background jobs for reminders and reports.
│   ├── db.py                 # Database initialization and connection setup using SQLAlchemy.
│   ├── models.py             # Database models for User, ParkingLot, ParkingSpot, and Reservation entities.
│   ├── notifications.py      # Notification utilities for email, Google Chat, and SMS.
│   └── instance/             # Directory for instance-specific files, like the SQLite database.
│       └── parking.db        # SQLite database file storing all application data.
├── frontend/                 # Contains the Vue.js client-side application.
│   ├── .eslintrc.js          # ESLint configuration for code linting and style enforcement.
│   ├── package.json          # NPM package configuration, dependencies, and scripts for the frontend.
│   ├── package-lock.json     # Locks dependency versions for consistent installations.
│   ├── public/               # Static assets served directly by the web server.
│   │   └── index.html        # Main HTML template for the Vue.js app, entry point for the frontend.
│   └── src/                  # Source code for the Vue.js application.
│       ├── App.vue           # Root Vue component, handles overall app layout and routing.
│       ├── main.js           # Entry point for the Vue app, initializes Vue instance and mounts to DOM.
│       ├── router/           # Vue Router configuration for client-side navigation.
│       │   └── index.js      # Defines routes for different views (e.g., Login, Dashboard).
│       └── views/            # Vue components for different pages/screens.
│           ├── AdminDashboard.vue  # Admin interface for managing parking lots and spots.
│           ├── Login.vue           # User login form component.
│           ├── NotFound.vue        # 404 error page for invalid routes.
│           ├── Register.vue        # User registration form component.
│           └── UserDashboard.vue   # User interface for viewing lots and managing reservations.
└── instance/                # Alternative location for instance files (e.g., database), possibly for deployment.
    └── parking.db           # SQLite database file (mirrored from backend/instance/).
```

## Installation and Setup

### Prerequisites
- Python 3.8+
- Node.js 14+
- Redis server running on `localhost:6379`

### Backend Setup
1. Navigate to the `backend` directory:
   ```
   cd backend
   ```

2. Create a virtual environment:
   ```
   python -m venv venvvenv\Scripts\activate
   ```

3. Install dependencies:
   ```
   pip install flask flask-sqlalchemy flask-jwt-extended flask-login flask-cors celery redis
   ```

3. Run the Flask app (recommended from project root so package imports resolve).

    Note: If you run `backend/app.py` directly from inside the `backend` folder you
    may see this error:

    ```text
    ImportError: attempted relative import with no known parent package
    ```

    That happens because the relative imports (e.g. `from .db import db`) require
    the module to be imported as part of the `backend` package. There are two
    convenient, safe ways to run the backend so relative imports resolve correctly:

    - Run as a package from the project root (recommended):

       ```powershell
       # from project root
       & "venv\Scripts\python.exe" -m backend.app
       ```

    - Or use the included helper runner script from project root (convenient):

       ```powershell
   source venv/bin/activate  # On Windows: 
       # from project root
       & "venv\Scripts\python.exe" run_backend.py
       ```
1. create venv     ##do not forget go to main directory
2. npm install -g @vue/cli
3. npm install
4. for backend server "python -m backend .app"

    Running either of the two commands above ensures the `backend` package is on
    the import path and resolves the "attempted relative import" error. If you
    prefer to run the app from inside the `backend` folder, make sure the parent
    directory is added to `PYTHONPATH` so the `backend` package is importable.
   The backend will run on `http://localhost:5000`.

### Frontend Setup
1. Navigate to the `frontend` directory:
   ```
   cd frontend
   ```

2. Install dependencies:
   ```
   npm install
   ```

3. Run the development server:
   ```
   npm run serve
   ```
   The frontend will run on `http://localhost:8080`.

### Running Celery Worker
1. Ensure Redis is running.
2. From the `backend` directory, start the Celery worker:
   ```
   celery -A celery_app.celery worker --loglevel=info
   ```

## Usage

1. **Registration/Login**: Users can register and log in. Admins have a default account (username: `admin`, password: `admin`).
2. **Admin Features**:
   - Create parking lots with details like name, price, address, pin code, and number of spots.
   - Edit or delete existing lots.
3. **User Features**:
   - View available parking lots.
   - Select a lot to view available spots.
   - Reserve a spot (marks it as occupied).
   - Release a spot (calculates cost based on time parked).
4. **Automated Tasks**:
   - Daily reminders sent to users.
   - Monthly reports with reservation summaries.
   - CSV export of parking history.

## Notifications & Scheduled Jobs

- Daily reminders: The backend evaluates reminder schedules regularly via Celery beat and sends reminders based on each user's `daily_reminder_time` and `notification_method` (email, Google Chat webhook or SMS). Default reminder time is 18:00 UTC if not configured.
- Monthly reports: A monthly HTML activity report is generated and emailed to users on the 1st of each month.
- CSV exports: Users can request CSV exports from the dashboard; the request queues a background job, which saves the CSV under `backend/instance/exports/` and notifies the user by their preferred channel (email + other channel) when the file is ready.

Server-side config to be aware of:
- REDIS_URL – Redis server used by Celery & cache (default: `redis://localhost:6379/0`).
- CELERY_BROKER_URL & CELERY_RESULT_BACKEND – usually set to the same Redis URL.
- BASE_URL – used to build download links in notifications. Set to your public backend URL (default: `http://localhost:5000`).
- REMINDER_INACTIVE_DAYS – how many days of inactivity trigger a reminder (default `30`).
 - SMTP_USERNAME / SMTP_PASSWORD / SMTP_SERVER / SMTP_PORT / FROM_EMAIL – set these in `backend/app.py` config or via environment to enable email sending; defaults are placeholders in `backend/notifications.py`.

To run the Celery worker with scheduled jobs (beat + worker):

```
# from backend directory
celery -A backend.celery_app.celery beat --loglevel=info &
celery -A backend.celery_app.celery worker --loglevel=info
```

## Performance & Caching

- Caching: We added Redis-backed caching for frequently-read endpoints (parking lots list, available spots, user reservations, admin stats) with TTLs and explicit invalidation on writes. Use short TTLs (e.g., 30s–5m) depending on how fresh the data must be.
- Database indices: Added indexes for Reservation.user_id+parking_timestamp and ParkingSpot.lot_id+status to speed up typical filters.
- API performance tips:
   - Use pagination for endpoints that return large lists (implement server-side pagination).
   - Avoid unnecessary N+1 queries; use eager-loading (joinedload) for related objects where needed.
   - Move heavy aggregations into optimized SQL queries (GROUP BY / indexed columns) or pre-aggregated cache entries when possible.
   - Use connection pooling for production databases (e.g., via SQLAlchemy pool configuration).

These changes provide a reasonable performance uplift for typical usage patterns and are safe defaults for a small-to-medium app.

## Tests

There are simple backend tests under `backend/tests/`. To run them locally:

```powershell
# from project root
cd backend
pip install pytest
pytest -q
```

Note: tests use a temporary sqlite DB file and clean it up after the run.

## API Endpoints

### Authentication
- `POST /auth/register`: Register a new user.
- `POST /auth/login`: Login and receive JWT token.
- `POST /auth/logout`: Logout.

### Parking Lots (Admin)
- `POST /api/parking-lots`: Create a new parking lot.
- `GET /api/parking-lots`: Get all parking lots.
- `PUT /api/parking-lots/<id>`: Update a parking lot.
- `DELETE /api/parking-lots/<id>`: Delete a parking lot.

### User Operations
- `GET /api/available-spots/<lot_id>`: Get available spots for a lot.
- `POST /api/reserve-spot`: Reserve a spot.
- `POST /api/release-spot/<reservation_id>`: Release a spot and calculate cost.
 - `POST /api/export/csv`: Trigger CSV export (background job). Returns 202 and email/notification when done.
 - `GET /api/exports/<filename>`: Download your completed CSV export (requires authentication).
 - `GET|PUT /api/user/notification-settings`: Read/update your reminder time and notification channel. Example payload for PUT: `{ "daily_reminder_time": "18:00", "notification_method": "email" }`.

## Database Models

- **User**: Stores user details, roles, and reservations.
- **ParkingLot**: Represents parking locations with pricing and capacity.
- **ParkingSpot**: Individual spots linked to lots, with availability status.
- **Reservation**: Tracks parking sessions, timestamps, and costs.

## Contributing

1. Fork the repository.
2. Create a feature branch: `git checkout -b feature-name`.
3. Commit changes: `git commit -am 'Add feature'`.
4. Push to branch: `git push origin feature-name`.
5. Submit a pull request.

## License

This project is licensed under the MIT License.
