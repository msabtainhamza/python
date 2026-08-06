from decimal import Decimal
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload
from sqlalchemy.dialects.postgresql import insert

from app.models.product import Product
from app.models.product_options import ProductOption

def get_product_by_code(
    db: Session,
    product_code: str
):
    statement = select(Product).options(selectinload(Product.options)).where(Product.product_code == product_code)
    return db.scalar(statement)

def get_product_options(
    db: Session,
    product_code: str
):
    statement = select(ProductOption).where(ProductOption.product_code == product_code)
    return db.execute(statement).scalars().all()

def get_products(
    db: Session,
    skip: int = 0,
    limit: int = 100
):
    statement = select(Product).options(selectinload(Product.options)).offset(skip).limit(limit)
    return db.execute(statement).scalars().all()


def upsert_product(
    db: Session,
    product_code: str,
    title: str,
    description: str | None,
    category: str | None,
    image: str | None,
    status,
):
    statement = insert(Product).values(
        product_code=product_code,
        title=title,
        description=description,
        category=category,
        image=image,
        status=status,
    )

    statement = statement.on_conflict_do_update(
        index_elements=[Product.product_code],
        set_={
            "title": statement.excluded.title,
            "description": statement.excluded.description,
            "category": statement.excluded.category,
            "image": statement.excluded.image,
            "status": statement.excluded.status,
        },
    )

    db.execute(statement)
    db.commit()

def upsert_product_option(
    db: Session,
    product_code: str,
    option_name: str,
    option_value: str | None,
    sku: str,
    stock_quantity: int,
    weight: Decimal | None,
    stock_availability: str,
    metal: str | None,
    price: Decimal,
):
    statement = insert(ProductOption).values(
        product_code=product_code,
        option_name=option_name,
        option_value=option_value,
        sku=sku,
        stock_quantity=stock_quantity,
        weight=weight,
        stock_availability=stock_availability,
        metal=metal,
        price=price,
    )

    statement = statement.on_conflict_do_update(
        index_elements=[ProductOption.sku],
        set_={
            "product_code": statement.excluded.product_code,
            "option_name": statement.excluded.option_name,
            "option_value": statement.excluded.option_value,
            "stock_quantity": statement.excluded.stock_quantity,
            "weight": statement.excluded.weight,
            "stock_availability": statement.excluded.stock_availability,
            "metal": statement.excluded.metal,
            "price": statement.excluded.price,
        },
    )

    db.execute(statement)
    db.commit()



def upsert_product_with_options(
    db: Session,
    product_code: str,
    title: str,
    description: str | None,
    category: str | None,
    image: str | None,
    status,
    options: list[dict],
):
    try:
        # -------------------------
        # Product UPSERT
        # -------------------------

        product_statement = insert(Product).values(
            product_code=product_code,
            title=title,
            description=description,
            category=category,
            image=image,
            status=status,
        )

        product_statement = product_statement.on_conflict_do_update(
            index_elements=[Product.product_code],
            set_={
                "title": product_statement.excluded.title,
                "description": product_statement.excluded.description,
                "category": product_statement.excluded.category,
                "image": product_statement.excluded.image,
                "status": product_statement.excluded.status,
            },
        )

        db.execute(product_statement)

        # -------------------------
        # Product Options UPSERT
        # -------------------------

        for option_data in options:

            option_statement = insert(ProductOption).values(
                product_code=product_code,
                option_name=option_data["option_name"],
                option_value=option_data.get("option_value"),
                sku=option_data["sku"],
                stock_quantity=option_data.get("stock_quantity", 0),
                weight=option_data.get("weight"),
                stock_availability=option_data.get(
                    "stock_availability",
                    "In Stock",
                ),
                metal=option_data.get("metal"),
                price=option_data.get("price", Decimal("0")),
            )

            option_statement = option_statement.on_conflict_do_update(
                index_elements=[ProductOption.sku],
                set_={
                    "product_code": option_statement.excluded.product_code,
                    "option_name": option_statement.excluded.option_name,
                    "option_value": option_statement.excluded.option_value,
                    "stock_quantity": option_statement.excluded.stock_quantity,
                    "weight": option_statement.excluded.weight,
                    "stock_availability": option_statement.excluded.stock_availability,
                    "metal": option_statement.excluded.metal,
                    "price": option_statement.excluded.price,
                },
            )

            db.execute(option_statement)

        db.commit()

        return db.scalar(
            select(Product).where(
                Product.product_code == product_code
            )
        )

    except Exception:
        db.rollback()
        raise