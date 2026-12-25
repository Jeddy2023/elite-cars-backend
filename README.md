# Elite Cars API

REST API for a car rental service. Customers search vehicles and book them by date, and admins manage the fleet and bookings.

Built with Python, Django 5, Django REST Framework, PostgreSQL and Cloudinary. The web client is [elitecars-frontend](https://github.com/Jeddy2023/elitecars-frontend).

## What it does

- **Vehicles:** public listing with search, sorting, paging, and filters for fuel, transmission, category, seats, location and availability
- **Bookings:** checks the dates and availability, works out the cost from the daily rate, and marks the vehicle as taken
- **Booking status:** pending, confirmed, completed or cancelled; completing or cancelling a booking frees the vehicle
- **Images:** several per vehicle, stored on Cloudinary
- **Accounts:** email sign-in with JWT, profiles, and admin checks on fleet and booking management

## Routes

| Route | Access |
|---|---|
| `POST /api/v1/auth/register/`, `POST /api/v1/auth/login/` | Public |
| `GET /api/v1/vehicles/all/`, `GET /api/v1/vehicles/vehicle/<id>/` | Public |
| `POST /api/v1/bookings/create/`, `GET /api/v1/bookings/user-bookings/` | Signed in |
| `POST /api/v1/bookings/cancel/<id>/` | The customer who booked |
| `POST /api/v1/vehicles/create/`, `PUT /api/v1/vehicles/update/<id>/` | Admin |
| `PUT /api/v1/bookings/update-status/<id>/` | Admin |

Example search:

```
GET /api/v1/vehicles/all/?search=toyota&transmission=Automatic&ordering=daily_rent
```

## Run it

You need Python 3.10 or newer and PostgreSQL. Create `config/.env`:

```
SECRET_KEY=
DEBUG=True
DB_NAME=
DB_USER=
DB_PASSWORD=
DB_HOST=localhost
DB_PORT=5432
CLOUDINARY_CLOUD_NAME=
CLOUDINARY_API_KEY=
CLOUDINARY_SECRET_KEY=
```

```bash
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

To add an admin, run `python manage.py createsuperuser`, then set that user's role to Admin at `http://localhost:8000/admin/`.

Run the tests with `python manage.py test --settings=config.settings_test`. They use an in-memory database and need no `.env` file.
