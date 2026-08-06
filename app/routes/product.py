from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
import app.services.product as PRODUCT_SERVICE

router = APIRouter()

@router.get("/products/{product_code}")
def read_product(product_code: str, db: Session = Depends(get_db)):
    return PRODUCT_SERVICE.get_product_by_code(db, product_code)

@router.get("/products")
def read_products(skip: int, limit: int, db: Session = Depends(get_db)):
    return PRODUCT_SERVICE.get_products(db, skip, limit)

@router.get("/products/{product_code}/options")
def read_product_options(product_code: str, db: Session = Depends(get_db)):
    return PRODUCT_SERVICE.get_product_options(db, product_code)

