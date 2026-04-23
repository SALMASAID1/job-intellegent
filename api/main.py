import os
from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.routers.auth import router as auth_router
from api.routers.recommendations import router as recommendations_router
from api.routers.resume import router as resume_router


def create_app() -> FastAPI:
    app = FastAPI(title="Job Intelligent API", version="1.0.0")

    # Allows the local React dev server to call the API.
    cors_origins = [
        o.strip()
        for o in os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")
        if o.strip()
    ]
    if cors_origins:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=cors_origins,
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )

    from api.routers.jobs import router as jobs_router
    from api.routers.profiles import router as profiles_router
    
    app.include_router(auth_router)
    app.include_router(recommendations_router)
    app.include_router(resume_router)
    app.include_router(jobs_router)
    app.include_router(profiles_router)

    @app.get("/health", tags=["health"])
    def health() -> dict:
        return {"status": "ok"}

    return app


app = create_app()
