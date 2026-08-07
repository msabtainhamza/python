from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from prometheus_fastapi_instrumentator import Instrumentator

from app.middleware.auth import auth_middleware
from app.middleware.rate_limiter import rate_limiter

from app.routes.product import router as product_router
from app.routes.hanron import router as hanron_router

app = FastAPI(title="Product API", description="API for managing products", version="1.0.0")

Instrumentator().instrument(app).expose(app)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.middleware("http")(auth_middleware)
app.middleware("http")(rate_limiter)

@app.get("/")
def read_root():
    return {"message": "Welcome to the Product API"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}

app.include_router(product_router, prefix="/api", tags=["Products"])
app.include_router(hanron_router, prefix="/api", tags=["Hanron Products"])