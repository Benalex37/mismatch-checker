# Document Mismatch Checker (with RAG)

Upload a **purchase order (PO)** PDF and an **invoice** PDF. The app finds every mismatch between them and tells you **which rule in `rules.txt` each mismatch breaks**, with a short explanation in simple English.

**Live app:** https://mismatch-checker-qnrhv29plof46jrn83ptuz.streamlit.app/

> The live app uses a free Gemini API key, which has a small daily limit. If it says Gemini is busy, try again later.

## The problem it solves

When a company orders goods, the supplier sends an invoice. Someone has to check that the invoice matches the order: same items, same prices, same quantities, same terms. Doing this by hand is slow and easy to get wrong. This app does the check automatically and explains each problem using the company's own written rules.

## How it works

```
 purchase_order.pdf ─┐                                   ┌─> mismatch 1 ─┐
                     ├─> 1. Read text  ─> 2. Gemini ─>   │               ├─> 4. Find the rule (RAG)
      invoice.pdf  ──┘     (pdfplumber)     to JSON       └─> mismatch 5 ─┘      (LanceDB)
                                                 │                                   │
                                      3. Compare in plain Python          5. Gemini explains using
                                         (no AI)                             ONLY that rule
                                                                                     │
                                                                          6. Streamlit shows the result
```

### Step by step

1. **Read the PDFs.** `pdfplumber` pulls the plain text out of each PDF.
2. **Turn text into JSON.** Gemini copies the details into a fixed shape: PO number, invoice number, buyer, seller, dates, payment terms, items (name, quantity, unit price, amount) and total. It is told to copy only, never to calculate or fix anything. The answer must match a schema, so the output is always clean, predictable JSON.
3. **Compare with plain Python.** `compare.py` checks the two JSON documents with ordinary `if` statements. No AI is used here on purpose, so the checking is exact, repeatable and cannot be "creative".
4. **Find the rule (RAG).** Every line of `rules.txt` is one rule. Each rule is turned into a list of numbers (an embedding) by a Sentence Transformers model and stored in LanceDB as one chunk. For each mismatch, the app turns the mismatch into numbers the same way and asks LanceDB for the closest rule. Rules and mismatches that mean the same thing end up close together.
5. **Explain with only that rule.** Gemini receives the mismatch and the one rule that was found, and is told to use only that rule. It cannot make up rules that don't exist.
6. **Show the result.** The Streamlit page lists each mismatch, the rule it breaks and the explanation.

### Why split the work this way?

| Job | Done by | Why |
|---|---|---|
| Reading messy PDF text into fields | Gemini | Language models are good at this. |
| Deciding if two values are different | Plain Python | Exact and always the same answer. |
| Finding the right rule | Embeddings + LanceDB | Finds the rule by meaning, not by exact words. |
| Writing the explanation | Gemini, with only the found rule | Keeps the answer grounded in your own rules. |

This is **RAG** (Retrieval-Augmented Generation): first *retrieve* the right piece of knowledge (the rule), then *generate* an answer from it. No model is trained. Everything uses ready-made models.

## Sample result

With the sample files in this repo, the app finds exactly 5 mismatches:

| # | Mismatch | Rule broken |
|---|---|---|
| 1 | Notebook unit price: 55 on the invoice, 50 on the PO | R8 |
| 2 | Pen quantity: 220 on the invoice, 200 ordered | R7 |
| 3 | Invoice total 7700 is higher than the PO total 7000 | R11 |
| 4 | Payment terms: 15 days on the invoice, 30 days on the PO | R12 |
| 5 | Delivered 2026-11-18, but the PO says delivery by 2026-11-15 | R13 |

## The rules

`rules.txt` holds 15 rules, one per line. They cover:

- **Identity:** PO number present and the same, buyer the same, seller the same, invoice number present (R1 to R4, R15)
- **Items:** every invoice item is on the PO and the other way round (R5, R6)
- **Quantity and price:** invoice quantity not above ordered, unit price the same (R7, R8)
- **Maths:** each amount equals quantity times price, the total equals the sum of the amounts (R9, R10)
- **Totals and terms:** invoice total not above PO total, payment terms the same (R11, R12)
- **Dates:** delivery not later than the delivery-by date, invoice not dated before the PO (R13, R14)

## Tools used

| Tool | What it does here |
|---|---|
| Python | The whole app |
| pdfplumber | Reads text from PDFs |
| Gemini API (`google-genai`, Flash models) | Extracts JSON and writes explanations |
| Sentence Transformers (`all-MiniLM-L6-v2`) | Turns rules and mismatches into embeddings |
| LanceDB | Stores the rule chunks and finds the closest one |
| Streamlit | The web page |

## Files

| File | Purpose |
|---|---|
| `app.py` | The Streamlit web page |
| `checker.py` | Runs all the steps in order |
| `read_pdf.py` | Reads text from a PDF |
| `extract.py` | Gemini turns PDF text into JSON |
| `compare.py` | Finds mismatches with plain Python |
| `rag.py` | Stores rules in LanceDB and retrieves the closest one |
| `explain.py` | Gemini explains each mismatch using the found rule |
| `gemini.py` | Calls Gemini and falls back to another model if one is busy or out of free requests |
| `rules.txt` | The 15 business rules |
| `make_docs.py` | Makes the sample PO and invoice PDFs |
| `purchase_order.pdf`, `invoice.pdf` | Sample documents with 5 deliberate mismatches |

## Limits to know about

- **Privacy:** the text of uploaded PDFs is sent to Google's Gemini API. Do not upload confidential documents.
- **Layout:** it works best with documents laid out like the samples (single page, same fields). Very different layouts may need a change to the prompt in `extract.py`.
- **Adding a rule:** add a line to `rules.txt` and a matching check in `compare.py`. The rule text is found by meaning, so write it clearly.
- **Free plan:** one check uses about 3 Gemini requests, and the free plan allows a limited number per day for each model.
