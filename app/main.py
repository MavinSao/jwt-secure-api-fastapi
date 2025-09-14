from fastapi import FastAPI
from .views import auth, users, items

tags_metadata = [
    {"name": "auth", "description": "Signup & login. JWT expires in 30 seconds (demo)."},
    {"name": "users", "description": "User profile and admin-only demo."},
    {"name": "items", "description": "JWT-protected CRUD. Admin-only for list/update/delete."},
]

app = FastAPI(
    title="JWT Demo API",
    version="0.3.0",
    summary="REST API showcasing JWT + roles + 30s expiry (views split)",
    description=(
        "Use `/signup` → `/login` to get a token, then click **Authorize** in Swagger\n"
        "and paste `Bearer <token>` to call protected endpoints.\n\n"
        "- **Roles**: `user`, `admin`\n"
        "- **Expiry**: Access token valid for 30 seconds (for demo)."
    ),
    openapi_tags=tags_metadata,
    swagger_ui_parameters={"defaultModelsExpandDepth": -1, "docExpansion": "list"},
)

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(items.router)

@app.get("/", tags=["root"], summary="Hello")
def root():
    return {"message": "Go to /docs → /signup → /login → Authorize → try endpoints (token lasts 30s)."}
