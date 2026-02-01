import random, string
from models import User, URL
from auth import hash_password
from auth import verify_password

def create_user(db, email, password):
    user = User(email=email, password=hash_password(password))
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

def generate_code():
    return "".join(random.choices(string.ascii_letters + string.digits, k=6))

def create_url(db, original_url, user_id):
    short_code = generate_code()
    url = URL(
        original_url=original_url,
        short_code=short_code,
        owner_id=user_id
    )
    db.add(url)
    db.commit()
    db.refresh(url)
    return url

def authenticate_user(db, email, password):
    user = db.query(User).filter(User.email == email).first()
    if not user:
        return None
    if not verify_password(password, user.password):
        return None
    return user
