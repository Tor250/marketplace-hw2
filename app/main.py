from app.middleware.logging import LoggingMiddleware
from fastapi import FastAPI, Depends, HTTPException, Response, status, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.services import product_service

from app.api.models.product_create import ProductCreate
from app.api.models.product_update import ProductUpdate
from app.api.models.product_response import ProductResponse
from app.api.models.product_page import ProductPage
from app.api.models.product_status import ProductStatus

app = FastAPI(title="Marketplace API")

app.add_middleware(LoggingMiddleware)


class AppException(Exception):
    def __init__(self, error_code: str, message: str, details: dict = None, status_code: int = 400):
        self.error_code = error_code
        self.message = message
        self.details = details or {}
        self.status_code = status_code
        super().__init__(message)


@app.exception_handler(AppException)
async def app_exception_handler(request: Request, exc: AppException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error_code": exc.error_code,
            "message": exc.message,
            "details": exc.details
        }
    )


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    error_code = exc.detail if isinstance(exc.detail, str) else "INTERNAL_ERROR"
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error_code": error_code,
            "message": str(exc.detail),
            "details": None
        }
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=400,
        content={
            "error_code": "VALIDATION_ERROR",
            "message": "Ошибка валидации входных данных",
            "details": exc.errors()
        }
    )



@app.post("/products", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
async def create_product(data: ProductCreate, db: Session = Depends(get_db)):
    try:
        return product_service.create_product(db, data)
    except ValueError as e:
        if "PRODUCT_NOT_FOUND" in str(e):
            raise AppException("PRODUCT_NOT_FOUND", "Товар не найден", status_code=404)
        if "PRODUCT_INACTIVE" in str(e):
            raise AppException("PRODUCT_INACTIVE", "Товар неактивен", status_code=409)
        if "INSUFFICIENT_STOCK" in str(e):
            raise AppException("INSUFFICIENT_STOCK", "Недостаточно товара на складе", status_code=409)
        raise AppException("INTERNAL_ERROR", str(e), status_code=500)


@app.get("/products/{product_id}", response_model=ProductResponse)
async def get_product(product_id: str, db: Session = Depends(get_db)):

    product = product_service.get_product(db, product_id)
    if not product:
        raise AppException("PRODUCT_NOT_FOUND", f"Товар с ID {product_id} не найден", status_code=404)
    return product


@app.get("/products", response_model=ProductPage)
async def list_products(
    page: int = 0,
    size: int = 20,
    status_filter: ProductStatus = None,
    category: str = None,
    db: Session = Depends(get_db)
):
    return product_service.list_products(
        db, 
        page, 
        size, 
        status_filter.value if status_filter else None, 
        category
    )


@app.put("/products/{product_id}", response_model=ProductResponse)
async def update_product(product_id: str, data: ProductUpdate, db: Session = Depends(get_db)):
    product = product_service.update_product(db, product_id, data)
    if not product:
        raise AppException("PRODUCT_NOT_FOUND", f"Товар с ID {product_id} не найден", status_code=404)
    return product


@app.delete("/products/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_product(product_id: str, db: Session = Depends(get_db)):
    success = product_service.delete_product(db, product_id)
    if not success:
        raise AppException("PRODUCT_NOT_FOUND", f"Товар с ID {product_id} не найден", status_code=404)
    return Response(status_code=204)


@app.get("/health")
def health_check():
    return {"status": "ok"}