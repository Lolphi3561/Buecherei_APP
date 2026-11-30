from datetime import date

from fastapi import APIRouter, HTTPException
from fastapi.params import Depends
from pydantic import BaseModel, Field, field_validator

from fastapi_restful.cbv import cbv
from routers.base import BaseAPI
from json_store import JsonStore, get_file


router = APIRouter(prefix="/books", tags=["Book"])


def check_no_digits(value: str | None):
    if value is not None and any(char.isdigit() for char in value):
        raise ValueError("No digits allowed in Names")
    return value


class BookCreate(BaseModel):
    isbn: str
    title: str
    author: str
    publisher: str
    publishedYear: date
    isAvailable: bool

    @field_validator("author", "publisher")
    def validate_names(cls, value: str):
        return check_no_digits(value)


class BookUpdate(BaseModel):
    isbn: str | None = None
    title: str | None = None
    author: str | None = None
    publisher: str | None = None
    publishedYear: date | None = None
    isAvailable: bool | None = None

    @field_validator("author", "publisher")
    def validate_names(cls, value: str | None):
        return check_no_digits(value)


class BookResponse(BookCreate):
    id: int = Field(..., gt=0)


@cbv(router)
class BookAPI(BaseAPI):
    db: JsonStore = Depends(get_file)

    @router.get("", response_model=list[BookResponse])
    def getbooks(self, q: str | None = None):
        books = self.db.load()
        if q is None:
            return books

        q = q.lower()
        result = []
        for book in books:
            if q in book["title"].lower() or q in book["author"].lower() or q in book["isbn"].lower():
                result.append(book)
        return result

    @router.get("/{id}", response_model=BookResponse)
    def getbook_by_id(self, id: int):
        for book in self.db.load():
            if book["id"] == id:
                return book
        raise HTTPException(status_code=404, detail="Buch nicht gefunden")

    @router.post("", response_model=BookResponse, status_code=201)
    def createbook(self, book: BookCreate):
        data = self.db.load()
        new_book = book.model_dump(mode="json")
        new_book["id"] = self.db.next_id(data)
        data.append(new_book)
        self.db.save(data)
        return new_book

    @router.patch("/{id}", response_model=BookResponse)
    def updatebook(self, id: int, book: BookUpdate):
        data = self.db.load()
        changes = book.model_dump(mode="json", exclude_unset=True)

        for stored in data:
            if stored["id"] == id:
                stored.update(changes)
                self.db.save(data)
                return stored

        raise HTTPException(status_code=404, detail="Buch nicht gefunden")

    @router.delete("/{id}")
    def delete_book(self, id: int):
        data = self.db.load()
        new_data = [b for b in data if b["id"] != id]

        if len(new_data) == len(data):
            raise HTTPException(status_code=404, detail="Buch nicht gefunden")

        self.db.save(new_data)
        return f"Buch mit Id {id} wurde gelöscht."