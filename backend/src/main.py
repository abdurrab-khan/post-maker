from fastapi import FastAPI

app = FastAPI()


@app.get("/")
def entrypoint():
    return {"status": 200, "message": "Hello NEXT.JS"}
