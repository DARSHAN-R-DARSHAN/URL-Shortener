from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from fastapi.responses import RedirectResponse

from database import Base, engine, SessionLocal
from models import User, URL
from schemas import UserCreate, URLCreate, URLResponse
from crud import create_user, create_url

from schemas import UserLogin
from auth import create_token, decode_token, oauth2_scheme
from crud import authenticate_user


Base.metadata.create_all(bind=engine)

app = FastAPI(title="URL Shortener API")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/signup")
def signup(user: UserCreate, db: Session = Depends(get_db)):
    return create_user(db, user.email, user.password)

@app.get("/{code}")
def redirect(code: str, db: Session = Depends(get_db)):
    url = db.query(URL).filter(URL.short_code == code).first()
    if not url:
        raise HTTPException(status_code=404, detail="URL not found")

    url.clicks += 1
    db.commit()
    return RedirectResponse(url.original_url)

@app.post("/login")
def login(user: UserLogin, db: Session = Depends(get_db)):
    db_user = authenticate_user(db, user.email, user.password)
    if not db_user:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_token({"user_id": db_user.id})
    return {"access_token": token, "token_type": "bearer"}

def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    payload = decode_token(token)
    user_id = payload.get("user_id")

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")

    return user

@app.post("/urls", response_model=URLResponse)
def shorten(
    url: URLCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    new_url = create_url(db, url.original_url, user_id=current_user.id)
    return new_url
