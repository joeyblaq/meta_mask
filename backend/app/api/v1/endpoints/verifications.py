from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import get_current_active_user
from app.models.user import User
from app.models.product import Product
from app.models.verification import Verification
from app.schemas.verification import (
    Verification as VerificationSchema,
    VerificationCreate,
)
from app.services.blockchain_service import BlockchainService

router = APIRouter()

async def get_blockchain_service():
    """initialized blockchain service"""
    service = BlockchainService()
    await service.initialize() 
    return service



@router.post("/", response_model=VerificationSchema)
async def create_verification(
    verification_in: VerificationCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
    blockchain_service: BlockchainService = Depends(get_blockchain_service)
) -> Any:
    """Create a new verification record."""
    product = db.query(Product).filter(Product.id == verification_in.product_id).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Product not found"
        )

    db_verification = Verification(
        product_id=verification_in.product_id,
        verifier_id=current_user.id,
        location=verification_in.location,
        notes=verification_in.notes,
        is_authentic=True,
    )

    db.add(db_verification)
    db.commit()
    db.refresh(db_verification)

    # Verifies on blockchain if wallet address is available
    if current_user.wallet_address and product.blockchain_id:
        try:
            blockchain_result = await blockchain_service.verify_product(
                product_id=product.blockchain_id,
                location=verification_in.location,
                notes=verification_in.notes or "",
                wallet_address=current_user.wallet_address,
                private_key="0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80"
            )
            
            print(blockchain_result)
            
            if blockchain_result.get("success"):
                db_verification.blockchain_verification_id = blockchain_result.get(
                    "verification_id"
                )
                db.commit()
        except Exception as e:
            print(f"Error verifying product on blockchain: {e}")

    return db_verification


@router.get("/", response_model=List[VerificationSchema])
async def get_verifications(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> Any:
    """Get list of verifications."""
    verifications = db.query(Verification).offset(skip).limit(limit).all()
    return verifications


@router.get("/{verification_id}", response_model=VerificationSchema)
async def get_verification(
    verification_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> Any:
    """Get a specific verification."""
    verification = (
        db.query(Verification).filter(Verification.id == verification_id).first()
    )
    if not verification:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Verification not found"
        )

    return verification


@router.get("/product/{product_id}", response_model=List[VerificationSchema])
async def get_product_verifications(
    product_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> Any:
    """Get all verifications for a specific product."""
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Product not found"
        )

    verifications = (
        db.query(Verification).filter(Verification.product_id == product_id).all()
    )
    return verifications
