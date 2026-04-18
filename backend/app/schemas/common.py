from typing import Generic, TypeVar

from pydantic import BaseModel, ConfigDict


T = TypeVar("T")


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class APIResponse(BaseModel, Generic[T]):
    success: bool = True
    message: str
    data: T


class PaginatedResult(BaseModel, Generic[T]):
    items: list[T]
    total: int
    limit: int
    offset: int
