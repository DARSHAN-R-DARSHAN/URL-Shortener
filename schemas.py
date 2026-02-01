from pydantic import BaseModel

class UserCreate(BaseModel):
    email: str
    password: str

class URLCreate(BaseModel):
    original_url: str

class URLResponse(BaseModel):
    short_code: str
    original_url: str
    clicks: int

class UserLogin(BaseModel):
    email: str
    password: str
