from fastapi import APIRouter, Depends,HTTPException, Request, Form
from app.database import *
from app.schemas import *
from  app.models import*
from app.auth import *
from fastapi.templating import Jinja2Templates
from pathlib import Path
from typing import List
from fastapi.responses import RedirectResponse
from fastapi import APIRouter, Depends, HTTPException, Request, Form, Body

router= APIRouter()

BASE_DIR= Path(__file__).resolve().parent.parent
templates= Jinja2Templates(directory=str(BASE_DIR/ "templates"))

@router.get("/resources")
def resources_page(request: Request):
    return templates.TemplateResponse(request, "add_resource.html")

@router.post("/resources", response_model= List[ResourceResponse])
def resource_create(resources: List[ResourceCreate] = Body(..., max_length=50), email: str = Depends(get_current_user_email), db=Depends(get_db)):
    try:
        db_resource= [Resource(**resource.model_dump(exclude={"owner_id"}), owner_id=email) for resource in resources]
        db.add_all(db_resource)
        db.commit()
        return db_resource
    except Exception as e:
        print(f"{e}")
        raise HTTPException(status_code=400, detail="Could not create resources")


@router.post("/dashboard")
def bulk_update(
    title: list[str] = Form(...),
    url: list[str] = Form(...),
    tags: list[str] = Form(...),
    description: list[str] = Form(...),
    id: list[int] = Form(...),
    email: str = Depends(get_current_user_email),
    db= Depends(get_db)
):
    for i, t, u, tg, d in zip(id, title, url, tags, description):
        try:
            validate_http_url(u)
        except ValueError:
            raise HTTPException(status_code=422, detail="URL must start with http:// or https://")
        
        if len(t) > 100 or len(u) > 2048 or len(tg) > 200 or len(d) > 1000:
            raise HTTPException(status_code=422, detail="Field too long")
        
        res = db.query(Resource).filter(Resource.id == i, Resource.owner_id == email).first()
        if res is None:
            raise HTTPException(status_code=404, detail="Resource not found")
        res.title = t
        res.url = u
        res.tags = tg
        res.description = d

    db.commit()

    return RedirectResponse(url="/dashboard", status_code=303)

@router.delete("/resources/{id}")
def resource_delete(id: int, email: str = Depends(get_current_user_email), db=Depends(get_db)):
    deleted = db.query(Resource).filter(Resource.id == id, Resource.owner_id == email).delete()
    db.commit()
    if deleted == 0:
        raise HTTPException(status_code=404, detail="Resource not found")
    return {"message": "deleted"}

@router.get("/dashboard")
def read_items(request: Request, email: str = Depends(get_current_user_email), db = Depends(get_db)):
    resources= db.query(Resource).filter(Resource.owner_id == email).all()
    return templates.TemplateResponse(request, "dashboard.html", {"resources": resources})


