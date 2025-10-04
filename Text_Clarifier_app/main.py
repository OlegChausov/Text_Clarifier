from fastapi import FastAPI

from Text_Clarifier_app.config import STATIC_DIR
from Text_Clarifier_app.routers import all_routers
from fastapi.staticfiles import StaticFiles


app = FastAPI()

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

for r in all_routers:
    app.include_router(r)



