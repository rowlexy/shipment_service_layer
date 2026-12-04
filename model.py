from pydantic import BaseModel, StrictInt, Field

class Shipment(BaseModel):
    load_id: str = Field(min_length=6, max_length=6)
    customer_id: str = Field(min_length=7, max_length=7)
    origin: str = Field(min_length=2)
    destination: str = Field(min_length=2)
    weight: StrictInt = Field(gt=0)
    status: str = Field(default="Ordered")