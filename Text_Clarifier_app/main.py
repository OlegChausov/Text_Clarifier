from fastapi import FastAPI
from Text_Clarifier_app.routers import all_routers

app = FastAPI()


for r in all_routers:
    app.include_router(r)
    print(r)


