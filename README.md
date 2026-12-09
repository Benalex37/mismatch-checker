# Document Mismatch Checker (with RAG)

Upload a **purchase order** PDF and an **invoice** PDF. The app finds the mismatches between them and tells you which rule in `rules.txt` each one breaks.

## How it works

1. **Read the PDFs** (`read_pdf.py`): `pdfplumber` pulls the text out of each PDF.
2. **Turn text into JSON** (`extract.py`): Gemini copies the PO number, buyer, seller, dates, payment terms, items and total into JSON.
3. **Compare** (`compare.py`): plain Python code (no AI) finds the mismatches.
4. **Find the rule** (`rag.py`): each rule in `rules.txt` is stored in LanceDB as one chunk. Sentence Transformers finds the rule closest to each mismatch.
5. **Explain** (`explain.py`): Gemini explains each mismatch using only the rule that was found.
6. **Web page** (`app.py`): a simple Streamlit page that ties it all together (`checker.py` runs the steps).

## Sample result

With the sample files (`purchase_order.pdf` and `invoice.pdf`), the app finds 5 mismatches:

| Mismatch | Rule |
|---|---|
| Notebook unit price: 55 instead of 50 | R8 |
| Pen quantity: 220 instead of 200 | R7 |
| Invoice total 7700, higher than PO total 7000 | R11 |
| Payment terms: 15 days instead of 30 days | R12 |
| Delivered 2026-11-18, but due by 2026-11-15 | R13 |

## Setup

You need Python 3.11 or newer and a free Gemini API key from [Google AI Studio](https://aistudio.google.com/apikey).

```
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
```

Create a file named `.env` in the project folder with your key:

```
GEMINI_API_KEY=your_key_here
```

Never share this file or put your key in the code.

## Run it

Web page:

```
.venv\Scripts\python -m streamlit run app.py
```

Then open http://localhost:8501, upload both PDFs and click **Check documents**.

Command line test with the sample files:

```
.venv\Scripts\python checker.py
```

To make new sample PDFs, run `python make_docs.py` (needs the `reportlab` package).

## Notes

- Gemini is called through `gemini.py`. If a model is busy or its free daily limit is used up, the app tries the next model in the list.
- On the free plan, one check uses about 3 Gemini requests.
- The text of your PDFs is sent to Google. Do not use confidential documents unless you are happy with that.
- The checker works best with documents laid out like the samples. Very different layouts may need a change to the prompt in `extract.py`.
- To add or change rules, edit `rules.txt` (one rule per line). You will also need to add a matching check in `compare.py`.
