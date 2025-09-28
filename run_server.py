import uvicorn

if __name__ == "__main__":
    uvicorn.run(
        "Text_Clarifier_app.main:app",
        host="127.0.0.1",
        port=8080,
        reload=False
    )
