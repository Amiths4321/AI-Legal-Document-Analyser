# legal_app.py
# streamlit run legal_app.py

import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import streamlit as st
from pathlib import Path
from legal_parser import extract_contract_text
from legal_ai     import (
    summarise_contract, detect_risks, extract_obligations,
    check_missing_clauses, compare_contracts,
    answer_legal_question, extract_metadata
)

st.set_page_config(
    page_title="AI Legal Analyser",
    page_icon="⚖️",
    layout="wide"
)

# ── Session state ─────────────────────────────────────────────────────────────
if "contract_text"   not in st.session_state: st.session_state.contract_text   = ""
if "contract_text_2" not in st.session_state: st.session_state.contract_text_2 = ""
if "metadata"        not in st.session_state: st.session_state.metadata        = {}
if "chat_history"    not in st.session_state: st.session_state.chat_history    = []

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.title("⚖️ AI Legal Analyser")
    st.caption("Contract analysis · Risk detection · Plain English")

    st.divider()
    st.markdown("**Upload contract**")

    uploaded = st.file_uploader(
        "Upload PDF or Word file",
        type=["pdf", "docx", "txt"]
    )

    if uploaded:
        with st.spinner("Extracting text..."):
            text = extract_contract_text(uploaded.read(), uploaded.name)
            st.session_state.contract_text = text

        word_count = len(text.split())
        st.success(f"Loaded: {word_count} words")

        with st.spinner("Extracting metadata..."):
            st.session_state.metadata = extract_metadata(text)

    # Paste option
    st.divider()
    st.markdown("**Or paste contract text**")
    pasted = st.text_area("Paste contract:", height=150)
    if st.button("Use pasted text") and pasted:
        st.session_state.contract_text = pasted
        st.session_state.metadata      = extract_metadata(pasted)
        st.success("Contract loaded")

    st.divider()

    # Contract type selector
    contract_type = st.selectbox(
        "Contract type:",
        ["general", "service", "employment", "nda", "partnership"]
    )

    if st.button("Clear", use_container_width=True):
        st.session_state.contract_text   = ""
        st.session_state.contract_text_2 = ""
        st.session_state.metadata        = {}
        st.session_state.chat_history    = []
        st.rerun()

# ── Main ──────────────────────────────────────────────────────────────────────
st.title("⚖️ AI Legal Document Analyser")
st.caption("Upload any contract · Get plain English summary · Find risks · Know your obligations")

st.warning(
    "⚠️ **Important:** This tool provides AI analysis for informational purposes only. "
    "It does not constitute legal advice. Always consult a qualified lawyer before signing.",
    icon="⚠️"
)

if not st.session_state.contract_text:
    st.info("Upload a contract in the sidebar to begin analysis.")
    st.markdown("""
**Supported document types:**
- Service agreements, consulting contracts
- NDAs and confidentiality agreements
- Employment contracts and offer letters
- Partnership and shareholder agreements
- Vendor and supplier contracts
- Lease and rental agreements
- Any other legal document in PDF, Word, or text format
    """)

    # Create sample contract for testing
    if st.button("Load sample contract (NDA)"):
        sample = """NON-DISCLOSURE AGREEMENT

This Non-Disclosure Agreement ("Agreement") is entered into as of January 1, 2026, between:

TechCorp India Pvt Ltd, a company incorporated under the laws of India, having its registered office at Mumbai, Maharashtra ("Disclosing Party")

AND

Acme Corporation, a company incorporated under the laws of India ("Receiving Party")

1. CONFIDENTIAL INFORMATION
The Receiving Party acknowledges that in connection with discussions regarding a potential business partnership, it may receive confidential information including but not limited to technical data, trade secrets, business plans, financial information, and customer data.

2. OBLIGATIONS
The Receiving Party shall: (a) keep all Confidential Information strictly confidential; (b) not disclose any Confidential Information to third parties without prior written consent; (c) use the Confidential Information solely for evaluating the potential business relationship.

3. TERM
This Agreement shall remain in effect for a period of two (2) years from the date of execution. Upon termination, the Receiving Party shall promptly return or destroy all Confidential Information.

4. EXCLUSIONS
This Agreement does not apply to information that: (a) is or becomes publicly available through no breach of this Agreement; (b) was known to the Receiving Party prior to disclosure; (c) is independently developed without use of Confidential Information.

5. REMEDIES
The parties acknowledge that breach of this Agreement may cause irreparable harm for which monetary damages would be inadequate. The Disclosing Party shall be entitled to seek injunctive relief without posting bond.

6. GOVERNING LAW
This Agreement shall be governed by the laws of India. Any disputes shall be subject to the exclusive jurisdiction of courts in Mumbai, Maharashtra.

IN WITNESS WHEREOF, the parties have executed this Agreement as of the date first written above.

TechCorp India Pvt Ltd          Acme Corporation
Signature: _______________      Signature: _______________
Name: Nikhil Mulik              Name: Amith Kumar
Title: Managing Director        Title: CEO"""

        st.session_state.contract_text = sample
        st.session_state.metadata      = extract_metadata(sample)
        st.rerun()

    st.stop()

# ── Metadata bar ──────────────────────────────────────────────────────────────
meta = st.session_state.metadata
if meta:
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Type",           meta.get("contract_type", "—"))
    col2.metric("Party A",        meta.get("party_a", "—")[:20])
    col3.metric("Party B",        meta.get("party_b", "—")[:20])
    col4.metric("Governing Law",  meta.get("governing_law", "—")[:20])

st.divider()

# ── Tabs ──────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "📋 Summary",
    "🚨 Risks",
    "📌 Obligations",
    "🔍 Missing Clauses",
    "🔀 Compare",
    "💬 Ask AI"
])

contract = st.session_state.contract_text

# ── Tab 1: Plain English Summary ─────────────────────────────────────────────
with tab1:
    st.subheader("Plain English summary")
    st.caption("What this contract actually means — no legal jargon")

    if st.button("Summarise contract", type="primary"):
        with st.spinner("Reading contract..."):
            summary = summarise_contract(contract)
        st.markdown(summary)

        # Download
        st.download_button(
            "Download summary (.txt)",
            summary,
            file_name = "contract_summary.txt",
            mime      = "text/plain"
        )

# ── Tab 2: Risk Detection ─────────────────────────────────────────────────────
with tab2:
    st.subheader("Risk and red flag analysis")

    if st.button("Analyse risks", type="primary"):
        with st.spinner("Scanning for risks..."):
            result = detect_risks(contract)

        # Risk score
        score     = result.get("overall_risk_score", 5)
        risk_level = result.get("risk_level", "Medium")
        color     = (
            "🔴" if risk_level in ("Critical", "High") else
            "🟡" if risk_level == "Medium" else "🟢"
        )

        col1, col2 = st.columns([1, 3])
        col1.metric("Risk Score", f"{score}/10")
        col2.markdown(f"**{color} {risk_level} Risk**")
        col2.progress(score / 10)

        st.caption(result.get("summary", ""))

        st.divider()

        # Red flags
        red_flags = result.get("red_flags", [])
        if red_flags:
            st.subheader(f"⚠️ {len(red_flags)} risk(s) found")
            for rf in red_flags:
                severity = rf.get("severity", "Medium")
                icon     = {"Critical": "🔴", "High": "🟠",
                            "Medium": "🟡", "Low": "🟢"}.get(severity, "⚪")
                with st.expander(f"{icon} {rf.get('clause', 'Unknown clause')}"):
                    st.markdown(f"**Severity:** {severity}")
                    st.markdown(f"**Risk:** {rf.get('risk', '')}")
                    st.markdown(f"**Recommendation:** {rf.get('recommendation', '')}")

        # Favourable clauses
        favourable = result.get("favourable_clauses", [])
        if favourable:
            st.divider()
            st.subheader("✅ Favourable clauses")
            for f in favourable:
                st.markdown(f"- {f}")

        st.caption(
            "⚠️ This is AI analysis only. Not legal advice. "
            "Consult a qualified lawyer before signing."
        )

# ── Tab 3: Obligations ────────────────────────────────────────────────────────
with tab3:
    st.subheader("Obligations per party")
    st.caption("What each party must do under this contract")

    if st.button("Extract obligations", type="primary"):
        with st.spinner("Extracting obligations..."):
            result = extract_obligations(contract)

        col1, col2 = st.columns(2)

        with col1:
            party_a = result.get("party_a_name", "Party A")
            st.subheader(f"📋 {party_a}")
            obligations_a = result.get("party_a_obligations", [])
            if obligations_a:
                for ob in obligations_a:
                    with st.expander(ob.get("obligation", "")[:60]):
                        st.markdown(f"**Deadline:** {ob.get('deadline', 'Not specified')}")
                        st.markdown(f"**If not done:** {ob.get('consequence', 'Not specified')}")
            else:
                st.info("No specific obligations found for this party.")

        with col2:
            party_b = result.get("party_b_name", "Party B")
            st.subheader(f"📋 {party_b}")
            obligations_b = result.get("party_b_obligations", [])
            if obligations_b:
                for ob in obligations_b:
                    with st.expander(ob.get("obligation", "")[:60]):
                        st.markdown(f"**Deadline:** {ob.get('deadline', 'Not specified')}")
                        st.markdown(f"**If not done:** {ob.get('consequence', 'Not specified')}")
            else:
                st.info("No specific obligations found for this party.")

        # Mutual obligations
        mutual = result.get("mutual_obligations", [])
        if mutual:
            st.divider()
            st.subheader("🤝 Mutual obligations")
            for m in mutual:
                st.markdown(f"- {m}")

        # Key dates
        key_dates = result.get("key_dates", [])
        if key_dates:
            st.divider()
            st.subheader("📅 Key dates")
            for d in key_dates:
                st.markdown(f"- **{d.get('event', '')}:** {d.get('date', '')}")

# ── Tab 4: Missing Clauses ────────────────────────────────────────────────────
with tab4:
    st.subheader("Missing clause checker")
    st.caption("Standard clauses that should be in this contract but aren't")

    if st.button("Check missing clauses", type="primary"):
        with st.spinner("Checking standard clauses..."):
            result = check_missing_clauses(contract, contract_type)

        coverage = result.get("coverage_score", 0)
        col1, col2 = st.columns([1, 3])
        col1.metric("Coverage", f"{coverage}%")
        col2.progress(coverage / 100)

        st.divider()

        # Missing clauses
        missing = result.get("missing", [])
        if missing:
            st.subheader(f"❌ {len(missing)} missing clause(s)")
            for m in missing:
                importance = m.get("importance", "Medium")
                icon       = {"Critical": "🔴", "High": "🟠", "Medium": "🟡"}.get(importance, "⚪")
                with st.expander(f"{icon} {m.get('clause', '')} — {importance}"):
                    st.markdown(f"**Why it matters:** {m.get('reason', '')}")
                    st.markdown("**Recommendation:** Ask your lawyer to add this clause before signing.")
        else:
            st.success("All standard clauses are present!")

        # Present clauses
        present = result.get("present", [])
        if present:
            st.divider()
            st.subheader(f"✅ {len(present)} standard clause(s) present")
            for p in present:
                st.markdown(f"- {p}")

# ── Tab 5: Compare ────────────────────────────────────────────────────────────
with tab5:
    st.subheader("Compare two contract versions")
    st.caption("Upload a second version to see exactly what changed")

    uploaded2 = st.file_uploader(
        "Upload Version 2 (current contract is Version 1)",
        type=["pdf", "docx", "txt"],
        key="v2_upload"
    )

    if uploaded2:
        bytes2 = uploaded2.read()
        st.session_state.contract_text_2 = extract_contract_text(bytes2, uploaded2.name)
        st.success(f"Version 2 loaded: {len(st.session_state.contract_text_2.split())} words")

    col1, col2 = st.columns(2)
    col1.markdown(f"**Version 1:** {len(contract.split())} words")
    col2.markdown(f"**Version 2:** {len(st.session_state.contract_text_2.split())} words")

    if st.session_state.contract_text_2 and st.button("Compare versions", type="primary"):
        with st.spinner("Comparing contracts..."):
            comparison = compare_contracts(contract, st.session_state.contract_text_2)
        st.markdown(comparison)

        st.download_button(
            "Download comparison report",
            comparison,
            file_name = "contract_comparison.txt",
            mime      = "text/plain"
        )
    elif not st.session_state.contract_text_2:
        st.info("Upload Version 2 above to compare.")

# ── Tab 6: Ask AI ─────────────────────────────────────────────────────────────
with tab6:
    st.subheader("Ask anything about this contract")

    examples = [
        "What is the notice period for termination?",
        "Can either party terminate without cause?",
        "Who owns the intellectual property?",
        "What are the payment terms?",
        "Is there a non-compete clause?",
        "What happens if there is a dispute?",
        "What is the liability cap?",
        "Does this auto-renew?",
    ]

    st.markdown("**Common questions:**")
    cols = st.columns(2)
    for i, ex in enumerate(examples):
        if cols[i % 2].button(ex, key=f"lq_{i}", use_container_width=True):
            st.session_state["legal_q"] = ex

    st.divider()

    # Chat history
    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    question = st.chat_input("Ask anything about this contract...")
    if "legal_q" in st.session_state:
        question = st.session_state.pop("legal_q")

    if question:
        st.session_state.chat_history.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):
            with st.spinner("Reading contract..."):
                answer = answer_legal_question(question, contract)
            st.markdown(answer)

        st.session_state.chat_history.append({"role": "assistant", "content": answer})