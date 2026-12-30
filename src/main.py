from datetime import datetime
from typing import Annotated
from sqlalchemy.orm import Session
from fastapi import FastAPI, Depends, HTTPException, Path
from starlette import status

from database import engine, SessionLocal
import models

app = FastAPI()

models.Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


db_dependency = Annotated[Session, Depends(get_db)]


@app.get("/")
async def root():
    return {"message": "Welcome to FastAPI - TODOs app"}


@app.get("/todos", status_code=status.HTTP_200_OK)
async def get_all_todos(db: db_dependency):
    all_todos = db.query(models.Todo).all()
    if not all_todos:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No todos available yet.")
    return all_todos


@app.get("/todos/{todo_id}", status_code=status.HTTP_200_OK)
async def get_todo_by_id(db: db_dependency, todo_id: int = Path(gt=0)):
    todo = db.query(models.Todo).get(todo_id)
    if not todo:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo Not Found")
    return todo


@app.post("/todos/create", status_code=status.HTTP_201_CREATED)
async def create_todo(db: db_dependency, todo_request: models.TodosRequest):
    new_todo = models.Todo(**todo_request.model_dump())
    db.add(new_todo)
    db.commit()


@app.put("/todos/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
async def update_todo(db: db_dependency, todo_request: models.TodosRequest, todo_id: int = Path(gt=0)):
    todo_to_update = db.query(models.Todo).get(todo_id)

    if not todo_to_update:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo Not Found")

    todo_to_update.title = todo_request.title
    todo_to_update.description = todo_request.description
    todo_to_update.priority = todo_request.priority
    todo_to_update.completed = todo_request.completed
    todo_to_update.updated_at = datetime.now()
    todo_to_update.updated_by = todo_request.updated_by
    todo_to_update.user_id = todo_request.user_id

    db.add(todo_to_update)
    db.commit()


@app.delete("/todos/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_todo(db: db_dependency, todo_id: int = Path(gt=0)):
    todo_to_delete = db.query(models.Todo).get(todo_id)

    if not todo_to_delete:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo Not Found")

    db.delete(todo_to_delete)
    db.commit()
