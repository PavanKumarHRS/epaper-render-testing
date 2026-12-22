import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import products, ble, wifi, format_settings, auth, popups, gateway, tags, permissions
from app.services.database import ensure_food_type_column
from app.services.ble_sender import cleanup_old_payloads


@asynccontextmanager
async def lifespan(_app: FastAPI):
    _startup()
    yield


app = FastAPI(title="E-Paper Manager API", version="1.0", lifespan=lifespan)

# Allowed browser origins, comma separated, e.g.
#   CORS_ORIGINS=https://thepaperdisplay.com,https://www.thepaperdisplay.com
# Login uses a bearer token (no cookies), so "*" is not a credential leak, but set it in production.
_origins = [o.strip() for o in os.getenv("CORS_ORIGINS", "*").split(",") if o.strip()] or ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=_origins,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(products.router, prefix="/api", tags=["Products"])
app.include_router(ble.router, tags=["BLE"])
app.include_router(gateway.router, tags=["Gateway"])
app.include_router(tags.router, tags=["Tags"])
app.include_router(permissions.router, tags=["Permissions"])
app.include_router(wifi.router, prefix="/api", tags=["WiFi"])
app.include_router(format_settings.router, prefix="/api", tags=["Format"])
app.include_router(auth.router, tags=["Auth"])
app.include_router(popups.router, prefix="/api", tags=["Popups"])


def _startup():
    """Create/upgrade tables and columns. Runs once when the server starts."""
    for label, fn in (
        ("food_type column", ensure_food_type_column),
        ("popup tables", popups.ensure_all_popup_tables),
        ("permission columns", permissions.ensure_permission_columns),
        ("tag columns", tags.ensure_tag_columns),
        ("gateway tables", gateway.ensure_gateway_table),
    ):
        try:
            fn()
        except Exception as e:
            print(f"{label} check failed:", e)
    cleanup_old_payloads()


@app.get("/api/health")
def health():
    return {"status": "ok"}
