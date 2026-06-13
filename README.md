# AI Legal Document Analyser

A production-ready AI legal analysis tool built as **Project 22** in the AI Solution Architecture learning series. Upload any contract or legal document — get plain English summary, risk detection, obligation mapping, missing clause analysis, contract comparison, and natural language Q&A — all powered by Qwen2.5-VL.

---

## ⚠️ Important Disclaimer

This tool provides AI analysis for **informational purposes only**. It does **not** constitute legal advice. Always consult a qualified lawyer before signing any contract. The AI may miss nuances, misinterpret clauses, or overlook jurisdiction-specific requirements.

---

## Where this fits in the AI development lifecycle

```
1-21. All previous projects    ✅
22.   AI Legal Analyser        ← this project (document intelligence)
23.   Docker + AWS             Upcoming
```

---

## Features — 6 Analysis Modes

### 1. 📋 Plain English Summary
Translates dense legal language into clear, simple English that anyone can understand.
- What this contract is
- Who the parties are and their roles
- What it covers in plain terms
- Key terms: duration, payment, deliverables
- What happens if things go wrong
- The 3 most important things to know before signing

### 2. 🚨 Risk & Red Flag Detection
Identifies dangerous, unfair, or unusual clauses with severity scoring.
- Overall risk score 1-10
- Risk level: Low / Medium / High / Critical
- Each red flag: clause description, why it's risky, what to do
- Favourable clauses (protections that benefit you)

### 3. 📌 Obligation Extractor
Maps every obligation per party — never miss a contractual duty.
- Party A obligations with deadlines and consequences
- Party B obligations with deadlines and consequences
- Mutual obligations both parties share
- All key dates extracted

### 4. 🔍 Missing Clause Checker
Checks for standard protective clauses that should be present but aren't.
- Coverage score (percentage of standard clauses present)
- Missing clauses ranked by importance (Critical / High / Medium)
- Why each missing clause matters
- Adapts to contract type (general, service, employment, NDA)

### 5. 🔀 Contract Comparison
Upload two versions — see exactly what changed between drafts.
- Clauses added in Version 2
- Clauses removed from Version 1
- Specific term modifications with before/after
- Risk impact assessment (did it get better or worse?)
- Which version to prefer and what to negotiate

### 6. 💬 Legal Q&A
Ask any question about the contract in plain English.
- Answered from the actual document text
- Cites relevant clause or section
- Flags if the contract doesn't address the question

---

## Project Structure

```
legal_analyser/
│
├── legal_app.py         # Streamlit UI — main entry point
├── legal_parser.py      # extract text from PDF / Word / TXT
├── legal_ai.py          # all AI analysis operations
│
└── requirements.txt
```

---

## Prerequisites

- Python 3.9+
- Virtual environment activated
- Ollama running on remote GPU at `http://10.22.39.192:11434`
- Model `qwen2.5vl:latest` pulled on the remote GPU

---

## Installation

```powershell
cd legal_analyser

# Activate venv
C:\Dev\venv\Scripts\Activate.ps1

# Install
pip install -r requirements.txt
```

### `requirements.txt`

```
pymupdf
python-docx
streamlit
requests
python-dotenv
```

---

## Running the App

```powershell
cd "C:\Users\amith\Desktop\Confidential\Misc Projects\P3\legal_analyser"
C:\Dev\venv\Scripts\Activate.ps1
streamlit run legal_app.py
```

Open `http://localhost:8501`.
Click **Load sample contract (NDA)** to test immediately without uploading.

---

## Supported File Formats

| Format | Extension | Notes |
|---|---|---|
| PDF | .pdf | Most contracts — scanned PDFs may have lower accuracy |
| Word | .docx | Microsoft Word documents |
| Plain text | .txt | Copy-pasted contract text |

---

## How to Use

### Step 1 — Load contract
- Upload PDF or Word file in the sidebar
- Or paste contract text directly
- Or click "Load sample contract" to test

### Step 2 — Select contract type (sidebar)
Choosing the right type improves missing clause detection:
- `general` — any contract (default)
- `service` — service agreements, consulting contracts
- `employment` — job offers, employment agreements
- `nda` — non-disclosure agreements
- `partnership` — partnership, shareholder agreements

### Step 3 — Run analysis across 6 tabs
Each tab has its own analysis button. Run only what you need.

---

## Risk Scoring Guide

| Score | Level | Meaning |
|---|---|---|
| 1-3 | 🟢 Low | Standard, well-balanced contract |
| 4-6 | 🟡 Medium | Some unfavourable terms — negotiate |
| 7-8 | 🔴 High | Significant risks — lawyer review essential |
| 9-10 | 🔴 Critical | Extremely one-sided — do not sign without changes |

---

## Common Red Flags the AI Detects

| Red flag | Why it's dangerous |
|---|---|
| Unlimited liability | You could owe more than the contract is worth |
| One-sided termination | They can exit anytime; you cannot |
| Auto-renewal without notice | Locked in without realising it |
| IP ownership grab | Your work belongs to them permanently |
| Non-compete overreach | Prevents you from working in your field |
| Unilateral amendment | They can change terms without your consent |
| Injunctive relief without bond | They can get a court order against you cheaply |
| Indemnification imbalance | You pay their legal costs even if they were wrong |
| No limitation of liability | No cap on damages you could owe |

---

## Standard Clauses Checked

### General contracts
Limitation of Liability · Indemnification · Dispute Resolution · Force Majeure · Governing Law · Confidentiality · IP Ownership · Termination for Convenience · Amendment Procedure · Entire Agreement · Severability · Waiver · Assignment Rights · Notice Requirements

### Service contracts (additional)
SLA · Acceptance Criteria · Change Request Process · Data Protection · Warranty · Payment Terms and Late Fees · IP in Deliverables

### Employment contracts (additional)
Non-Compete · Non-Solicitation · Probation Period · Benefits and Leave · Performance Review · Grounds for Termination · Severance Terms

---

## Sample Q&A on the Built-in NDA

```
Q: "Can TechCorp sue for unlimited damages?"
A: Yes. Clause 5 (Remedies) states TechCorp is entitled to seek
   injunctive relief without posting bond. There is no liability cap
   in this agreement, meaning damages are theoretically unlimited.

Q: "What happens to confidential information after 2 years?"
A: Per Clause 3 (Term), upon termination the Receiving Party must
   promptly return or destroy all Confidential Information.

Q: "Does this NDA cover verbal information?"
A: The contract does not explicitly address verbal disclosures.
   This is a gap — standard NDAs typically specify whether oral
   communications are covered. Recommend clarifying before signing.

Q: "Is there a non-compete clause?"
A: No non-compete clause is present in this NDA. NDAs typically
   focus only on confidentiality, not restricting future employment.
```

---

## Contract Comparison Use Cases

| Scenario | How to use |
|---|---|
| Reviewing a counter-proposal | V1 = your draft, V2 = their counter |
| Checking a renewal | V1 = original, V2 = renewal version |
| Vendor contract revision | V1 = first draft, V2 = revised draft |
| Employment offer changes | V1 = initial offer, V2 = updated offer |

---

## Architecture — How It Works

```
Upload PDF / Word / TXT
        ↓
legal_parser.py extracts plain text
        ↓
extract_metadata() — identifies parties, dates, type
        ↓
User selects analysis tab and clicks button
        ↓
Prompt engineering per analysis type:
  summarise_contract()       → plain English prompt
  detect_risks()             → risk JSON prompt
  extract_obligations()      → obligation JSON prompt
  check_missing_clauses()    → clause checklist prompt
  compare_contracts()        → diff prompt (two texts)
  answer_legal_question()    → RAG-style Q&A prompt
        ↓
Qwen2.5-VL on remote GPU generates response
        ↓
JSON parsed → structured display in Streamlit
Disclaimer appended to every output
```

---

## Common Errors

| Error | Cause | Fix |
|---|---|---|
| `No text extracted from PDF` | Scanned/image PDF | Use OCR tool first or copy-paste text |
| `JSON parse error` | LLM returned non-JSON | Fallback values used automatically |
| `ModuleNotFoundError: fitz` | PyMuPDF not installed | `pip install pymupdf` |
| `Ollama connection error` | Remote GPU not reachable | Check `curl http://10.22.39.192:11434/api/tags` |
| Analysis cuts off | Contract too long | System uses first 4000 words — upload shorter extract |

---

## Limitations

- Works best on contracts under 20 pages (approx 5000 words)
- For very long contracts, upload section by section
- Scanned PDF images require OCR before upload
- Jurisdiction-specific nuances may not be detected
- AI may miss subtle legal implications — always use lawyer review

---

## Extending the Project

### Batch analyse multiple contracts

```python
from pathlib import Path
from legal_parser import extract_contract_text
from legal_ai     import detect_risks

results = []
for pdf_file in Path("contracts/").glob("*.pdf"):
    text   = extract_contract_text(pdf_file.read_bytes(), pdf_file.name)
    risk   = detect_risks(text)
    results.append({
        "file":  pdf_file.name,
        "score": risk["overall_risk_score"],
        "level": risk["risk_level"]
    })

# Sort by risk score
results.sort(key=lambda x: x["score"], reverse=True)
```

### Add clause library for suggestions

```python
SUGGESTED_CLAUSES = {
    "Limitation of Liability": """
Neither party shall be liable for indirect, incidental, or consequential
damages. Each party's total liability shall not exceed the fees paid
under this agreement in the 12 months preceding the claim.
""",
    "Force Majeure": """
Neither party shall be liable for failure to perform due to circumstances
beyond their reasonable control including natural disasters, government
actions, or infrastructure failures, provided the affected party gives
prompt written notice.
"""
}
```

---

## Part of a Larger Project Series

| # | Project | Core skill learned |
|---|---|---|
| 4 | PDF Document Analyser | Dynamic RAG, page references |
| 10 | Knowledge Graph AI | Entity and relationship extraction |
| 16 | Document Generator | Structured document creation |
| 20 | Resume Assistant | Structured extraction + scoring |
| 22 | **AI Legal Analyser** | **Risk scoring, clause detection, obligation mapping** |
| 23 | Docker + AWS | Containers, cloud deployment |

---

## Author

Built as part of an AI Solution Architecture learning project.
Model: `qwen2.5vl:latest` via Ollama on remote GPU `10.22.39.192:11434`
No OpenAI · No Anthropic · Fully open source · Not legal advice
