from fastapi import FastAPI
from .auth.auth import router as auth_router


app = FastAPI(
    title="Dike AI API",
    description="Описание API Dike AI",
    version="1.0.0",
    swagger_ui_parameters={"lang": "ru"}
)


app.include_router(auth_router)