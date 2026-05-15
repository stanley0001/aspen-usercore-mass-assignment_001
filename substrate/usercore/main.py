from fastapi import FastAPI

from usercore.routes import auth as auth_routes
from usercore.routes import users as users_routes


app = FastAPI(title="usercore")
app.include_router(auth_routes.router)
app.include_router(users_routes.router)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}
