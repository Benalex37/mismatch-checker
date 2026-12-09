import pdfplumber


def read_pdf(path):
    with pdfplumber.open(path) as pdf:
        pages = [page.extract_text() or "" for page in pdf.pages]
    return "\n".join(pages)


if __name__ == "__main__":
    for name in ["purchase_order.pdf", "invoice.pdf"]:
        print("=====", name, "=====")
        print(read_pdf(name))
