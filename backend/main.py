from fastapi import FastAPI

from backend.routes import router


app = FastAPI(
    title="Real Estate AI",
    description="AI-based property recommendation system for tenants",
    version="1.0.0"
)

app.include_router(router)




