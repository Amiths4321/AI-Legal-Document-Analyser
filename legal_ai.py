# legal_ai.py
import os
import json
import requests
from dotenv import load_dotenv

load_dotenv()

OLLAMA_HOST  = os.getenv("OLLAMA_HOST",  "http://10.22.39.192:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5vl:latest")
FENCE        = "```"

DISCLAIMER = (
    "\n\n---\n"
    "⚠️ **Disclaimer:** This is AI analysis for informational purposes only. "
    "It does not constitute legal advice. Always consult a qualified lawyer "
    "before signing any contract."
)


def call_llm(prompt: str, max_tokens: int = 2048) -> str:
    resp = requests.post(
        f"{OLLAMA_HOST}/api/generate",
        json={
            "model":   OLLAMA_MODEL,
            "prompt":  prompt,
            "stream":  False,
            "options": {"temperature": 0.1, "num_predict": max_tokens}
        },
        timeout=180
    )
    resp.raise_for_status()
    return resp.json()["response"].strip()


# ── 1. Plain English summary ──────────────────────────────────────────────────

def summarise_contract(text: str) -> str:
    """Translate contract into plain English."""
    prompt = (
        "You are a legal expert explaining a contract to a non-lawyer.\n"
        "Summarise this contract in plain, simple English.\n\n"
        f"CONTRACT:\n{text[:4000]}\n\n"
        "Provide:\n\n"
        "## What This Contract Is\n"
        "One sentence describing the type and purpose.\n\n"
        "## The Parties\n"
        "Who is involved and what is their role.\n\n"
        "## What It Covers\n"
        "Main subject matter in simple terms.\n\n"
        "## Key Terms\n"
        "Duration, payment, deliverables — bullet points.\n\n"
        "## What Happens If Things Go Wrong\n"
        "Termination, disputes, liability — in plain English.\n\n"
        "## The 3 Most Important Things to Know\n"
        "The 3 points a non-lawyer must understand before signing.\n\n"
        "Use simple language. Avoid legal jargon."
    )
    return call_llm(prompt, max_tokens=2048) + DISCLAIMER


# ── 2. Risk and red flag detection ────────────────────────────────────────────

def detect_risks(text: str) -> dict:
    """Identify risky clauses and score overall risk."""
    prompt = (
        "You are an expert contract lawyer reviewing for risks.\n"
        "Analyse this contract for risky, unfair, or dangerous clauses.\n\n"
        f"CONTRACT:\n{text[:4000]}\n\n"
        "Identify all risks and respond in this EXACT JSON format:\n"
        f"{FENCE}json\n"
        "{\n"
        '  "overall_risk_score": 7,\n'
        '  "risk_level": "High",\n'
        '  "red_flags": [\n'
        '    {\n'
        '      "clause": "Short description of the clause",\n'
        '      "risk": "Why this is risky",\n'
        '      "severity": "Critical/High/Medium/Low",\n'
        '      "recommendation": "What to do about it"\n'
        '    }\n'
        "  ],\n"
        '  "favourable_clauses": ["clause1", "clause2"],\n'
        '  "summary": "One sentence overall risk assessment"\n'
        "}\n"
        f"{FENCE}\n\n"
        "Score from 1 (very safe) to 10 (extremely risky).\n"
        "Risk levels: Low (1-3), Medium (4-6), High (7-8), Critical (9-10)."
    )

    raw = call_llm(prompt, max_tokens=2048)

    try:
        if FENCE in raw:
            parts = raw.split(FENCE)
            for part in parts:
                if part.startswith("json"):
                    raw = part[4:].strip()
                    break
        return json.loads(raw.strip())
    except Exception:
        return {
            "overall_risk_score": 5,
            "risk_level":         "Medium",
            "red_flags":          [{"clause": "Parse error", "risk": "Could not fully parse",
                                    "severity": "Low", "recommendation": "Review manually"}],
            "favourable_clauses": [],
            "summary":            "Analysis completed with parsing limitations."
        }


# ── 3. Obligation extractor ───────────────────────────────────────────────────

def extract_obligations(text: str) -> dict:
    """Extract all obligations per party."""
    prompt = (
        "You are a contract analyst extracting obligations.\n"
        "List EVERY obligation each party has under this contract.\n\n"
        f"CONTRACT:\n{text[:4000]}\n\n"
        "Respond in this EXACT JSON format:\n"
        f"{FENCE}json\n"
        "{\n"
        '  "party_a_name": "Name of first party",\n'
        '  "party_b_name": "Name of second party",\n'
        '  "party_a_obligations": [\n'
        '    {"obligation": "...", "deadline": "...", "consequence": "..."}\n'
        "  ],\n"
        '  "party_b_obligations": [\n'
        '    {"obligation": "...", "deadline": "...", "consequence": "..."}\n'
        "  ],\n"
        '  "mutual_obligations": ["obligation1", "obligation2"],\n'
        '  "key_dates": [\n'
        '    {"event": "...", "date": "..."}\n'
        "  ]\n"
        "}\n"
        f"{FENCE}\n\n"
        "Be thorough — include payment, delivery, reporting, confidentiality, "
        "notice, termination obligations."
    )

    raw = call_llm(prompt, max_tokens=2048)

    try:
        if FENCE in raw:
            parts = raw.split(FENCE)
            for part in parts:
                if part.startswith("json"):
                    raw = part[4:].strip()
                    break
        return json.loads(raw.strip())
    except Exception:
        return {
            "party_a_name":         "Party A",
            "party_b_name":         "Party B",
            "party_a_obligations":  [],
            "party_b_obligations":  [],
            "mutual_obligations":   [],
            "key_dates":            []
        }


# ── 4. Missing clause checker ─────────────────────────────────────────────────

def check_missing_clauses(text: str, contract_type: str = "general") -> dict:
    """Check for standard clauses that should be present."""
    standard_clauses = {
        "general": [
            "Limitation of Liability",
            "Indemnification",
            "Dispute Resolution / Arbitration",
            "Force Majeure",
            "Governing Law and Jurisdiction",
            "Confidentiality / NDA",
            "Intellectual Property Ownership",
            "Termination for Convenience",
            "Amendment / Modification Procedure",
            "Entire Agreement / Merger Clause",
            "Severability",
            "Waiver",
            "Assignment Rights",
            "Notice Requirements",
        ],
        "service": [
            "Service Level Agreement (SLA)",
            "Acceptance Criteria",
            "Change Request Process",
            "Data Protection / GDPR",
            "Warranty of Services",
            "Payment Terms and Late Fees",
            "Intellectual Property in Deliverables",
        ],
        "employment": [
            "Non-Compete Clause",
            "Non-Solicitation",
            "Probation Period",
            "Benefits and Leave",
            "Performance Review Process",
            "Grounds for Termination",
            "Severance Terms",
        ]
    }

    clauses_to_check = standard_clauses.get("general", [])
    if contract_type in standard_clauses:
        clauses_to_check += standard_clauses[contract_type]

    clauses_text = "\n".join(f"- {c}" for c in clauses_to_check)

    prompt = (
        "You are a contract lawyer checking for missing standard clauses.\n\n"
        f"CONTRACT:\n{text[:4000]}\n\n"
        f"Check which of these standard clauses are PRESENT and which are MISSING:\n"
        f"{clauses_text}\n\n"
        "Respond in this EXACT JSON format:\n"
        f"{FENCE}json\n"
        "{\n"
        '  "present": ["clause1", "clause2"],\n'
        '  "missing": [\n'
        '    {"clause": "...", "importance": "Critical/High/Medium", "reason": "Why it matters"}\n'
        "  ],\n"
        '  "coverage_score": 75\n'
        "}\n"
        f"{FENCE}\n\n"
        "Coverage score = percentage of standard clauses present (0-100)."
    )

    raw = call_llm(prompt, max_tokens=1024)

    try:
        if FENCE in raw:
            parts = raw.split(FENCE)
            for part in parts:
                if part.startswith("json"):
                    raw = part[4:].strip()
                    break
        return json.loads(raw.strip())
    except Exception:
        return {
            "present":        [],
            "missing":        [],
            "coverage_score": 50
        }


# ── 5. Contract comparison ────────────────────────────────────────────────────

def compare_contracts(text_v1: str, text_v2: str) -> str:
    """Compare two versions of a contract."""
    prompt = (
        "You are a legal expert comparing two versions of a contract.\n"
        "Identify ALL differences between Version 1 and Version 2.\n\n"
        f"VERSION 1:\n{text_v1[:2500]}\n\n"
        f"VERSION 2:\n{text_v2[:2500]}\n\n"
        "Provide a structured comparison:\n\n"
        "## Added in Version 2\n"
        "List clauses or terms ADDED that were not in Version 1.\n\n"
        "## Removed in Version 2\n"
        "List clauses or terms REMOVED from Version 1.\n\n"
        "## Modified Terms\n"
        "List specific changes to existing clauses.\n"
        "Format: **[Clause name]:** V1 said '...' → V2 says '...'\n\n"
        "## Risk Impact\n"
        "Did Version 2 become more or less risky? Why?\n\n"
        "## Recommendation\n"
        "Should you prefer V1 or V2? What to negotiate?"
    )
    return call_llm(prompt, max_tokens=2048) + DISCLAIMER


# ── 6. Legal Q&A ──────────────────────────────────────────────────────────────

def answer_legal_question(question: str, contract_text: str) -> str:
    """Answer a specific question about the contract."""
    prompt = (
        "You are a legal expert answering questions about a specific contract.\n"
        "Answer based ONLY on what is written in the contract.\n"
        "If the contract does not address this, say so clearly.\n\n"
        f"CONTRACT:\n{contract_text[:4000]}\n\n"
        f"QUESTION: {question}\n\n"
        "Provide:\n"
        "1. Direct answer\n"
        "2. Relevant clause or section reference\n"
        "3. Any important caveats or nuances\n\n"
        "ANSWER:"
    )
    return call_llm(prompt, max_tokens=512) + DISCLAIMER


# ── Contract metadata ─────────────────────────────────────────────────────────

def extract_metadata(text: str) -> dict:
    """Extract basic contract metadata."""
    prompt = (
        "Extract basic metadata from this contract.\n\n"
        f"CONTRACT START:\n{text[:2000]}\n\n"
        "Respond in JSON:\n"
        f"{FENCE}json\n"
        "{\n"
        '  "contract_type": "Service Agreement / NDA / Employment / etc.",\n'
        '  "party_a": "Name of first party",\n'
        '  "party_b": "Name of second party",\n'
        '  "effective_date": "...",\n'
        '  "expiry_date": "...",\n'
        '  "contract_value": "...",\n'
        '  "governing_law": "..."\n'
        "}\n"
        f"{FENCE}"
    )
    raw = call_llm(prompt, max_tokens=256)
    try:
        if FENCE in raw:
            parts = raw.split(FENCE)
            for part in parts:
                if part.startswith("json"):
                    raw = part[4:].strip()
                    break
        return json.loads(raw.strip())
    except Exception:
        return {
            "contract_type":  "Unknown",
            "party_a":        "Party A",
            "party_b":        "Party B",
            "effective_date": "Not specified",
            "expiry_date":    "Not specified",
            "contract_value": "Not specified",
            "governing_law":  "Not specified"
        }