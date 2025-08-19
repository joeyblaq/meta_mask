from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class VerificationBase(BaseModel):
    location: str
    notes: Optional[str] = None


class VerificationCreate(VerificationBase):
    product_id: int


class VerificationUpdate(BaseModel):
    location: Optional[str] = None
    notes: Optional[str] = None
    is_authentic: Optional[bool] = None


class VerificationInDBBase(VerificationBase):
    id: int
    blockchain_verification_id: Optional[int] = None
    product_id: int
    verifier_id: int
    is_authentic: bool
    verification_date: datetime

    class Config:
        from_attributes = True


class Verification(VerificationInDBBase):
    pass


class VerificationInDB(VerificationInDBBase):
    pass
