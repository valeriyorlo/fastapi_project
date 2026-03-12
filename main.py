# main.py
from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware  # <-- ДОБАВЛЕНО!
from sqlalchemy.orm import Session
from typing import List, Optional

from database import engine, get_db, Base
import models
import schemas
import crud

# Создаем таблицы в базе данных
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Библиотека + Персонал", version="2.0.0")

# ===== НАСТРОЙКА CORS (ВАЖНО!) =====
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8080"],  # Разрешаем запросы с фронтенда
    allow_credentials=True,
    allow_methods=["*"],  # Разрешаем все методы (GET, POST, PUT, DELETE)
    allow_headers=["*"],  # Разрешаем все заголовки
)

# ========== ЭНДПОИНТЫ ДЛЯ КНИГ ==========

@app.get("/books/", response_model=List[schemas.BookResponse])
async def read_books(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    books = crud.BookCRUD.get_books(db, skip=skip, limit=limit)
    return books

@app.get("/books/{book_id}", response_model=schemas.BookResponse)
async def read_book(
    book_id: int,
    db: Session = Depends(get_db)
):
    db_book = crud.BookCRUD.get_book(db, book_id=book_id)
    if db_book is None:
        raise HTTPException(status_code=404, detail="Книга не найдена")
    return db_book

@app.get("/books/search/", response_model=List[schemas.BookResponse])
async def search_books(
    query: Optional[str] = Query(None, description="Поиск по названию или автору"),
    author: Optional[str] = Query(None, description="Автор для фильтрации"),
    min_price: Optional[float] = Query(None, ge=0, description="Минимальная цена"),
    max_price: Optional[float] = Query(None, ge=0, description="Максимальная цена"),
    available_only: bool = Query(False, description="Только доступные"),
    db: Session = Depends(get_db)
):
    search_params = schemas.BookSearch(
        query=query,
        author=author,
        min_price=min_price,
        max_price=max_price,
        available_only=available_only
    )
    books = crud.BookCRUD.search_books(db, search_params)
    return books

@app.post("/books/", response_model=schemas.BookResponse, status_code=201)
async def create_book(
    book: schemas.BookCreate,
    db: Session = Depends(get_db)
):
    return crud.BookCRUD.create_book(db, book)

@app.put("/books/{book_id}", response_model=schemas.BookResponse)
async def update_book(
    book_id: int,
    book_update: schemas.BookUpdate,
    db: Session = Depends(get_db)
):
    db_book = crud.BookCRUD.update_book(db, book_id, book_update)
    if db_book is None:
        raise HTTPException(status_code=404, detail="Книга не найдена")
    return db_book

@app.delete("/books/{book_id}", status_code=204)
async def delete_book(
    book_id: int,
    db: Session = Depends(get_db)
):
    success = crud.BookCRUD.delete_book(db, book_id)
    if not success:
        raise HTTPException(status_code=404, detail="Книга не найдена")
    return None

# ========== ЭНДПОИНТЫ ДЛЯ ПЕРСОНАЛА ==========

@app.get("/people/", response_model=List[schemas.PersonResponse])
async def read_people(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """Получение всего списка сотрудников"""
    people = crud.PersonCRUD.get_people(db, skip=skip, limit=limit)
    return people

@app.get("/people/{person_id}", response_model=schemas.PersonResponse)
async def read_person(
    person_id: int,
    db: Session = Depends(get_db)
):
    """Получение сотрудника по ID"""
    db_person = crud.PersonCRUD.get_person(db, person_id=person_id)
    if db_person is None:
        raise HTTPException(status_code=404, detail="Сотрудник не найден")
    return db_person

@app.get("/people/search/", response_model=List[schemas.PersonResponse])
async def search_people(
    query: Optional[str] = Query(None, description="Поиск по имени или должности"),
    position: Optional[str] = Query(None, description="Фильтр по должности"),
    department: Optional[str] = Query(None, description="Фильтр по отделу"),
    min_salary: Optional[float] = Query(None, ge=0, description="Минимальная зарплата"),
    max_salary: Optional[float] = Query(None, ge=0, description="Максимальная зарплата"),
    active_only: bool = Query(False, description="Только активные"),
    db: Session = Depends(get_db)
):
    """Поиск сотрудников по параметрам"""
    search_params = schemas.PersonSearch(
        query=query,
        position=position,
        department=department,
        min_salary=min_salary,
        max_salary=max_salary,
        active_only=active_only
    )
    people = crud.PersonCRUD.search_people(db, search_params)
    return people

@app.post("/people/", response_model=schemas.PersonResponse, status_code=201)
async def create_person(
    person: schemas.PersonCreate,
    db: Session = Depends(get_db)
):
    """Добавление нового сотрудника"""
    return crud.PersonCRUD.create_person(db, person)

@app.put("/people/{person_id}", response_model=schemas.PersonResponse)
async def update_person(
    person_id: int,
    person_update: schemas.PersonUpdate,
    db: Session = Depends(get_db)
):
    """Обновление сотрудника"""
    db_person = crud.PersonCRUD.update_person(db, person_id, person_update)
    if db_person is None:
        raise HTTPException(status_code=404, detail="Сотрудник не найден")
    return db_person

@app.delete("/people/{person_id}", status_code=204)
async def delete_person(
    person_id: int,
    db: Session = Depends(get_db)
):
    """Удаление сотрудника"""
    success = crud.PersonCRUD.delete_person(db, person_id)
    if not success:
        raise HTTPException(status_code=404, detail="Сотрудник не найден")
    return None