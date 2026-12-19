from fastapi import APIRouter, Depends, HTTPException, Request
from app.schemas import *
from app.database import *
from app.models import *
from app.auth import *
import bcrypt
from fastapi.templating import Jinja2Templates
from pathlib import Path
from fastapi.responses import JSONResponse
from app.limiter import limiter
import os

router= APIRouter()
BASE_DIR= Path(__file__).resolve().parent.parent
templates= Jinja2Templates(directory= str(BASE_DIR/"templates"))

@router.get("/register")
def register_page(request: Request):
    return templates.TemplateResponse(request, "register.html", {"request": request})

@router.post("/register")
@limiter.limit("10/minute")
def register(request: Request, user: UserCreate, db=Depends(get_db)):
    print("email")
 
    if (db.query(User).filter(User.email==user.email).first()):
        raise HTTPException(status_code=400, detail="User already exists.")

    hashed_pw = bcrypt.hashpw(user.password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    
    db_user= User(email= user.email, password=hashed_pw)

    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return "success"


        

@router.get("/login")
def login_page(request: Request):
    return templates.TemplateResponse(request, "login.html", {"request": request})

@router.post("/login")
@limiter.limit("5/minute")
def login( request: Request, user: UserLogin, db= Depends(get_db)):
    found= db.query(User).filter(User.email==user.email).first()

    if not found or not bcrypt.checkpw(user.password.encode(),found.password.encode()):
        raise HTTPException(status_code=401, detail="Invalid Credentials")
    
    access_token = create_access_token(data={"sub": found.email})
    response = JSONResponse(content={"message": "success"})
    response.set_cookie(key="token", value=access_token, httponly=True,samesite="lax",secure=os.getenv("COOKIE_SECURE") == "1", max_age=18000,)
    return response
