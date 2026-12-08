from fastapi import FastAPI

from app.api.routes.documents import router as documents_router

app = FastAPI(
    title="AI Document Intelligence",
    description="AI-powered document extraction API",
    version="0.1.0",
)

app.include_router(documents_router)


@app.get("/")
async def get_root():
    return {"message": "Welcome to AI Document Intelligence."}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


@app.get("/info")
async def get_info():
    return {
        "project": app.title,
        "version": app.version,
        "status": "development",
    }
