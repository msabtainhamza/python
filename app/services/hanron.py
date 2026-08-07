from app.config import settings
from app.logger import logger
from fastapi import HTTPException
import json
import requests

from app.services.product import upsert_product_with_options


def parse_hanron_data(raw_data: str) -> list:
    try:
        cleaned_data = raw_data.index("{")
        data = json.loads(raw_data[cleaned_data:])
        logger.info(f"Parsing data from Hanron API, number of products: {len(data['PRODUCTS'])}")

        products = data.get("PRODUCTS", [])

        formatted_products = []

        for product in products:
            formatted_product = format_product_data(product)
            formatted_products.append(formatted_product)

        return formatted_products
    except ValueError as e:
        logger.error(f"Error parsing JSON response from Hanron API: {e}")
        raise HTTPException(status_code=500, detail="Error parsing JSON response from Hanron API")

def format_variants_data(variants: list) -> list:
    formatted_variants = []
    for variant in variants:
        option_name = variant.get("OPTIONNAME", "DEFAULT")
        option_value = variant.get("OPTIONVALUE", "")
        sku = variant.get("OPTIONCODE", "")
        stock_quantity = variant.get("STOCKQUANTITY", 0)
        weight = variant.get("WEIGHT", 0)
        stock_availability = variant.get("STOCKAVAILABILITY", "STOCK")
        metal = variant.get("METAL", "")
        price = variant.get("UNITPRICE", 0)

        formatted_variant = {
            "option_name": option_name,
            "option_value": option_value,
            "sku": sku,
            "stock_quantity": stock_quantity,
            "weight": weight,
            "stock_availability": stock_availability,
            "metal": metal,
            "price": price
        }
        formatted_variants.append(formatted_variant)
    return formatted_variants

def format_product_data(product: dict) -> dict:
    product_code = product.get("PRODUCTCODE", "")
    title = product.get("PRODUCTNAME", "")
    description = product.get("DESCRIPTION", "")
    category = product.get("CATEGORY", "")
    status = (lambda price : "ACTIVE" if price > 0 else "DRAFT")(product.get("GUIDEPRICE", 0))
    image = product.get("IMAGE", "")
    
    return {
        "product_code": product_code,
        "title": title,
        "description": description,
        "category": category,
        "image": image,
        "status": status,
        "variants": format_variants_data(product.get("OPTIONS", []))
    }
    


def get_products_by_page(db, page: int = 1) -> any:
    logger.info(f"Fetching products from Hanron API, page: {page}")

    try:
        response = requests.get(settings.HANRON_API_URL, params={"page": page}, timeout=60)

        response.raise_for_status()  
        data = parse_hanron_data(response.json())
        created = 0
        for product_data in data:
            logger.info(f"Processing product in database: {product_data['product_code']}")
            upsert_product_with_options(
                db=db,
                product_code=product_data["product_code"],
                title=product_data["title"],
                description=product_data["description"],
                category=product_data["category"],
                image=product_data["image"],
                status=product_data["status"],
                options=product_data["variants"]
            )
            created += 1
            logger.info(f"Products Processed {created}/{len(data)}")

        logger.info(f"Successfully fetched products from Hanron API, page: {page}, number of products: {len(data)}")
        return data
    except requests.exceptions.RequestException as e:
        logger.error(f"Error fetching products from Hanron API: {e}")
        raise HTTPException(status_code=500, detail="Error fetching products from Hanron API")

def check_total_pages() -> int:
    try:
        response = requests.get(settings.HANRON_API_URL, params={"page": 1})
        response.raise_for_status()
        raw_data = response.json()
        cleaned_data = raw_data.index("{")
        data = json.loads(raw_data[cleaned_data:])
        header = data.get("HEADER", {})
        return header.get("PAGECOUNT", 1)
    except requests.exceptions.RequestException as e:
        logger.error(f"Error fetching total pages from Hanron API: {e}")
        raise HTTPException(status_code=500, detail="Error fetching total pages from Hanron API")

def get_all_products(db) -> any:
    page = 1
    total_pages = check_total_pages()
    logger.info(f"Total pages to fetch: {total_pages}")
    all_products = []
    while page <= total_pages:
        logger.info(f"Fetching products from Hanron API, page: {page}")
        products = get_products_by_page(db, page)
        if not products:
            break
        all_products.extend(products)
        page += 1
    return all_products
