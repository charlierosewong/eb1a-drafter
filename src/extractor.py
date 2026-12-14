"""
Evidence extraction utilities
"""
import re
from pathlib import Path

def extract_beneficiary_name(case_dir: Path) -> str:
    """
    Extract beneficiary name from CV file

    Args:
        case_dir: Path to case directory

    Returns:
        Beneficiary's full name, or formatted case name as fallback
    """
    # Look for CV file
    cv_files = list(case_dir.glob('*cv.md'))

    if not cv_files:
        # Fallback to directory name
        return case_dir.name.replace('case-', '').replace('-', ' ').title()

    cv_path = cv_files[0]

    try:
        content = cv_path.read_text()

        # Look for name patterns in first 20 lines
        lines = content.split('\n')[:20]

        # First, try to find pattern: **Name, PhD/MD/JD** (most reliable for CVs)
        name_with_degree = re.search(r'\*\*([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+),\s*(?:PhD|MD|JD|Dr\.?)\*\*', content)
        if name_with_degree:
            return name_with_degree.group(1).strip()

        # Then try simpler patterns
        for line in lines:
            # Skip if this line is clearly a job title (comes with company name)
            if ',' in line and any(word in line for word in ['Inc', 'LLC', 'University', 'Institute', 'Company', 'Corp']):
                continue

            # Pattern: **Name** (2-3 words, starts with capital, no title words)
            match = re.search(r'\*\*([A-Z][a-z]+(?:\s+[A-Z][a-z]+){1,2})\*\*', line)
            if match:
                name = match.group(1).strip()
                # Exclude if it looks like a job title
                title_words = {'director', 'engineer', 'scientist', 'manager', 'lead', 'senior', 'principal', 'staff', 'research', 'assistant', 'associate', 'postdoctoral'}
                name_words = name.lower().split()
                if not any(word in title_words for word in name_words):
                    if len(name.split()) >= 2:  # At least first and last name
                        return name

            # Pattern 2: Name on line after "# Curriculum Vitae"
            if '# Curriculum Vitae' in line:
                # Next non-empty line should have name
                for next_line in lines[lines.index(line)+1:]:
                    if next_line.strip() and not next_line.startswith('**'):
                        # Skip if it's an address or email
                        if '@' not in next_line and not re.match(r'^[A-Z][a-z]+,', next_line):
                            continue
                    match = re.search(r'\*\*([A-Z][a-zA-Z\s\.]+(?:PhD|MD)?)\*\*', next_line)
                    if match:
                        return match.group(1).strip()

        # Fallback: look for any bolded name-like text
        match = re.search(r'\*\*([A-Z][a-z]+\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?(?:,\s*(?:PhD|MD|JD))?)\*\*', content)
        if match:
            return match.group(1).strip()

    except Exception as e:
        print(f"Error extracting name from {cv_path}: {e}")

    # Final fallback
    return case_dir.name.replace('case-', '').replace('-', ' ').title()


def get_case_metadata(case_dir: Path) -> dict:
    """
    Extract basic metadata for a case

    Args:
        case_dir: Path to case directory

    Returns:
        Dictionary with case metadata
    """
    files = [f for f in case_dir.iterdir() if f.suffix == '.md']

    # Check if statement has been generated
    output_dir = case_dir.parent.parent / "outputs" / case_dir.name
    statement_path = output_dir / "statement.md"
    evaluation_path = output_dir / "evaluation.json"

    if statement_path.exists():
        status = 'Statement generated'
        has_statement = True

        # Try to get composite score from evaluation
        composite_score = None
        if evaluation_path.exists():
            import json
            try:
                eval_data = json.loads(evaluation_path.read_text())
                composite_score = eval_data.get('composite_score')
            except:
                pass
    else:
        status = 'Ready to draft'
        has_statement = False
        composite_score = None

    return {
        'id': case_dir.name,
        'name': extract_beneficiary_name(case_dir),
        'file_count': len(files),
        'status': status,
        'has_statement': has_statement,
        'composite_score': composite_score
    }
