from fastapi import FastAPI


app = FastAPI(
    title="Job Intelligence API",
    version="0.1.0",
)


@app.get("/health", tags=["health"])
def health() -> dict:
    return {"status": "ok"}
