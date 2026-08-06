from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.services.hanron import get_products_by_page, get_all_products

router = APIRouter()

@router.get("/hanron")
def read_hanron_products(
    db: Session = Depends(get_db)
):
    return get_all_products(db)


@router.get("/hanron/{page}")
def read_hanron_products(
    page: int = 1, 
    db: Session = Depends(get_db)
):
    return get_products_by_page(db, page)

