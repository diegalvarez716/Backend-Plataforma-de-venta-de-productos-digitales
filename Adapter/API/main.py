import os
from contextlib import asynccontextmanager
from pathlib import Path
from dotenv import load_dotenv

env_path = Path(__file__).resolve().parent.parent.parent / ".env"
loaded = load_dotenv(dotenv_path=env_path)

from Adapter.SQL import PostgrestManager
from Adapter.SQL.Tablas import *
from starlette.middleware.sessions import SessionMiddleware
from Adapter.API.Routes.Auth import router as auth_router
from Adapter.API.Routes.Valoracion import router as valoracion_router
from Adapter.API.Routes.Producto import router as producto_router
from Adapter.API.Routes.Tienda import router as tienda_router
from Adapter.API.Routes.Pago import router as pago_router
from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI
import uvicorn

async def init_db() -> None:
    async with PostgrestManager.engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield
    await PostgrestManager.engine.dispose()


app = FastAPI(lifespan=lifespan)
app.add_middleware(SessionMiddleware,
                   secret_key=os.environ.get("SESSION_SECRET"))
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(auth_router)
app.include_router(valoracion_router)
app.include_router(producto_router)
app.include_router(tienda_router)
app.include_router(pago_router)

@app.get("/")
async def root():
    return {"message": "Hello World"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", 8001)))