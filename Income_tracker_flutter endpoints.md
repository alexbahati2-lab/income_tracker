# Income Tracker Flutter API Endpoints

This document describes a REST-style API design for the existing Django Income Tracker project, targeted for consumption by a Flutter mobile client.

## API principles

- Use JSON request and response bodies.
- Authenticate users before accessing protected resources.
- Keep the endpoints simple and aligned with the current app features.
- Use a single `records` resource for income and expense items.

## Authentication

Two common options are:

1. Session-based auth (Django default)
   - `POST /api/login/` with credentials
   - Set `sessionid` cookie in client
   - Use same cookie on subsequent requests
2. Token-based auth (recommended for Flutter)
   - `POST /api/login/` returns an auth token
   - Include `Authorization: Token <token>` in requests

The documentation below assumes token authentication, but the same endpoints also work with session cookies.

## Base URL

- Example: `https://your-app-domain.com/api/`

---

## Endpoints

### 1. Register user

- Method: `POST`
- URL: `/api/register/`
- Auth: none
- Request body:
  ```json
  {
    "username": "alice",
    "password1": "StrongPassword123",
    "password2": "StrongPassword123"
  }
  ```
- Response success:
  ```json
  {
    "token": "abc123efg456...",
    "user": {
      "id": 12,
      "username": "alice"
    }
  }
  ```
- Response error: validation errors for missing fields or password mismatch.

### 2. Login

- Method: `POST`
- URL: `/api/login/`
- Auth: none
- Request body:
  ```json
  {
    "username": "alice",
    "password": "StrongPassword123"
  }
  ```
- Response success (token auth):
  ```json
  {
    "token": "abc123efg456...",
    "user": {
      "id": 12,
      "username": "alice"
    }
  }
  ```
- Response success (session auth): returns HTTP 200 and sets the session cookie.

### 3. Logout

- Method: `POST`
- URL: `/api/logout/`
- Auth: required
- Request body: none
- Response success:
  ```json
  {
    "detail": "Successfully logged out."
  }
  ```

### 4. List records

- Method: `GET`
- URL: `/api/records/`
- Auth: required
- Query parameters:
  - `type=Income` or `type=Expense`
  - `category=Food`
  - `from_date=2026-04-01`
  - `to_date=2026-04-30`
- Response:
  ```json
  [
    {
      "id": 1,
      "type": "Income",
      "amount": "1500.00",
      "category": "Salary",
      "note": "Monthly paycheck",
      "date": "2026-04-30"
    },
    {
      "id": 2,
      "type": "Expense",
      "amount": "200.00",
      "category": "Groceries",
      "note": "Supermarket",
      "date": "2026-04-28"
    }
  ]
  ```

### 5. Create a record

- Method: `POST`
- URL: `/api/records/`
- Auth: required
- Request body:
  ```json
  {
    "type": "Expense",
    "amount": "200.00",
    "category": "Groceries",
    "note": "Weekly shopping",
    "date": "2026-04-28"
  }
  ```
- Response success:
  ```json
  {
    "id": 3,
    "type": "Expense",
    "amount": "200.00",
    "category": "Groceries",
    "note": "Weekly shopping",
    "date": "2026-04-28"
  }
  ```

### 6. Retrieve a single record

- Method: `GET`
- URL: `/api/records/<id>/`
- Auth: required
- Response:
  ```json
  {
    "id": 3,
    "type": "Expense",
    "amount": "200.00",
    "category": "Groceries",
    "note": "Weekly shopping",
    "date": "2026-04-28"
  }
  ```

### 7. Update a record

- Method: `PUT` or `PATCH`
- URL: `/api/records/<id>/`
- Auth: required
- Request body example:
  ```json
  {
    "amount": "220.00",
    "note": "Groceries and snacks"
  }
  ```
- Response success:
  ```json
  {
    "id": 3,
    "type": "Expense",
    "amount": "220.00",
    "category": "Groceries",
    "note": "Groceries and snacks",
    "date": "2026-04-28"
  }
  ```

### 8. Delete a record

- Method: `DELETE`
- URL: `/api/records/<id>/`
- Auth: required
- Response success:
  ```json
  {
    "detail": "Record deleted successfully."
  }
  ```

### 9. Summary totals

- Method: `GET`
- URL: `/api/summary/`
- Auth: required
- Response:
  ```json
  {
    "income_total": "3500.00",
    "expense_total": "1250.00",
    "balance": "2250.00"
  }
  ```

### 10. Expense breakdown by category

- Method: `GET`
- URL: `/api/expense-breakdown/`
- Auth: required
- Response:
  ```json
  [
    { "category": "Food", "total": "450.00" },
    { "category": "Transport", "total": "300.00" },
    { "category": "Bills", "total": "250.00" }
  ]
  ```

### 11. Income / expense analyzer

- Method: `GET`
- URL: `/api/analyzer/`
- Auth: required
- Response:
  ```json
  {
    "income_categories": [
      { "category": "Salary", "total": "3000.00" },
      { "category": "Freelance", "total": "500.00" }
    ],
    "expense_categories": [
      { "category": "Food", "total": "450.00" },
      { "category": "Transport", "total": "300.00" }
    ]
  }
  ```

### 12. AI Insight query

- Method: `POST`
- URL: `/api/ai-insight/`
- Auth: required
- Request body:
  ```json
  {
    "query": "What is my top expense category?"
  }
  ```
- Response:
  ```json
  {
    "response": "Your top expense category is 'Food' with KSh 450.00.",
    "insights": [
      "Your highest expense category is 'Food' with KSh 450.00. Monitor this closely.",
      "Your savings rate is 35.0%."
    ]
  }
  ```

---

## Flutter integration notes

- Use `http` or `dio` to make requests.
- Send `Content-Type: application/json` for JSON bodies.
- Include `Authorization: Token <token>` if token auth is implemented.
- For session auth, preserve cookies with a cookie manager.
- Use the `summary` and `analytic` endpoints to build dashboard UI.
- Use the `records` endpoints to power transaction list, create, update, and delete flows.

## Suggested Django implementation strategy

- Add `api/` URLs in `tracker/urls.py`.
- Use Django REST Framework or simple function-based JSON views.
- Protect endpoints with authentication decorators.
- Map `Record` model fields to JSON serializers.
- Keep the same record structure as the existing UI forms.

## Example Flutter request pattern

```dart
final response = await http.post(
  Uri.parse('https://example.com/api/login/'),
  headers: {'Content-Type': 'application/json'},
  body: jsonEncode({
    'username': 'alice',
    'password': 'StrongPassword123',
  }),
);
```

This document is intended to guide the Flutter app design and provide a stable API contract for the existing Django backend.