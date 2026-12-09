from compare import compare
from explain import explain_all
from extract import extract
from rag import build_rule_table, find_rule
from read_pdf import read_pdf


def check(po_pdf, invoice_pdf, rule_table):
    po = extract(read_pdf(po_pdf))
    inv = extract(read_pdf(invoice_pdf))
    mismatches = compare(po, inv)
    rules = [find_rule(rule_table, m["query"]) for m in mismatches]
    pairs = [(m["mismatch"], r) for m, r in zip(mismatches, rules)]
    explanations = explain_all(pairs)  # one Gemini request for all of them
    return [
        {"mismatch": m, "rule": r, "explanation": e}
        for (m, r), e in zip(pairs, explanations)
    ]


if __name__ == "__main__":
    results = check("purchase_order.pdf", "invoice.pdf", build_rule_table())
    print(f"Found {len(results)} mismatches\n")
    for i, r in enumerate(results, 1):
        print(f"{i}. {r['mismatch']}\n   Rule: {r['rule']}\n   Why: {r['explanation']}\n")
