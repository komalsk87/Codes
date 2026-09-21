import json
from typing import List, Optional
from pydantic import (
    BaseModel,
    Field,
    field_validator,
    model_validator,
    ValidationError
)


# 1. Nested Model: Demonstrates Field Constraints & Metadata
class ProductItem(BaseModel):
    product_id: int
    name: str = Field(min_length=2, max_length=50, description="Product name")
    unit_price: float = Field(gt=0, description="Price per unit must be greater than 0")
    quantity: int = Field(default=1, ge=1, description="Quantity must be at least 1")


# 2. Main Model: Demonstrates Type Coercion, Custom Validators, and Logic
class PurchaseOrder(BaseModel):
    order_id: str
    customer_email: str
    items: List[ProductItem]
    promo_code: Optional[str] = None
    total_amount: float = Field(default=0.0, ge=0.0)

    # Field-level validator: Cleans and validates the email address
    @field_validator("customer_email")
    @classmethod
    def validate_and_lowercase_email(cls, v: str) -> str:
        if "@" not in v:
            raise ValueError("Invalid email: Must contain '@'")
        return v.lower()

    # Model-level validator: Computes order total automatically across nested items
    @model_validator(mode="after")
    def calculate_order_total(self):
        computed_total = sum(item.unit_price * item.quantity for item in self.items)
        # Apply a discount if promo code exists
        if self.promo_code == "SAVE10":
            computed_total *= 0.90
        self.total_amount = round(computed_total, 2)
        return self


# =====================================================================
# DEMONSTRATION & EXECUTION WORKFLOW
# =====================================================================

# Raw JSON data (Simulating an incoming payload from an LLM or HTTP request)
raw_incoming_json = """
{
    "order_id": "ORD-9982",
    "customer_email": "ALEX.DOE@Example.com",
    "promo_code": "SAVE10",
    "items": [
        {
            "product_id": "501", 
            "name": "Wireless Mouse",
            "unit_price": 25.50,
            "quantity": 2
        },
        {
            "product_id": 502,
            "name": "Mechanical Keyboard",
            "unit_price": "100.00",
            "quantity": 1
        }
    ]
}
"""

print("--- 1. DESERIALIZATION & VALIDATION ---")
try:
    # Model Deserialization & Runtime Type Coercion:
    # Notice "product_id": "501" (string -> int) and "unit_price": "100.00" (string -> float)
    order = PurchaseOrder.model_validate_json(raw_incoming_json)
    
    print(f"✅ Order {order.order_id} successfully validated!")
    print(f"Customer Email (Lowercased): {order.customer_email}")
    print(f"Computed Total (with SAVE10 promo): ${order.total_amount}")
    print(f"First Item Type Check: product_id={order.items[0].product_id} (Type: {type(order.items[0].product_id).__name__})")

    print("\n--- 2. SERIALIZATION ---")
    # Exporting back to Python Dict and JSON
    python_dict = order.model_dump()
    json_output = order.model_dump_json(indent=2)
    print("Exported JSON Output:\n", json_output)

except ValidationError as e:
    print("❌ Validation Failed:")
    print(e.errors())