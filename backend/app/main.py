#clalud code for logo and bg
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# from app.api import products, ble, wifi, format_settings
from app.api import products, ble, wifi, format_settings, auth, popups, gateway
from app.services.database import ensure_food_type_column
from app.services.ble_sender import cleanup_old_payloads


app = FastAPI(title="E-Paper Manager API", version="1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(products.router, prefix="/api", tags=["Products"])
app.include_router(ble.router, tags=["BLE"])
app.include_router(gateway.router, tags=["Gateway"])
app.include_router(wifi.router, prefix="/api", tags=["WiFi"])
app.include_router(format_settings.router, prefix="/api", tags=["Format"])
app.include_router(auth.router, tags=["Auth"])
app.include_router(popups.router, prefix="/api", tags=["Popups"])



# @app.on_event("startup")
# def _startup():
#     try:
#         ensure_food_type_column()
#     except Exception as e:
#         print("food_type column check failed:", e)
#     cleanup_old_payloads()

@app.on_event("startup")
def _startup():
    try:
        ensure_food_type_column()
    except Exception as e:
        print("food_type column check failed:", e)
    try:
        popups.ensure_all_popup_tables()
    except Exception as e:
        print("popup table check failed:", e)
    try:
        gateway.ensure_gateway_table()
    except Exception as e:
        print("gateway table check failed:", e)
    cleanup_old_payloads()


@app.get("/api/health")
def health():
    return {"status": "ok"}