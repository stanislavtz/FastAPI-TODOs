from datetime import datetime

from fastapi import APIRouter, HTTPException, Path
from starlette import status
from pydantic import BaseModel, Field

from database import db_dependency
from models import Todo


class TodoRequest(BaseModel):
    title: str = Field(min_length=3)
    description: str = Field(min_length=3, max_length=100)
    priority: int = Field(gt=0, lt=6)
    completed: bool = Field(default=False)
    created_at: datetime
    updated_at: datetime
    created_by: str = Field(min_lenght= 3, efault="User")
    updated_by: str
    user_id: int = Field(gt=0)


router = APIRouter()


@router.get("/")
async def root():
    return {"message": "Welcome to FastAPI - TODOs app"}


@router.get("/todos", status_code=status.HTTP_200_OK)
async def get_all_todos(db: db_dependency):
    all_todos = db.query(Todo).all()
    if not all_todos:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No todos available yet.")
    return all_todos


@router.get("/todos/{todo_id}", status_code=status.HTTP_200_OK)
async def get_todo_by_id(db: db_dependency, todo_id: int = Path(gt=0)):
    todo = db.query(Todo).get(todo_id)
    if not todo:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo Not Found")
    return todo


@router.post("/todos/create", status_code=status.HTTP_201_CREATED)
async def create_todo(db: db_dependency, todo_request: TodoRequest):
    new_todo = Todo(**todo_request.model_dump())
    db.add(new_todo)
    db.commit()


@router.put("/todos/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
async def update_todo(db: db_dependency, todo_request: TodoRequest, todo_id: int = Path(gt=0)):
    todo_to_update = db.query(Todo).get(todo_id)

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


@router.delete("/todos/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_todo(db: db_dependency, todo_id: int = Path(gt=0)):
    todo_to_delete = db.query(Todo).get(todo_id)

    if not todo_to_delete:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo Not Found")

    db.delete(todo_to_delete)
    db.commit()
