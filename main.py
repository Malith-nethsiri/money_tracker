import uvicorn

if __name__ == "__main__":
    uvicorn.run("src.app:app", host="127.1.0.0", port=8000, reload=True)
