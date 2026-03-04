# marketplace/app/services/product_service.py

from sqlalchemy.orm import Session
from app.db.models import Product
from app.api.models.product_response import ProductResponse
from app.api.models.product_page import ProductPage


def _map_to_response(product: Product) -> ProductResponse:
    """Преобразует SQLAlchemy модель в Pydantic DTO"""
    return ProductResponse(
        id=str(product.id),
        name=product.name,
        description=product.description,
        price=float(product.price),
        stock=product.stock,
        category=product.category,
        status=product.status.value if hasattr(product.status, 'value') else product.status,
        created_at=product.created_at,
        updated_at=product.updated_at
    )


def create_product(db: Session, data) -> ProductResponse:
    """Создание товара с валидацией"""
    # Валидация: цена > 0, stock >= 0 уже в Pydantic, но можно добавить бизнес-логику
    product_data = data.model_dump() if hasattr(data, 'model_dump') else data.dict()
    
    product = Product(**product_data)
    db.add(product)
    db.commit()
    db.refresh(product)
    return _map_to_response(product)


def get_product(db: Session, product_id: str):
    """Получение товара по ID"""
    product = db.query(Product).filter(Product.id == product_id).first()
    return _map_to_response(product) if product else None


def list_products(db: Session, page: int, size: int, status: str = None, category: str = None) -> ProductPage:
    """Список товаров с пагинацией и фильтрацией"""
    query = db.query(Product)
    
    if status:
        query = query.filter(Product.status == status)
    if category:
        query = query.filter(Product.category == category)
    
    total = query.count()
    items = query.offset(page * size).limit(size).all()
    
    return ProductPage(
        items=[_map_to_response(p) for p in items],
        totalElements=total,
        page=page,
        size=size
    )


def update_product(db: Session, product_id: str, data) -> ProductResponse:
    """Обновление товара"""
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise ValueError("PRODUCT_NOT_FOUND")
    
    update_data = data.model_dump(exclude_unset=True) if hasattr(data, 'model_dump') else data.dict(exclude_unset=True)
    
    # Бизнес-валидация: нельзя обновлять ARCHIVED товар
    if product.status == "ARCHIVED" and "status" not in update_data:
        raise ValueError("PRODUCT_INACTIVE")
    
    for key, value in update_data.items():
        setattr(product, key, value)
    
    db.commit()
    db.refresh(product)
    return _map_to_response(product)


def delete_product(db: Session, product_id: str) -> bool:
    """Мягкое удаление товара (ARCHIVED)"""
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        return False
    
    # Soft delete: меняем статус, не удаляем запись
    product.status = "ARCHIVED"
    db.commit()
    return True