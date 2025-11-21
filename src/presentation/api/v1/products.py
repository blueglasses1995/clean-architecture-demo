"""Product endpoints"""

from typing import Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query, status

from ....application.use_cases import (
    CreateProductUseCase,
    GetProductUseCase,
    ListProductsUseCase,
    SearchProductsUseCase,
    UpdateProductUseCase,
    AddStockUseCase,
    ReduceStockUseCase,
    DeleteProductUseCase,
    CreateProductCommand,
    UpdateProductCommand,
    UpdateStockCommand,
)
from ....domain.exceptions import (
    DomainException,
    EntityNotFoundError,
    ValidationError,
)
from ...schemas import (
    ProductCreateRequest,
    ProductUpdateRequest,
    StockUpdateRequest,
    ProductResponse,
    ProductListResponse,
    ErrorResponse,
)
from ...dependencies import (
    get_create_product_use_case,
    get_get_product_use_case,
    get_list_products_use_case,
    get_search_products_use_case,
    get_update_product_use_case,
    get_add_stock_use_case,
    get_reduce_stock_use_case,
    get_delete_product_use_case,
)

router = APIRouter()


@router.post(
    "",
    response_model=ProductResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        400: {"model": ErrorResponse},
    },
)
def create_product(
    request: ProductCreateRequest,
    use_case: CreateProductUseCase = Depends(get_create_product_use_case),
) -> ProductResponse:
    """Create a new product"""
    try:
        command = CreateProductCommand(
            name=request.name,
            description=request.description,
            price=request.price,
            currency=request.currency,
            stock=request.stock,
        )
        product = use_case.execute(command)

        return ProductResponse.from_entity(product)
    except ValidationError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except DomainException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get(
    "/{product_id}",
    response_model=ProductResponse,
    responses={
        404: {"model": ErrorResponse},
    },
)
def get_product(
    product_id: UUID,
    use_case: GetProductUseCase = Depends(get_get_product_use_case),
) -> ProductResponse:
    """Get product by ID"""
    try:
        product = use_case.execute(product_id)
        return ProductResponse.from_entity(product)
    except EntityNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.get(
    "",
    response_model=ProductListResponse,
)
def list_products(
    skip: int = 0,
    limit: int = 100,
    available_only: bool = False,
    use_case: ListProductsUseCase = Depends(get_list_products_use_case),
) -> ProductListResponse:
    """List all products"""
    products = use_case.execute(skip=skip, limit=limit, available_only=available_only)

    return ProductListResponse(
        products=[ProductResponse.from_entity(product) for product in products],
        total=len(products),
        skip=skip,
        limit=limit,
    )


@router.get(
    "/search/",
    response_model=ProductListResponse,
)
def search_products(
    name: str = Query(..., min_length=1),
    skip: int = 0,
    limit: int = 100,
    use_case: SearchProductsUseCase = Depends(get_search_products_use_case),
) -> ProductListResponse:
    """Search products by name"""
    products = use_case.execute(name=name, skip=skip, limit=limit)

    return ProductListResponse(
        products=[ProductResponse.from_entity(product) for product in products],
        total=len(products),
        skip=skip,
        limit=limit,
    )


@router.put(
    "/{product_id}",
    response_model=ProductResponse,
    responses={
        400: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
    },
)
def update_product(
    product_id: UUID,
    request: ProductUpdateRequest,
    use_case: UpdateProductUseCase = Depends(get_update_product_use_case),
) -> ProductResponse:
    """Update product"""
    try:
        command = UpdateProductCommand(
            product_id=product_id,
            name=request.name,
            description=request.description,
            price=request.price,
            currency=request.currency,
        )
        product = use_case.execute(command)

        return ProductResponse.from_entity(product)
    except EntityNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except ValidationError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except DomainException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post(
    "/{product_id}/stock/add",
    response_model=ProductResponse,
    responses={
        400: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
    },
)
def add_stock(
    product_id: UUID,
    request: StockUpdateRequest,
    use_case: AddStockUseCase = Depends(get_add_stock_use_case),
) -> ProductResponse:
    """Add stock to product"""
    try:
        command = UpdateStockCommand(product_id=product_id, quantity=request.quantity)
        product = use_case.execute(command)

        return ProductResponse.from_entity(product)
    except EntityNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except ValidationError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except DomainException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post(
    "/{product_id}/stock/reduce",
    response_model=ProductResponse,
    responses={
        400: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
    },
)
def reduce_stock(
    product_id: UUID,
    request: StockUpdateRequest,
    use_case: ReduceStockUseCase = Depends(get_reduce_stock_use_case),
) -> ProductResponse:
    """Reduce stock from product"""
    try:
        command = UpdateStockCommand(product_id=product_id, quantity=request.quantity)
        product = use_case.execute(command)

        return ProductResponse.from_entity(product)
    except EntityNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except ValidationError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except DomainException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.delete(
    "/{product_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={
        404: {"model": ErrorResponse},
    },
)
def delete_product(
    product_id: UUID,
    use_case: DeleteProductUseCase = Depends(get_delete_product_use_case),
) -> None:
    """Delete product"""
    try:
        use_case.execute(product_id)
    except EntityNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
