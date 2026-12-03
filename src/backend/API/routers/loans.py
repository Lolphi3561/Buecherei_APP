from datetime import date

from fastapi import APIRouter, HTTPException
from fastapi.params import Depends
from pydantic import BaseModel, Field

from fastapi_restful.cbv import cbv
from routers.base import BaseAPI
from json_store import JsonStore, get_loans_file

router = APIRouter(prefix="/loans", tags=["Loan"])


class LoanCreate(BaseModel):
    bookId: int = Field(..., gt=0)
    userId: int = Field(..., gt=0)
    borrowedAt: date
    dueDate: date
    returnedAt: date | None = None
    status: str


class LoanUpdate(BaseModel):
    bookId: int | None = Field(None, gt=0)
    userId: int | None = Field(None, gt=0)
    borrowedAt: date | None = None
    dueDate: date | None = None
    returnedAt: date | None = None
    status: str | None = None


class LoanResponse(LoanCreate):
    id: int = Field(..., gt=0)



@cbv(router)
class LoanAPI(BaseAPI):
    db: JsonStore = Depends(get_loans_file)

    @router.post("/", response_model=LoanResponse, status_code=201)
    def create_loan(self, loan: LoanCreate):
        data = self.db.load()
        new_loan = loan.model_dump(mode="json")
        new_loan["id"] = self.db.next_id(data)
        data.append(new_loan)
        self.db.save(data)
        return new_loan

    @router.patch("/{id}", response_model=LoanResponse)
    def patch_loan(self, id: int, loan: LoanUpdate):
        data = self.db.load()
        changes = loan.model_dump(mode="json", exclude_unset=True)

        for stored in data:
            if stored["id"] == id:
                stored.update(changes)
                self.db.save(data)
                return stored

        raise HTTPException(status_code=404, detail="Ausleihe nicht gefunden")