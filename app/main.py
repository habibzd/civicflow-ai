from fastapi import FastAPI

app = FastAPI(title="CivicFlow AI")

@app.get("/health")
def health():
    return {"status": "ok"}
