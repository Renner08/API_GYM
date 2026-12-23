from fastapi import FastAPI
from sheet_router import sheet_router
from log_router import log_router
from load_router import load_router
from auth_router import auth_router

from mangum import Mangum



app = FastAPI()
handler = Mangum(app)


app.include_router(load_router)
app.include_router(sheet_router)
app.include_router(log_router)
app.include_router(auth_router)
# uvicorn main:app --reload


@app.get("/health")
def health():
    return {"status": "ok"}