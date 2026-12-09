from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table

def make(file, title, info, items):
    s = getSampleStyleSheet()
    total = sum(q * p for _, q, p in items)
    rows = [["Item", "Quantity", "Unit Price (INR)", "Amount (INR)"]]
    rows += [[n, q, p, q * p] for n, q, p in items]
    rows.append(["Total", "", "", total])
    story = [Paragraph(title + " (SAMPLE)", s["Title"])]
    story += [Paragraph(f"{k}: {v}", s["Normal"]) for k, v in info]
    story += [Spacer(1, 16), Table(rows, style=[("GRID", (0, 0), (-1, -1), 0.5, colors.black)])]
    SimpleDocTemplate(file, pagesize=A4).build(story)

parties = [("Buyer", "Example Retail Co"), ("Seller", "Demo Supplies Ltd")]
make("purchase_order.pdf", "PURCHASE ORDER",
     [("PO Number", "PO-1001"), ("PO Date", "01-11-2026")] + parties +
     [("Payment Terms", "30 days"), ("Delivery By", "15-11-2026")],
     [("Notebook", 100, 50), ("Pen", 200, 10)])
make("invoice.pdf", "INVOICE",
     [("Invoice Number", "INV-5001"), ("Invoice Date", "20-11-2026"), ("PO Number", "PO-1001")] + parties +
     [("Payment Terms", "15 days"), ("Delivery Date", "18-11-2026")],
     [("Notebook", 100, 55), ("Pen", 220, 10)])
