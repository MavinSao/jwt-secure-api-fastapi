# JWT Demo API (FastAPI)

A tiny **REST API with JWT** for teaching/demo purposes. It shows:

* **Signup / Login** with JWT (HS256)
* **Roles**: `user` and `admin`
* **Short-lived token**: **30 seconds** expiry (easy to demonstrate expiry)
* **CRUD over /items** with **role-based access control**
* **Swagger UI** (`/docs`) with **Authorize** button
* Clean project layout with **views / services / schemas** split

> ⚠️ For learning only. Do not use as-is in production.

---

## Tech Stack

* Python 3.10+
* FastAPI, Uvicorn
* PyJWT, passlib\[bcrypt]

---

## Project Structure

```
fastapi-jwt-demo/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI app + Swagger config
│   ├── config.py               # SECRET_KEY, ALGORITHM, EXPIRY (30s)
│   ├── crypto.py               # password hashing/verify (no deps on security)
│   ├── security.py             # JWT create/verify, current_user, role guard
│   ├── schemas/
│   │   ├── __init__.py
│   │   └── models.py           # Pydantic models (UserCreate, Token, Item, etc.)
│   ├── services/
│   │   ├── __init__.py
│   │   ├── users.py            # in-memory user store & auth helpers
│   │   └── items.py            # in-memory items store & helpers
│   └── views/
│       ├── __init__.py
│       ├── auth.py             # /signup, /login
│       ├── users.py            # /me, /admin/ping
│       └── items.py            # /items CRUD
└── requirements.txt
```

---

## Setup & Run

### 1) Install deps

```bash
pip install -r requirements.txt
# or
pip install fastapi uvicorn pyjwt "passlib[bcrypt]"
```

### 2) Start server

From the project **root** (where the `app/` folder is):

```bash
uvicorn app.main:app --reload
```

### 3) Open Swagger

* Go to **[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)**
* Click **Authorize** (top-right) → paste `Bearer <your_token>` after you login

---

## Roles & Permissions

| Endpoint             | Auth | Role              |
| -------------------- | ---- | ----------------- |
| `POST /signup`       | ❌    | —                 |
| `POST /login`        | ❌    | —                 |
| `GET /me`            | ✅    | `user` or `admin` |
| `GET /admin/ping`    | ✅    | `admin`           |
| `POST /items`        | ✅    | `user` or `admin` |
| `GET /items/{id}`    | ✅    | `user` or `admin` |
| `GET /items`         | ✅    | `admin`           |
| `PUT /items/{id}`    | ✅    | `admin`           |
| `DELETE /items/{id}` | ✅    | `admin`           |

> **Token expiry**: Access tokens expire in **30 seconds** (configured in `config.py`). Great for showing how expired tokens are rejected.

---

## Demo Flow (Swagger or cURL)

### 0) (Optional) Reset state

This demo uses in-memory stores. Restarting the server resets users/items.

### 1) Sign up a normal user

```bash
curl -X POST http://127.0.0.1:8000/signup \
  -H "Content-Type: application/json" \
  -d '{"username":"alice","password":"secret","role":"user"}'
```

### 2) Sign up an admin

```bash
curl -X POST http://127.0.0.1:8000/signup \
  -H "Content-Type: application/json" \
  -d '{"username":"root","password":"secret","role":"admin"}'
```

### 3) Login (get JWT)

```bash
curl -X POST http://127.0.0.1:8000/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d 'username=root&password=secret'
```

Copy `access_token` from the response.

### 4) Authorize in Swagger

* In `/docs`, click **Authorize** → paste: `Bearer <access_token>` → **Authorize**.
* You now can call protected endpoints until token expires (30s).

### 5) Create an item (any authenticated user)

```bash
curl -X POST http://127.0.0.1:8000/items \
  -H "Authorization: Bearer <token>" -H "Content-Type: application/json" \
  -d '{"id":1, "name":"notebook", "description":"grid A5"}'
```

### 6) Get the item by id (any authenticated user)

```bash
curl http://127.0.0.1:8000/items/1 \
  -H "Authorization: Bearer <token>"
```

### 7) List items (admin only)

```bash
curl http://127.0.0.1:8000/items \
  -H "Authorization: Bearer <token>"
```

### 8) Update item (admin only)

```bash
curl -X PUT http://127.0.0.1:8000/items/1 \
  -H "Authorization: Bearer <token>" -H "Content-Type: application/json" \
  -d '{"id":1, "name":"notebook-pro", "description":"dotted A5"}'
```

### 9) Delete item (admin only)

```bash
curl -X DELETE http://127.0.0.1:8000/items/1 \
  -H "Authorization: Bearer <token>"
```

### 10) Demonstrate token expiry (30s)

* Wait >30 seconds after login, then try any protected endpoint.
* You should receive `401 Token expired`.
* Login again to get a fresh token.

---

## How It Works

* **Signup** stores a hashed password (`bcrypt`) and role in an in-memory dict.
* **Login** validates credentials and issues a JWT with claims: `sub` (username), `role`, `iat`, `exp` (30s).
* **Auth** dependency decodes JWT and checks user existence; **role guard** checks required roles.
* **Items** CRUD uses an in-memory dict keyed by `id`, with `owner` recorded on create.

---

## Configuration

Edit `app/config.py`:

```python
SECRET_KEY = "change-this-to-a-secret-key"  # use an env var in real apps
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_SECONDS = 30            # adjust for your demo
```

---

## Troubleshooting

* **ModuleNotFoundError / relative imports**: Ensure you run from project root and have `__init__.py` in each package. Command: `uvicorn app.main:app --reload`.
* **Circular import**: We avoid it by moving password hashing into `crypto.py`. Keep imports as provided.
* **Swagger not showing Authorize**: It’s there by default via `OAuth2PasswordBearer`. Use `/login` to get the token, then click **Authorize**.
* **Token expired too fast**: Increase `ACCESS_TOKEN_EXPIRE_SECONDS` in `config.py`.

---

## Next Steps (optional extras)

* Refresh tokens (rotation, blacklist)
* Persistent DB (SQLite + SQLModel) instead of in-memory
* Admin-only signup via invite code
* Rate limiting, CORS tightening, logging, tests (pytest + httpx)

---

## License

MIT (for the demo code).

---

## How JWT Works Here (and Why We Use It)

### What is a JWT?

A **JSON Web Token (JWT)** is a compact, signed string that proves a user’s identity (and optionally their permissions) to an API. It has three parts:

1. **Header** – metadata (e.g., `{ "alg": "HS256", "typ": "JWT" }`).
2. **Payload** – claims like user id, role, and expiry (e.g., `{ "sub": "alice", "role": "user", "exp": 1730000000 }`).
3. **Signature** – HMAC-SHA256 of `base64url(header).base64url(payload)` using your secret key, preventing tampering.

Example shape (truncated):

```
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJhbGljZSIsInJvbGUiOiJ1c2VyIiwiZXhwIjoxNzMwMDAwMDAwfQ._signature_
```

### Where it’s created in this demo

* In `app/security.py` → `create_access_token(sub, role)` builds a payload with:

  * `sub` – the username
  * `role` – `user` or `admin`
  * `iat` – issued-at timestamp
  * `exp` – **30 seconds** after issuance (configured in `config.py`)
* It signs the payload with `HS256` using `SECRET_KEY`.

### Where it’s used/verified

* **Client flow**: `/signup` → `/login` → (copy `access_token`) → add `Authorization: Bearer <token>` header.
* `app/security.py` → `get_current_user`:

  1. Extracts token from the **Authorization** header (via `OAuth2PasswordBearer`).
  2. **Decodes and verifies** signature & `exp` claim.
  3. Looks up the user in the (demo) in-memory store.
  4. Returns `{username, role}` to the endpoint.
* **Role guard**: `require_role("admin")` (also in `security.py`) checks the decoded `role` before allowing access to admin-only endpoints.

### Why JWT (vs server sessions)?

* **Stateless & scalable**: The API doesn’t store session state on the server; any instance can verify a token using the shared secret. Great for load balancing and microservices.
* **Self-contained**: Claims like `role` travel with the token, so authorization decisions are fast without extra lookups (beyond optional user existence check).
* **Language-agnostic**: Any client (web, mobile, Python script, Postman) can send the same `Authorization: Bearer` header.

### What does it help with in this demo?

* **Authentication**: Proves who the caller is (`sub`).
* **Authorization**: Enforces **role-based access control** (RBAC) on routes:

  * Any user: `POST /items`, `GET /items/{id}`
  * Admin only: `GET /items`, `PUT /items/{id}`, `DELETE /items/{id}`, `/admin/ping`
* **Short TTL** (**30s**) makes it easy to **demonstrate expiry**: after 30 seconds, the server rejects the token with `401 Token expired`.

### Security notes (for class discussion)

* **Always use HTTPS**: Prevent on-path token theft.
* **Secret management**: Keep `SECRET_KEY` outside source code (env var, vault). Rotate keys in production.
* **Short access token expiry**: Minimizes risk if a token leaks. Pair with **refresh tokens** to improve UX.
* **Revocation strategy**: JWTs are stateless; revoking early isn’t built-in. Common patterns: short TTL + refresh, or maintain a denylist for critical revocations.
* **Least privilege**: Keep roles/claims minimal. Don’t put sensitive data in tokens (they are readable by clients).
* **Storage**: Prefer keeping tokens in memory (in native apps) or **HttpOnly secure cookies** (for browsers) to reduce XSS/CSRF risks. Avoid `localStorage` for high-risk apps.
* **Clock skew**: Real systems allow small clock drift; this demo uses strict `exp`.

### TL;DR

* **Login** issues a **signed** token with `sub`, `role`, `iat`, `exp`.
* Client sends token in `Authorization: Bearer` header for each request.
* API **verifies** signature and **checks expiry/role** on every call.
* This gives **stateless**, **scalable**, and **role-aware** protection of your endpoints.
