from pydantic import BaseModel
class Purchase(BaseModel):
    name: str
    category: str
    period: str
    price: str
    note: str
