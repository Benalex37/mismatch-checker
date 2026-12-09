from pydantic import BaseModel

from gemini import ask_gemini
from read_pdf import read_pdf


class Item(BaseModel):
    name: str
    quantity: float
    unit_price: float
    amount: float


class Document(BaseModel):
    po_number: str | None
    invoice_number: str | None
    buyer: str | None
    seller: str | None
    document_date: str | None
    delivery_date: str | None
    payment_terms: str | None
    items: list[Item]
    total: float | None


def extract(text):
    prompt = (
        "Copy the details from this document. Do not calculate or correct anything. "
        "Write dates as YYYY-MM-DD. For delivery_date use 'Delivery By' or "
        "'Delivery Date'. If something is missing, use null.\n\n" + text
    )
    config = {"response_mime_type": "application/json", "response_schema": Document}
    return ask_gemini(prompt, config).parsed.model_dump()


if __name__ == "__main__":
    import json

    for name in ["purchase_order.pdf", "invoice.pdf"]:
        print("=====", name, "=====")
        print(json.dumps(extract(read_pdf(name)), indent=2))
