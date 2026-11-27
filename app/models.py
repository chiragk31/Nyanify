from pydantic import BaseModel


class Login(BaseModel):
    username: str
    password: str


class Note(BaseModel):
    content: str


class SerializedPayload(BaseModel):
    payload: str


class Product(BaseModel):
    name: str
    price: float
    internal_cost: float
