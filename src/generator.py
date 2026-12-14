"""
Multi-step agentic EB-1A statement generator.
Orchestrates evidence analysis, per-criterion RAG retrieval, section generation,
assembly, and LLM-as-judge evaluation in a pipeline.
"""

import os
import json
import re
import time
import logging
from pathlib import Path
from typing import Dict, List

from openai import OpenAI
from dotenv import load_dotenv

from rag import retrieve_for_criterion, retrieve, format_retrieved_context, get_collection

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

MODEL = "gpt-5.6"
MAX_OUTPUT_TOKENS = 20000

EVALUATION_THRESHOLDS = {
    'completeness': 80,
    'evidence_quality': 70,
    'regulatory_compliance': 85,
    'citation_accuracy': 75,
    'persuasiveness': 70,
    'coherence': 70,
    'retrieval_quality': 70,
}

# ============================================================================
# MULTI-STEP AGENTIC PIPELINE
# ============================================================================

def generate_full_statement(case_id: str) -> Dict:
    """
    Multi-step agentic generation pipeline:
      1. Load evidence files
      2. Analyze evidence → determine which criteria to argue
      3. For each criterion: retrieve regulatory context → generate section
      4. Generate intro, regulatory framework, final merits, conclusion
      5. Assemble full statement
      6. Evaluate with LLM-as-judge (7 dimensions)
    """
    logger.info("=" * 60)
    logger.info(f"Starting AGENTIC generation for case: {case_id}")
    logger.info("=" * 60)

    case_dir = Path(__file__).parent.parent / "cases" / case_id
    if not case_dir.exists():
        raise ValueError(f"Case directory not found: {case_dir}")

    start_time = time.time()
    total_input_tokens = 0
    total_output_tokens = 0
    retrieval_log = []

    # --- Step 1: Load evidence ---
    logger.info("\n[Step 1/6] Loading evidence files...")
    evidence_text = load_all_evidence(case_dir)
    logger.info(f"  Loaded {evidence_text['file_count']} files (~{len(evidence_text['content'])} chars)")

    # --- Step 2: Analyze evidence to pick criteria ---
    logger.info("\n[Step 2/6] Analyzing evidence to select criteria...")
    criteria_plan, usage = analyze_evidence(evidence_text)
    total_input_tokens += usage['input']
    total_output_tokens += usage['output']
    logger.info(f"  Selected criteria: {[c['name'] for c in criteria_plan]}")

    # --- Step 3: Per-criterion retrieval + generation ---
    logger.info("\n[Step 3/6] Generating criterion sections with per-criterion retrieval...")
    criterion_sections = []
    for i, criterion in enumerate(criteria_plan):
        logger.info(f"\n  --- Criterion {i+1}/{len(criteria_plan)}: {criterion['name']} ---")

        evidence_summary = criterion.get('evidence_summary', '')
        retrieved_chunks = retrieve_for_criterion(criterion['name'], evidence_summary, n_results=5)

        retrieval_log.append({
            'criterion': criterion['name'],
            'query_summary': evidence_summary[:100],
            'chunks_retrieved': len(retrieved_chunks),
            'sources': list({c['source'] for c in retrieved_chunks}),
            'distances': [c.get('distance') for c in retrieved_chunks],
        })

        regulatory_context = format_retrieved_context(retrieved_chunks)
        logger.info(f"  Retrieved {len(retrieved_chunks)} chunks from {len(retrieval_log[-1]['sources'])} sources")

        section, usage = generate_criterion_section(
            criterion, evidence_text, regulatory_context, i + 1
        )
        total_input_tokens += usage['input']
        total_output_tokens += usage['output']
        criterion_sections.append(section)
        logger.info(f"  Generated ~{len(section.split())} words")

    # --- Step 4: Generate framing sections ---
    logger.info("\n[Step 4/6] Generating framing sections (intro, framework, merits, conclusion)...")

    general_chunks = retrieve("EB-1A extraordinary ability 8 CFR 204.5(h) Kazarian two-step test", n_results=8)
    retrieval_log.append({
        'criterion': '_framework',
        'query_summary': 'General EB-1A regulatory framework',
        'chunks_retrieved': len(general_chunks),
        'sources': list({c['source'] for c in general_chunks}),
        'distances': [c.get('distance') for c in general_chunks],
    })
    general_context = format_retrieved_context(general_chunks)

    framing, usage = generate_framing_sections(
        evidence_text, criteria_plan, general_context
    )
    total_input_tokens += usage['input']
    total_output_tokens += usage['output']

    # --- Step 5: Assemble ---
    logger.info("\n[Step 5/6] Assembling full statement...")
    statement = assemble_statement(framing, criterion_sections, criteria_plan)
    logger.info(f"  Total: ~{len(statement.split())} words")

    # --- Step 6: Evaluate ---
    logger.info("\n[Step 6/6] Running 7-dimension evaluation...")
    evaluation = evaluate_statement_with_llm(statement, evidence_text, retrieval_log, case_id)

    input_cost = (total_input_tokens / 1_000_000) * 4
    output_cost = (total_output_tokens / 1_000_000) * 20
    total_cost = input_cost + output_cost
    elapsed = time.time() - start_time

    logger.info("\n" + "=" * 60)
    logger.info(f"Generation complete!")
    logger.info(f"  Score: {evaluation['composite_score']}/100")
    logger.info(f"  Recommendation: {evaluation['recommendation']}")
    logger.info(f"  Steps: {2 + len(criteria_plan)} LLM calls + {len(retrieval_log)} retrievals")
    logger.info(f"  Cost: ${total_cost:.4f}")
    logger.info(f"  Time: {elapsed:.1f}s")
    logger.info("=" * 60)

    return {
        'statement': statement,
        'evidence': {
            'files': evidence_text['files'],
            'file_count': evidence_text['file_count']
        },
        'evaluation': evaluation,
        'retrieval_log': retrieval_log,
        'metadata': {
            'model': MODEL,
            'input_tokens': total_input_tokens,
            'output_tokens': total_output_tokens,
            'cost': total_cost,
            'elapsed_time': elapsed,
            'pipeline_steps': 2 + len(criteria_plan),
            'retrieval_calls': len(retrieval_log),
        }
    }


# ============================================================================
# PIPELINE STEPS
# ============================================================================

def analyze_evidence(evidence_text: Dict) -> tuple[List[Dict], Dict]:
    """
    Step 2: LLM analyzes case evidence and selects which EB-1A criteria to argue.
    Returns a structured plan with criteria names and evidence summaries.
    """
    prompt = f"""You are an expert immigration attorney analyzing evidence for an EB-1A petition.

Review the evidence files below and determine which EB-1A criteria (8 CFR § 204.5(h)(3))
can be argued based on the available evidence.

EVIDENCE FILES:
{evidence_text['content']}

For each criterion you select, provide:
- The criterion key (one of: awards, membership, press, judging, original_contributions, scholarly_articles, exhibitions, critical_role, high_salary, commercial_success)
- A brief summary of what evidence supports it
- Which exhibit(s) are relevant

Select at least 3 criteria. Only select criteria with real supporting evidence.

Return ONLY valid JSON:
{{
  "criteria": [
    {{
      "name": "criterion_key",
      "display_name": "Human-readable criterion name",
      "evidence_summary": "Brief description of supporting evidence",
      "exhibits": ["A", "B"]
    }}
  ]
}}"""

    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        max_completion_tokens=2000,
    )

    result_text = response.choices[0].message.content
    result_text = _extract_json(result_text)
    plan = json.loads(result_text)

    usage = {
        'input': response.usage.prompt_tokens,
        'output': response.usage.completion_tokens,
    }

    return plan['criteria'], usage


def generate_criterion_section(
    criterion: Dict,
    evidence_text: Dict,
    regulatory_context: str,
    section_number: int,
) -> tuple[str, Dict]:
    """
    Step 3 (per-criterion): Generate one criterion section using retrieved regulatory context.
    Each section gets different RAG context tailored to its specific criterion.
    """
    roman = _to_roman(section_number)

    prompt = f"""You are an expert immigration attorney writing ONE section of an EB-1A supporting statement.

Write the section for criterion: {criterion['display_name']}

=== RETRIEVED REGULATORY CONTEXT (from vector search) ===
{regulatory_context}

=== CASE EVIDENCE ===
{evidence_text['content']}

=== INSTRUCTIONS ===
Write a complete section (3-5 pages, ~2000-4000 words) for this criterion:

1. Section heading: "## {roman}. {criterion['display_name']}"
2. State the regulatory standard — quote the specific 8 CFR § 204.5(h)(3) language from the retrieved context above
3. Present evidence from exhibits: {', '.join('Exhibit ' + e for e in criterion.get('exhibits', []))}
4. Analyze how the evidence meets the regulatory standard
5. Address the Kazarian framework where relevant
6. Conclude that this criterion is satisfied

Evidence summary: {criterion['evidence_summary']}

RULES:
- Cite exhibits for every factual claim (Exhibit A, Exhibit B, etc.)
- Quote regulatory language from the retrieved context
- Do NOT invent evidence
- Formal legal tone
- Markdown format"""

    response = client.responses.create(
        model=MODEL,
        input=prompt,
        reasoning={"effort": "medium"},
    )

    usage = {
        'input': response.usage.input_tokens,
        'output': response.usage.output_tokens,
    }

    return response.output_text, usage


def generate_framing_sections(
    evidence_text: Dict,
    criteria_plan: List[Dict],
    regulatory_context: str,
) -> tuple[Dict, Dict]:
    """
    Step 4: Generate intro, regulatory framework, final merits, and conclusion.
    Uses general EB-1A regulatory retrieval context.
    """
    criteria_summary = "\n".join(
        f"- {c['display_name']}: {c['evidence_summary']}"
        for c in criteria_plan
    )

    prompt = f"""You are an expert immigration attorney writing the framing sections of an EB-1A supporting statement.

The criterion sections have already been written. You need to write:
1. Introduction
2. Regulatory Framework
3. Final Merits Determination
4. Conclusion

=== RETRIEVED REGULATORY CONTEXT ===
{regulatory_context}

=== CRITERIA BEING ARGUED ===
{criteria_summary}

=== CASE EVIDENCE (for beneficiary details) ===
{evidence_text['content']}

=== INSTRUCTIONS ===

Return your response with these exact section markers:

---INTRODUCTION---
Write 1-2 pages:
- Title: "SUPPORTING STATEMENT FOR EB-1A CLASSIFICATION"
- Identify beneficiary (extract full name and credentials from CV)
- Brief field description and achievements
- State petition demonstrates extraordinary ability under 8 CFR § 204.5(h)(3)
- Roadmap of criteria to be argued

---FRAMEWORK---
Write 2-3 pages:
- EB-1A classification overview
- The 10 criteria explained (cite regulatory text from retrieved context)
- Kazarian two-step test
- Standard of proof ("preponderance of the evidence")

---MERITS---
Write 3-4 pages:
- Recap that {len(criteria_plan)}+ criteria are met (Kazarian Step 1)
- Synthesize totality of evidence
- Argue beneficiary has "risen to very top of field"
- National/international scope, sustained acclaim, future impact
- Conclude Kazarian Step 2 satisfied

---CONCLUSION---
Write 1-2 pages:
- Summarize key evidence
- Restate EB-1A requirements met
- Respectfully request approval

RULES:
- Quote 8 CFR § 204.5(h)(3) from retrieved regulatory context
- Formal legal tone, markdown format
- First mention: full name with credentials. After: "Dr. [Last Name]" or "the Beneficiary"
"""

    response = client.responses.create(
        model=MODEL,
        input=prompt,
        reasoning={"effort": "medium"},
    )

    text = response.output_text

    sections = {}
    for key in ['INTRODUCTION', 'FRAMEWORK', 'MERITS', 'CONCLUSION']:
        marker = f"---{key}---"
        start = text.find(marker)
        if start == -1:
            sections[key.lower()] = ""
            continue
        start += len(marker)
        next_markers = [text.find(f"---{k}---", start) for k in ['INTRODUCTION', 'FRAMEWORK', 'MERITS', 'CONCLUSION'] if text.find(f"---{k}---", start) > start]
        end = min(next_markers) if next_markers else len(text)
        sections[key.lower()] = text[start:end].strip()

    usage = {
        'input': response.usage.input_tokens,
        'output': response.usage.output_tokens,
    }

    return sections, usage


def assemble_statement(framing: Dict, criterion_sections: List[str], criteria_plan: List[Dict]) -> str:
    """Step 5: Assemble the full statement from generated parts."""
    parts = [
        framing.get('introduction', ''),
        framing.get('framework', ''),
    ]

    for section in criterion_sections:
        parts.append(section)

    parts.append(framing.get('merits', ''))
    parts.append(framing.get('conclusion', ''))

    return "\n\n---\n\n".join(part for part in parts if part)


# ============================================================================
# EVIDENCE LOADING
# ============================================================================

def load_all_evidence(case_dir: Path) -> Dict:
    """Load all evidence files from case directory."""
    case_files = sorted(case_dir.glob("*.md"))
    if not case_files:
        raise ValueError(f"No markdown files found in {case_dir}")

    evidence_content = ""
    file_list = []

    for i, file_path in enumerate(case_files):
        try:
            content = file_path.read_text()
            exhibit_id = chr(65 + i)
            evidence_content += f"\n\n--- EXHIBIT {exhibit_id}: {file_path.name} ---\n{content}\n"
            file_list.append({
                'exhibit': exhibit_id,
                'filename': file_path.name
            })
        except Exception as e:
            logger.warning(f"Could not read {file_path.name}: {e}")

    return {
        'content': evidence_content,
        'files': file_list,
        'file_count': len(file_list)
    }


# ============================================================================
# EVALUATION (7 DIMENSIONS)
# ============================================================================

def evaluate_statement_with_llm(
    statement: str,
    evidence_text: Dict,
    retrieval_log: List[Dict],
    case_id: str,
) -> Dict:
    """
    LLM-as-judge evaluation across 7 dimensions.
    Includes retrieval_quality as the 7th dimension.
    """
    evidence_content = evidence_text['content']

    retrieval_summary = "\n".join(
        f"- {r['criterion']}: {r['chunks_retrieved']} chunks from {r['sources']}"
        for r in retrieval_log
    )

    prompt = f"""You are an expert immigration attorney evaluating an EB-1A supporting statement.

STATEMENT TO EVALUATE:
{statement}

EVIDENCE FILES (EXHIBITS):
{evidence_content}

RETRIEVAL LOG (which regulatory chunks were used per criterion):
{retrieval_summary}

EVALUATION RUBRIC (0-100 scale):

1. COMPLETENESS (threshold >{EVALUATION_THRESHOLDS['completeness']})
   - All required sections present? Intro, regulatory framework, 3+ criteria, final merits, conclusion

2. EVIDENCE QUALITY (threshold >{EVALUATION_THRESHOLDS['evidence_quality']})
   - Tier 1 = citations >500, government deployment, major international awards
   - Tier 2 = moderate recognition, awards, significant adoption
   - Tier 3 = weak/unclear recognition, internal awards, minimal press

3. REGULATORY COMPLIANCE (threshold >{EVALUATION_THRESHOLDS['regulatory_compliance']})
   - Proper 8 CFR citations? Kazarian two-step addressed? Legal language correct?

4. CITATION ACCURACY (threshold >{EVALUATION_THRESHOLDS['citation_accuracy']})
   - All exhibit references exist? No invented exhibits? Citations support claims?

5. PERSUASIVENESS (threshold >{EVALUATION_THRESHOLDS['persuasiveness']})
   - Arguments compelling? "Risen to very top" standard addressed? Totality argument strong?

6. COHERENCE (threshold >{EVALUATION_THRESHOLDS['coherence']})
   - Logical flow? No contradictions? Consistent details throughout?

7. RETRIEVAL QUALITY (threshold >{EVALUATION_THRESHOLDS['retrieval_quality']})
   - Were the right regulatory sources retrieved for each criterion?
   - Does the statement cite specific regulatory language (not just generic legal knowledge)?
   - Are criterion-specific standards quoted from actual regulations?
   - Would different retrieval have produced a better argument?

BE HARSH. This is a real immigration petition.

Return ONLY valid JSON:
{{
  "scores": {{
    "completeness": 0-100,
    "evidence_quality": 0-100,
    "regulatory_compliance": 0-100,
    "citation_accuracy": 0-100,
    "persuasiveness": 0-100,
    "coherence": 0-100,
    "retrieval_quality": 0-100
  }},
  "composite_score": 0-100,
  "warnings": ["specific issue 1", "specific issue 2"],
  "strengths": ["specific strength 1", "specific strength 2"],
  "recommendation": "STRONG CASE / MODERATE CASE / WEAK CASE - brief explanation"
}}"""

    logger.info(f"  Calling {MODEL} for 7-dimension evaluation...")
    eval_start = time.time()

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            max_completion_tokens=3000,
        )

        result_text = response.choices[0].message.content
        result_text = _extract_json(result_text)
        eval_json = json.loads(result_text)

        eval_cost = (response.usage.prompt_tokens / 1_000_000) * 4 + \
                    (response.usage.completion_tokens / 1_000_000) * 20

        eval_time = time.time() - eval_start

        logger.info(f"  Evaluation complete: {eval_json['composite_score']}/100 ({eval_time:.1f}s, ${eval_cost:.4f})")

        eval_json['thresholds'] = EVALUATION_THRESHOLDS
        return eval_json

    except Exception as e:
        logger.error(f"LLM evaluation failed: {e}")
        logger.warning("Falling back to regex-based evaluation...")
        return evaluate_statement_fallback(statement, evidence_text)


def evaluate_statement_fallback(statement: str, evidence_text: Dict) -> Dict:
    """Fallback regex-based evaluation if LLM fails."""
    word_count = len(statement.split())
    section_count = len(re.findall(r'^##\s+', statement, re.MULTILINE))
    citation_count = len(set(re.findall(r'\(Exhibit [A-Z]\)', statement)))

    completeness = min(100, (section_count / 6) * 100)
    evidence_quality = 70
    regulatory_compliance = 85 if ('8 C.F.R.' in statement or '8 CFR' in statement) else 50
    citation_accuracy = min(100, (citation_count / 5) * 100)
    persuasiveness = 70
    coherence = 80 if word_count >= 10000 else 60
    retrieval_quality = 65

    composite = int(
        completeness * 0.12 + evidence_quality * 0.20 +
        regulatory_compliance * 0.15 + citation_accuracy * 0.13 +
        persuasiveness * 0.17 + coherence * 0.10 +
        retrieval_quality * 0.13
    )

    return {
        "scores": {
            "completeness": int(completeness),
            "evidence_quality": evidence_quality,
            "regulatory_compliance": int(regulatory_compliance),
            "citation_accuracy": int(citation_accuracy),
            "persuasiveness": persuasiveness,
            "coherence": int(coherence),
            "retrieval_quality": retrieval_quality,
        },
        "composite_score": composite,
        "warnings": ["Fallback evaluation used - LLM evaluation failed"],
        "strengths": ["Statement generated successfully"],
        "recommendation": "EVALUATION INCOMPLETE - Please review manually",
        "thresholds": EVALUATION_THRESHOLDS,
    }


# ============================================================================
# UTILITIES
# ============================================================================

def _extract_json(text: str) -> str:
    """Extract JSON object from LLM response that may contain extra text."""
    text = text.strip()
    if text.startswith('{'):
        return text
    start = text.find('{')
    end = text.rfind('}') + 1
    if start >= 0 and end > start:
        return text[start:end]
    return text


def _to_roman(n: int) -> str:
    vals = [(10, 'X'), (9, 'IX'), (5, 'V'), (4, 'IV'), (1, 'I')]
    result = ''
    for val, numeral in vals:
        while n >= val:
            result += numeral
            n -= val
    return result
