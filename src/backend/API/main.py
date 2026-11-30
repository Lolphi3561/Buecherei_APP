from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from routers import books, loans
from starlette import status
import uvicorn

# Einstiegspunkt

# Erstellt alle Tabellen in der Datenbank (falls nicht existent)

app = FastAPI(title="myApp0", description="myapp", version="1.0.0")

# custom validation error handler
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors= []
    for error in exc.errors():
        field = error.get('loc')[-1]
        error_msg = error.get('msg')

        errors.append({"field": field, "msg": error_msg})

    return JSONResponse(status_code=status.HTTP_400_BAD_REQUEST, content={
        "status": "validatin error",
        "error": errors
    })


app.include_router(books.router)
app.include_router(loans.router)

@app.get("/")
def root():
    return {"message": "Hello to World my\n Besuche /docs für die Swagger-UI"}


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)