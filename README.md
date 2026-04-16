# whoami

A FastAPI service that builds enriched user profiles from a name by aggregating data from multiple external APIs.

The app fetches gender, age, and nationality data from external services, applies classification logic, and stores the result for retrieval and management.

---

## Core Functionality

- Accepts a name and calls three external APIs:
  - Gender prediction
  - Age estimation
  - Nationality prediction
- Applies classification rules:
  - Age groups: child (0–12), teenager (13–19), adult (20–59), senior (60+)
  - Nationality: highest probability country
- Stores results in a database
- Prevents duplicate records (same name returns existing profile)

---

## API Endpoints

- `POST /api/profiles` — Create or retrieve a profile
- `GET /api/profiles/{id}` — Get a single profile
- `GET /api/profiles` — List profiles (filter by gender, country, age group)
- `DELETE /api/profiles/{id}` — Delete a profile

---

## Key Behaviors

- Idempotent profile creation (no duplicates for same name)
- Case-insensitive filtering and normalization
- Structured JSON responses for all endpoints

---

## Edge Case Handling

The app validates all external API responses before storing data:

- Missing or invalid gender data → request fails
- Missing age data → request fails
- Missing nationality data → request fails

In such cases, the API returns:
```json
{ "status": "error", "message": "<ExternalAPI> returned an invalid response" }