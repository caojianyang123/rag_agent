from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .api.routes import auth_router, chat_router, documents_router, tools_router
from .config.settings import settings

app = FastAPI(title="Enterprise QA System", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(chat_router)
app.include_router(documents_router)
app.include_router(tools_router)


@app.get("/")
async def root():
    return {"message": "Enterprise QA System API"}


@app.get("/health")
async def health():
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=settings.PORT)