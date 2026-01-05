from fastapi import FastAPI, Request

app = FastAPI()

@app.get("/callback")
async def schwab_callback(request: Request):
    code = request.query_params.get("code")
    state = request.query_params.get("state")

    return {
        "status": "ok",
        "message": "Schwab authorization received",
        "code": code,
        "state": state,
    }
