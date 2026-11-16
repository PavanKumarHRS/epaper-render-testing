# from fastapi import FastAPI
# from fastapi.middleware.cors import CORSMiddleware
#
# from app.api import products, ble, wifi ,format_settings
#
# app = FastAPI(title="E-Paper Manager API", version="1.0")
#
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )
#
# # products: paths are /products → need prefix="/api"
# app.include_router(products.router, prefix="/api", tags=["Products"])
#
# # ble: prefix already /api/ble → NO extra prefix
# app.include_router(ble.router, tags=["BLE"])
#
# # wifi: if prefix="/wifi" → use prefix="/api"
# # if prefix="/api/wifi" → no extra prefix
# app.include_router(wifi.router, prefix="/api", tags=["WiFi"])
#
# app.include_router(format_settings.router, prefix="/api", tags=["Format"])
#
#
# @app.get("/api/health")
# def health():
#     return {"status": "ok"}



from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# from app.api import products, ble, wifi, format_settings
from app.api import products, ble, wifi, format_settings, auth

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
app.include_router(wifi.router, prefix="/api", tags=["WiFi"])
app.include_router(format_settings.router, prefix="/api", tags=["Format"])
app.include_router(auth.router, tags=["Auth"])


@app.get("/api/health")
def health():
    return {"status": "ok"}