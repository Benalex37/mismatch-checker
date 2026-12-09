import streamlit as st

from checker import check
from rag import build_rule_table


@st.cache_resource
def get_rule_table():
    return build_rule_table()


st.title("Document Mismatch Checker")
st.write("Upload a purchase order and an invoice. The app finds mismatches and the rule each one breaks.")

po_pdf = st.file_uploader("Purchase order (PDF)", type="pdf")
invoice_pdf = st.file_uploader("Invoice (PDF)", type="pdf")

if st.button("Check documents", disabled=not (po_pdf and invoice_pdf)):
    try:
        with st.spinner("Checking..."):
            results = check(po_pdf, invoice_pdf, get_rule_table())
    except RuntimeError as e:
        st.warning(str(e))
        st.stop()
    if not results:
        st.success("No mismatches found.")
    else:
        st.error(f"Found {len(results)} mismatches")
        for r in results:
            st.subheader(r["mismatch"])
            st.write(f"**Rule broken:** {r['rule']}")
            st.write(r["explanation"])
