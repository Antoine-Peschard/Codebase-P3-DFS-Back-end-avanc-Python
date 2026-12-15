# EquipIT

EquipIT is a Django web application for consulting and lending IT equipment. It provides a REST API for equipment listing and lending operations, plus an interface ready to consume the API.

## Prerequisites

- Python 3.14+
- uv
- PostgreSQL 18 for the target environment

SQLite is used automatically for local development when `DATABASE_URL` is not defined.

## Installation

```bash
uv sync
cp .env.example .env
uv run python manage.py migrate
uv run python manage.py createsuperuser
```

## Run

```bash
uv run python manage.py runserver
```

API documentation is available at `/docs/` and the OpenAPI schema at `/schema/`.

## API

- `GET /api/equipment/`
- `PUT /api/equipment/<id>/borrow/`
- `PUT /api/equipment/<id>/return/`

## Business rules

- An equipment can only be borrowed if it is available.
- An equipment that is already borrowed cannot be borrowed again (`EquipmentUnavailableError`).
- An equipment that is already available cannot be returned (`EquipmentAlreadyAvailableError`).
- When an equipment is borrowed, the borrower's first and last name and the borrowing date are stored, and the return date is reset.
- When an equipment is returned, the borrower's name is cleared, the return date is stored, and the borrowing date is kept.
- An unknown equipment id raises `EquipmentNotFoundError`.

## Architecture

HTTP request → view → serializer → service → model → database

| Layer      | File             | Role                                                                     |
|------------|------------------|--------------------------------------------------------------------------|
| View       | `views.py`       | Receives HTTP requests, calls other layers and chooses the response code |
| Serializer | `serializers.py` | Validates incoming data and formats outgoing data                        |
| Service    | `services.py`    | Applies business rules                                                   |
| Model      | `models.py`      | Describes the stored data                                                |
| Routing    | `urls.py`        | Maps URLs to views                                                       |   

One file per layer, no subfolders: the application is small, so the structure stays simple and readable.

## Design Decisions

| Observation | Decision | Reason |
|---|---|---|
| `EquipmentListView` reads `Equipment.objects.all()` directly | Add a `list_equipment` method to the service | The view does not need to know how the list is built, and there is a single place to add sorting or filtering later |
| No view knows how to get an `EquipmentService` | Declare the service as a class attribute of the view (`service = EquipmentService()`) | The view is not tied to a hidden instance: a test can replace the service with a fake one, for example to check that the view answers 400 when the service raises `EquipmentUnavailableError` |
| One route `equipment/<int:equipment_id>/<str:action>/` sends `borrow` and `return` to a single view | One view per operation, with two explicit routes | Single responsibility: only `borrow` validates a request body. Unknown actions return 404 automatically. The public URLs do not change |

## Pattern observation

- **Dependency injection**: the views receive their service instead of creating it in each method. This avoids coupling a view to a concrete class and allows testing it in isolation with a fake service. It is kept lightweight (a class attribute) because the application is small.
- **Repository**: `services.py` reads and writes `Equipment.objects` directly. A repository would hide data access behind a contract, so the service could be tested with a fake repository. It is not implemented here: the Django ORM already plays this role, and with a single model an extra layer would add complexity without a clear benefit.

## API Contract

All requests and responses use JSON.

| Method | URL                                | Body                       | Success Response                                       |
|--------|------------------------------------|----------------------------|--------------------------------------------------------|
| GET    | `/api/equipment/`                  | none                       | `200` list of equipment, ordered by category then name |
| PUT    | `/api/equipment/<id>/borrow/`      | `first_name`, `last_name`  | `200` the updated equipment                            |
| PUT    | `/api/equipment/<id>/return/`      | none                       | `200` the updated equipment                            |

### Errors

| Code  | When                                  | Body                         |
|-------|---------------------------------------|------------------------------|
| `400` | `borrow`: missing or blank field      | field name and error message |
| `400` | `borrow`: equipment already borrowed  | `{"detail": "Error 400"}`    |
| `400` | `return`: equipment already available | `{"detail": "Error 400"}`    |
| `404` | unknown equipment id                  | `{"detail": "Error 404"}`    |

## Front-end

The UI comes from the .NET starter (Blazor WebAssembly) and lives in `frontend/`. It is a separate application that calls the Django REST API over HTTP.

### Run

Prerequisite: .NET 10 SDK. Start the API and the front in two terminals:

    uv run python manage.py runserver
    dotnet run --project frontend --launch-profile http

Then open `http://localhost:5200` (API on `http://localhost:8000`, Swagger on `/docs/`).

### What was connected to the API

- `Services/EquipmentApiService.cs`: the simulated data was replaced by HTTP calls (list, borrow, return).
- `Models/`: `[JsonPropertyName]` maps the API snake_case fields to the front models, so the API contract is unchanged.
- `Pages/Home.razor`: borrowing form added. `Program.cs` and `Layout/MainLayout.razor`: FR/EN switcher re-enabled.

### CORS

The front (port 5200) and the API (port 8000) are different origins, so Django uses `django-cors-headers` and allows `http://localhost:5200` (`CORS_ALLOWED_ORIGINS` in `config/settings.py`).

### Limits

The API address is hard-coded to `http://localhost:8000` in `frontend/Program.cs`, which is fine for local development only.

## Project structure

- `config/`: Django project configuration and root URLs
- `equipment/models.py`: persistence model
- `equipment/services.py`: business operations
- `equipment/serializers.py`: API input and output validation
- `equipment/views.py`: HTTP API layer
- `equipment/tests/`: automated tests
- `templates/`: web interface templates

## Tests and quality

```bash
uv run pytest
uv run ruff check .
```

## License

This project is distributed under the MIT License.

