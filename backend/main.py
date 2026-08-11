from fastapi import FastAPI

from backend.database import initialize_database
from backend.routes import router


app = FastAPI(
    title="Real Estate AI",
    description="AI-based property recommendation system for tenants",
    version="1.0.0"
)

initialize_database()

app.include_router(router)




