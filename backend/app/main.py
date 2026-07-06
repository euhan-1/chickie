from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.routers import accounts, inventory, profiles, promotions, purchases, store, whoami

app = FastAPI(title="Chickie API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=False,
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)

app.include_router(whoami.router)
app.include_router(accounts.router)
app.include_router(profiles.router)
app.include_router(store.router)
app.include_router(purchases.router)
app.include_router(inventory.router)
app.include_router(promotions.router)


@app.get("/healthz")
def healthz():
    return {"status": "ok"}
