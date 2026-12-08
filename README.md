# django-uds

Professional Django & Python SDK for **UDS (United Discount System) Partner API v2**.

Loyalty platform, POS checkout integration, cashback accrual, point redemption, goods & catalog sync, and secure webhook handling.

---

## 🚀 Features

* **Complete API Coverage:** Full support for UDS Partner API v2 based on the official OpenAPI 3.0.1 specification.
* **Dual Mode:** Works both as a native **Django App** (`INSTALLED_APPS = ['django_uds']`) and as a **Standalone Python SDK** (FastAPI, Flask, Celery, scripts).
* **Strict Validation & Typing:** Fully typed using **Pydantic v2** models (`Operation`, `Customer`, `GoodsDetailed`, `PurchaseCalc`, etc.).
* **Smart Rounding:** Automatically enforces UDS rules:
  * **Currency amounts:** Round half-up to 2 decimals.
  * **Bonus points:** Always rounded down (never up).
* **Domain Exceptions:** Maps UDS error codes (`invalidChecksum`, `insufficientFunds`, `withdrawNotPermitted`, `discountLimitExceed`, etc.) directly into catchable Python exceptions.
* **Webhook Security & Signals:** Automatic verification of incoming `X-Signature` via MD5 and dispatching Django signals (`uds_operation_created`, `uds_participant_created`, `uds_goods_order_created`).
* **Built-in Management Commands:** CLI tools for testing connection and searching customers.

---

## 📦 Installation

To install in your current Python environment in editable mode:

```bash
pip install -e /home/muxammed/Works/edison/python-UDS/django-uds
```

Or add to your `requirements.txt`:
```text
-e /home/muxammed/Works/edison/python-UDS/django-uds
```

---

## ⚙️ Configuration

### 1. In Django `settings.py`

Add to `INSTALLED_APPS`:
```python
INSTALLED_APPS = [
    # ...
    "django_uds",
]
```

Configure credentials in `settings.py`:
```python
UDS_CONFIG = {
    "COMPANY_ID": "123456",                      # From UDS Business Admin -> Integration
    "API_KEY": "your_api_key_here",              # From UDS Business Admin -> Integration
    "BASE_URL": "https://api.uds.app/partner/v2",# Optional
    "TIMEOUT": 15.0,                             # Optional (seconds)
}
```

Or configure directly via environment variables (`.env`):
```env
UDS_COMPANY_ID=123456
UDS_API_KEY=your_api_key_here
```

---

## 🛠️ Usage Examples

### 1. Initialize Client

```python
from django_uds import UDSClient

# Automatically reads from settings / environment:
uds = UDSClient()

# Or pass explicitly:
uds = UDSClient(company_id="123456", api_key="your_api_key")
```

---

### 2. Search Customer (QR Code or Phone)

```python
# Search by customer's 6-digit one-time code (from UDS App):
customer = uds.customers.find(code="123456")

print("Customer:", customer.displayName)
print("Points Balance:", customer.participant.points)
print("Cashback Rate:", customer.participant.cashbackRate, "%")

# Or find by phone:
customer = uds.customers.find(phone="+998901234567")
```

---

### 3. POS Checkout Flow (Calculate & Finalize)

#### Step A: Preview & Calculate Discount/Points before payment
```python
calc = uds.operations.calc(
    code="123456",
    total=100000.0,       # Receipt total
    points=15000.0,       # Customer wants to spend 15,000 points
    skip_loyalty_total=0.0
)

print("Cash to pay:", calc.purchase.cash)          # e.g. 85,000 UZS
print("Points used:", calc.purchase.points)        # 15,000
print("Cashback earned:", calc.purchase.cashbackAmount) # Cashback for referral/customer
```

#### Step B: Create Purchase Operation (Commit transaction)
```python
from django_uds.exceptions import UDSInvalidChecksumError, UDSInsufficientFundsError

try:
    operation = uds.operations.create(
        code="123456",
        total=100000.0,
        cash=85000.0,
        points=15000.0,
        cashier_name="Kassir 1",
        cashier_external_id="EMP_007",
    )
    print("Operation Success! ID:", operation.id)
except UDSInsufficientFundsError:
    print("Mijozda yetarli ball yo'q!")
except UDSInvalidChecksumError:
    print("Chek summasi xato hisoblangan!")
```

---

### 4. Products & Catalog Sync (Regos / 1C / Warehouse)

You can manage goods by UDS ID or your own **external ID** (e.g. Regos barcode/ID):

```python
from django_uds.schemas.goods import GoodsItemType, GoodsInventory

# Create or Update item using your ERP's externalId:
uds.goods.create(
    name="Coca-Cola 1.5L",
    external_id="REGOS_ITEM_987",
    data=GoodsItemType(
        sku="CC-1500",
        price=14000.0,
        inventory=GoodsInventory(inStock=120.0),
        measurement="PIECE",
    )
)

# Update price or stock by externalId:
uds.goods.update_by_external_id(
    external_id="REGOS_ITEM_987",
    data=GoodsItemType(
        price=15000.0,
        inventory=GoodsInventory(inStock=95.0),
    )
)

# Delete item:
uds.goods.delete_by_external_id("REGOS_ITEM_987")
```

---

### 5. Webhooks & Django Signals

Configure webhook URLs in `urls.py`:

```python
from django.urls import path, include

urlpatterns = [
    # ...
    path("uds/webhooks/", include("django_uds.webhooks.urls")),
]
```

Listen to real-time events anywhere in your Django apps using `@receiver`:

```python
from django.dispatch import receiver
from django_uds.webhooks.signals import (
    uds_operation_created,
    uds_participant_created,
    uds_goods_order_created,
)

@receiver(uds_operation_created)
def handle_uds_operation(sender, operation, raw_payload, **kwargs):
    print(f"New Purchase: ID={operation.id}, Total={operation.total}")
    # Update local database, warehouse stock, or notify telegram bot

@receiver(uds_participant_created)
def handle_new_customer(sender, customer, raw_payload, **kwargs):
    print(f"New Customer registered in UDS: {customer.displayName} ({customer.phone})")

@receiver(uds_goods_order_created)
def handle_new_order(sender, order, raw_payload, **kwargs):
    print(f"New Online Order received from UDS Marketplace! Order ID={order.id}")
```

Incoming webhooks are automatically verified using `X-Signature` header (MD5 hash).

---

## ⌨️ Management Commands

Test connection and display loyalty configuration:
```bash
python manage.py uds_ping
```

Find customer by promo code or phone:
```bash
python manage.py uds_find_customer --code 123456
python manage.py uds_find_customer --phone +998901234567
```

---

## 🧪 Running Tests

To run unit tests:
```bash
python -m unittest discover tests
```
