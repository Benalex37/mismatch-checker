"""Compare two documents with plain Python (no AI)."""


def compare(po, inv):
    found = []

    def add(text, query):
        # text = what we show the user; query = rule-like words used to find the rule
        found.append({"mismatch": text, "query": query})

    if not inv["po_number"]:
        add("The invoice has no PO number.", "The invoice must mention the PO number.")
    elif inv["po_number"] != po["po_number"]:
        add(f"PO number is {inv['po_number']} on the invoice but {po['po_number']} on the PO.",
            "The PO number on the invoice must be the same as on the purchase order.")
    if not inv["invoice_number"]:
        add("The invoice has no invoice number.", "The invoice must have an invoice number.")
    if inv["buyer"] != po["buyer"]:
        add(f"Buyer is '{inv['buyer']}' on the invoice but '{po['buyer']}' on the PO.",
            "The buyer name must be the same on both documents.")
    if inv["seller"] != po["seller"]:
        add(f"Seller is '{inv['seller']}' on the invoice but '{po['seller']}' on the PO.",
            "The seller name must be the same on both documents.")

    po_items = {i["name"].lower(): i for i in po["items"]}
    inv_items = {i["name"].lower(): i for i in inv["items"]}
    for key, item in inv_items.items():
        if key not in po_items:
            add(f"{item['name']} is on the invoice but not on the PO.",
                "Every item on the invoice must be present on the purchase order.")
            continue
        p = po_items[key]
        if item["quantity"] > p["quantity"]:
            add(f"{item['name']}: invoice quantity is {item['quantity']:g} but ordered quantity is {p['quantity']:g}.",
                "The invoice quantity must not be more than the ordered quantity.")
        if item["unit_price"] != p["unit_price"]:
            add(f"{item['name']}: invoice unit price is {item['unit_price']:g} but PO unit price is {p['unit_price']:g}.",
                "The unit price on the invoice must be the same as on the purchase order.")
    for key, item in po_items.items():
        if key not in inv_items:
            add(f"{item['name']} is on the PO but not on the invoice.",
                "Every item on the purchase order must be present on the invoice.")

    for item in inv["items"]:
        if item["amount"] != item["quantity"] * item["unit_price"]:
            add(f"{item['name']}: amount {item['amount']:g} is not quantity times unit price.",
                "Each item amount must equal quantity multiplied by unit price.")
    items_sum = sum(i["amount"] for i in inv["items"])
    if inv["total"] != items_sum:
        add(f"Invoice total is {inv['total']:g} but the item amounts add up to {items_sum:g}.",
            "The invoice total must equal the sum of all item amounts.")
    if inv["total"] > po["total"]:
        add(f"Invoice total is {inv['total']:g}, higher than the PO total of {po['total']:g}.",
            "The invoice total must not be more than the purchase order total.")

    if inv["payment_terms"] != po["payment_terms"]:
        add(f"Payment terms are '{inv['payment_terms']}' on the invoice but '{po['payment_terms']}' on the PO.",
            "The payment terms must be the same on both documents.")
    # dates are written as YYYY-MM-DD, so comparing them as text works
    if inv["delivery_date"] > po["delivery_date"]:
        add(f"Delivered on {inv['delivery_date']}, but the PO says delivery by {po['delivery_date']}.",
            "The delivery date must not be later than the delivery-by date.")
    if inv["document_date"] < po["document_date"]:
        add(f"Invoice date {inv['document_date']} is earlier than PO date {po['document_date']}.",
            "The invoice date must not be earlier than the purchase order date.")
    return found
