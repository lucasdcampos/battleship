from dotenv import load_dotenv
from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from src.config.auth_config import get_current_user
from src.config.logging_config import configure_logging
from src.controller.card_controller import card_controller
from src.controller.cosmetic_controller import cosmetic_controller
from src.controller.health_check_controller import health_check_controller
from src.controller.match_controller import match_controller
from src.controller.user_controller import user_controller

load_dotenv()

configure_logging()


app = FastAPI(title="Battleship API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(card_controller, dependencies=[Depends(get_current_user)])

app.include_router(cosmetic_controller, dependencies=[Depends(get_current_user)])

app.include_router(health_check_controller)

app.include_router(user_controller)

app.include_router(match_controller, dependencies=[Depends(get_current_user)])


# Serve the test HTML file
@app.get("/test-client")
async def serve_test_client():
    return FileResponse("/app/test-match-client.html")
