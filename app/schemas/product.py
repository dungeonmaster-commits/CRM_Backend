# app/schemas/product.py

import uuid
from pydantic import BaseModel, ConfigDict


class ProductResponse(BaseModel):
    id: uuid.UUID
    name: str
    description: str | None = None

    model_config = ConfigDict(from_attributes=True)