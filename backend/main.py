from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Form
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from typing import List, Optional
from fastapi.middleware.cors import CORSMiddleware
import os
import uuid
import shutil

import models
import schemas
from database import engine, SessionLocal
from algorithm import get_matches

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Smart Campus Lost & Found")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

os.makedirs("uploads", exist_ok=True)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/api/items/", response_model=schemas.ItemOut)
def create_item(
    item_type: str = Form(...),
    title: str = Form(...),
    description: str = Form(...),
    category: str = Form(...),
    color: str = Form(...),
    location_keyword: str = Form(...),
    contact_info: str = Form(...),
    image: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db)
):
    if item_type == "found" and not (image and hasattr(image, 'filename') and image.filename):
        raise HTTPException(status_code=400, detail="Image is mandatory for submitting a found report.")

    image_filename = None
    if image and image.filename:
        ext = os.path.splitext(image.filename)[1]
        image_filename = f"{uuid.uuid4()}{ext}"
        with open(f"uploads/{image_filename}", "wb") as buffer:
            shutil.copyfileobj(image.file, buffer)
            
    db_item = models.Item(
        item_type=item_type, title=title, description=description,
        category=category, color=color, location_keyword=location_keyword,
        contact_info=contact_info, image_filename=image_filename
    )
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item

@app.get("/api/items/", response_model=List[schemas.ItemOut])
def read_items(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    # Returns mostly public non-sensitive data if we wanted, but we keep it here just in case.
    items = db.query(models.Item).offset(skip).limit(limit).all()
    return items

@app.get("/api/admin/items", response_model=List[schemas.ItemOut])
def read_all_admin_items(db: Session = Depends(get_db)):
    # Admin endpoint to list everything
    return db.query(models.Item).order_by(models.Item.time_reported.desc()).all()

@app.get("/api/matches/{item_id}", response_model=List[schemas.MatchResult])
def find_matches(item_id: int, db: Session = Depends(get_db)):
    item = db.query(models.Item).filter(models.Item.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
        
    matches = get_matches(item, db)
    return matches
