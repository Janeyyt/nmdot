"""
Create codebook for NMDOT Transportation Policy Survey
and run quota compliance check.

Sources:
  - DOCX survey instrument (parsed via lxml)
  - Value-coded CSV (17.07 export)
  - Text-coded CSV (16.21 export)
  - Reference codebook: LADPU_survey format

Output:
  - data/codebook_NMDOT_survey.xlsx
  - Quota compliance summary (printed)
"""

import re
import zipfile
from collections import OrderedDict

import pandas as pd
from lxml import etree

# ── Paths ──────────────────────────────────────────────────────────────
DOCX_PATH = "data/survey/NMDOT_project.docx"
TEXT_CSV = "data/survey/NMDOT project_April 9, 2026_16.21.csv"
VALUE_CSV = "data/survey/NMDOT project_April 9, 2026_17.07.csv"
CODEBOOK_OUT = "data/codebook_NMDOT_survey.xlsx"

# ── 1. Parse DOCX ─────────────────────────────────────────────────────

def parse_docx_paragraphs(docx_path):
    """Extract all paragraph texts from DOCX XML."""
    with zipfile.ZipFile(docx_path) as z:
        xml = z.read("word/document.xml")
    root = etree.fromstring(xml)
    ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    paragraphs = []
    for p in root.findall(".//w:p", ns):
        texts = p.findall(".//w:t", ns)
        full = "".join(t.text or "" for t in texts)
        paragraphs.append(full)
    return paragraphs


def extract_questions_from_docx(paragraphs):
    """
    Walk paragraph list and extract:
      - variable name (Q_D_1, Q_b_1, Q_L_1, etc.)
      - question text
      - response options with numeric codes
      - skip logic / display conditions
      - block membership
    """
    questions = OrderedDict()
    current_block = ""
    i = 0
    while i < len(paragraphs):
        text = paragraphs[i].strip()

        # Track blocks
        if text.startswith("Start of Block:"):
            current_block = text.replace("Start of Block:", "").strip()
            i += 1
            continue
        if text.startswith("End of Block:"):
            i += 1
            continue

        # Match question lines: "Q_D_1 What is your age group?" or "Q4 Before..."
        q_match = re.match(
            r"^(Q_?[A-Za-z0-9_]+(?:_[A-Za-z0-9_]+)*)\s+(.+)", text
        )
        if q_match:
            var_name = q_match.group(1)
            q_text = q_match.group(2).strip()

            # Skip instruction/info blocks that look like questions
            if var_name in ("Intro", "Instruction", "Information", "Instructions"):
                i += 1
                continue

            options = []
            notes = []
            j = i + 1

            # Collect response options and notes that follow
            while j < len(paragraphs):
                line = paragraphs[j].strip()

                # Stop at next question, block boundary, page break, or display logic
                if re.match(r"^(Q_?[A-Za-z0-9_]+(?:_[A-Za-z0-9_]+)*)\s+", line):
                    break
                if line.startswith("Start of Block:") or line.startswith("End of Block:"):
                    break

                # Skip logic → notes
                if line.startswith("Skip To:"):
                    notes.append(line)
                    j += 1
                    continue
                if line.startswith("Display this question"):
                    # Grab the condition on next line
                    if j + 1 < len(paragraphs):
                        notes.append(
                            "Display: " + paragraphs[j + 1].strip()
                        )
                        j += 2
                        continue
                    j += 1
                    continue

                # Response option with code: "Yes  (1)" or "18-24  (1)"
                opt_match = re.match(r"^[⊗]?(.+?)\s*\((\S+?)\)\s*$", line)
                if opt_match:
                    label = opt_match.group(1).strip()
                    code = opt_match.group(2).strip()
                    # Clean BWS item markers that embed variable names
                    label = re.sub(r"\s*\(Q_[A-Za-z0-9_]+\)\s*$", "", label)
                    options.append((code, label))
                    j += 1
                    continue

                # BWS items with embedded variable name
                bws_match = re.match(
                    r"^[⊗](.+?)\s*\((Q_[A-Za-z0-9_]+)\)\s*$", line
                )
                if bws_match:
                    label = bws_match.group(1).strip()
                    options.append(("", label))
                    j += 1
                    continue

                # Scale anchors and numbers — skip
                if line in (
                    "Most Preferred (1)", "Least Preferred (2)",
                    "Page Break",
                ) or re.match(r"^\d+$", line):
                    j += 1
                    continue

                # Scale anchor labels
                if line in (
                    "Very poor", "Excellent", "Strongly oppose", "Neutral",
                    "Strongly support", "Not at all confident", "Very confident",
                    "Very unlikely", "Very likely", "Very dissatisfied",
                    "Very satisfied", "Very unclear", "Very clear",
                ):
                    j += 1
                    continue

                # Text entry placeholder
                if line.startswith("_____"):
                    j += 1
                    continue

                # Empty or non-matching
                if not line:
                    j += 1
                    continue

                # Numbered scale value like "130 ()"
                if re.match(r"^\d+\s*\(\)$", line):
                    j += 1
                    continue

                # Anything else that's short could be a label fragment
                j += 1

            questions[var_name] = {
                "question": q_text,
                "options": options,
                "notes": "; ".join(notes) if notes else "",
                "block": current_block,
            }
            i = j
            continue

        i += 1

    return questions


def determine_variable_type(var_name, options, question_text):
    """Classify variable type based on name, options, and question."""
    if var_name.startswith("Q_b_"):
        return "BWS choice"
    if var_name.startswith("Q_L_"):
        return "ordinal (Likert 1-5)"
    if var_name.startswith("Q_F_") and var_name != "Q_F_5":
        return "ordinal (Likert 1-5)"
    if var_name in ("Q8_1", "Q8"):
        return "ordinal (slider 1-10)"

    if len(options) == 2:
        codes = {o[0] for o in options}
        if codes <= {"0", "1"}:
            return "binary"

    if "Select all that apply" in question_text:
        return "categorical (multi-select)"

    if "_TEXT" in var_name:
        return "string"

    if var_name == "Q_D_6":
        return "string (ZIP code)"

    if var_name in ("Q7_1", "Q_F_5"):
        return "string (open-ended)"

    if len(options) > 2:
        return "categorical"

    if len(options) == 2:
        return "binary"

    return "string"


def build_codebook_rows(questions):
    """Build list of dicts matching the LADPU codebook format."""
    rows = []
    for var_name, info in questions.items():
        q_text = info["question"]
        options = info["options"]
        notes = info["notes"]
        vtype = determine_variable_type(var_name, options, q_text)

        if options:
            # First row has variable name, label, type
            for idx, (code, label) in enumerate(options):
                row = {
                    "Variable": var_name if idx == 0 else "",
                    "Short Label": q_text if idx == 0 else "",
                    "Variable Type": vtype if idx == 0 else "",
                    "Value": code if code else "",
                    "Value Label": label,
                    "Notes": notes if idx == 0 else "",
                }
                rows.append(row)
        else:
            rows.append({
                "Variable": var_name,
                "Short Label": q_text,
                "Variable Type": vtype,
                "Value": "",
                "Value Label": "",
                "Notes": notes,
            })

    return rows


# ── 2. Quota compliance ───────────────────────────────────────────────

def run_quota_check(csv_path):
    """Compare sample demographics against quota targets."""
    df = pd.read_csv(csv_path, skiprows=[1, 2], low_memory=False)
    n = len(df)
    print(f"\n{'='*70}")
    print(f"QUOTA COMPLIANCE CHECK  (N = {n})")
    print(f"{'='*70}")
    print("All quotas subject to +/- 10% flexibility.\n")

    results = []

    # ── Age ──
    age_map = {
        "18-24": "18-34", "25-34": "18-34",
        "35-44": "35-54", "45-54": "35-54",
        "55-64": "55+", "65-74": "55+", "75 years and over": "55+",
    }
    age_targets = {"18-34": 30, "35-54": 32, "55+": 38}
    df["age_group"] = df["Q_D_1"].map(age_map)
    age_dist = df["age_group"].value_counts(normalize=True) * 100
    print("── AGE ──")
    for grp, target in age_targets.items():
        obs = age_dist.get(grp, 0)
        dev = obs - target
        status = "OK" if abs(dev) <= 10 else "OUT OF RANGE"
        print(f"  {grp:10s}  target={target:5.1f}%  observed={obs:5.1f}%  "
              f"dev={dev:+5.1f}pp  [{status}]")
        results.append({
            "Quota": "Age", "Category": grp, "Target %": target,
            "Observed %": round(obs, 1), "Deviation (pp)": round(dev, 1),
            "Status": status,
        })
    print()

    # ── Gender ──
    gender_targets = {"Male": 48, "Female": 52}
    gender_dist = df["Q_D_2"].value_counts(normalize=True) * 100
    print("── GENDER ──")
    for grp, target in gender_targets.items():
        obs = gender_dist.get(grp, 0)
        dev = obs - target
        status = "OK" if abs(dev) <= 10 else "OUT OF RANGE"
        print(f"  {grp:10s}  target={target:5.1f}%  observed={obs:5.1f}%  "
              f"dev={dev:+5.1f}pp  [{status}]")
        results.append({
            "Quota": "Gender", "Category": grp, "Target %": target,
            "Observed %": round(obs, 1), "Deviation (pp)": round(dev, 1),
            "Status": status,
        })
    print()

    # ── Household with children ──
    child_targets = {"Yes": (30, 35), "No": (65, 70)}
    child_dist = df["Q_D_5"].value_counts(normalize=True) * 100
    print("── HOUSEHOLD WITH CHILDREN ──")
    for grp, (lo, hi) in child_targets.items():
        obs = child_dist.get(grp, 0)
        mid = (lo + hi) / 2
        # Within range means obs is between lo-10 and hi+10
        status = "OK" if (lo - 10) <= obs <= (hi + 10) else "OUT OF RANGE"
        print(f"  {grp:10s}  target={lo}-{hi}%  observed={obs:5.1f}%  [{status}]")
        results.append({
            "Quota": "Household w/ children", "Category": grp,
            "Target %": f"{lo}-{hi}", "Observed %": round(obs, 1),
            "Deviation (pp)": "", "Status": status,
        })
    print()

    # ── Race (soft) ──
    # Multi-select: need to handle comma-separated in text version
    # Use primary (first-listed or sole) race for quota
    print("── RACE (soft quota) ──")
    race_targets = {
        "White": 75,
        "Black or African American": 13,
        "Asian or Pacific Islander": 6,
        "American Indian/Alaska Native or Other": 6,
    }

    def classify_race(val):
        if pd.isna(val):
            return "Unknown"
        val = str(val)
        # For multi-select, count any mention
        return val  # we'll handle below

    race_series = df["Q_D_8"].fillna("Unknown")
    race_counts = {k: 0 for k in race_targets}
    total_valid = 0
    for val in race_series:
        if val in ("Unknown", "Prefer not to answer"):
            continue
        total_valid += 1
        val_str = str(val)
        if "White" in val_str:
            race_counts["White"] += 1
        if "Black or African American" in val_str:
            race_counts["Black or African American"] += 1
        if "Asian" in val_str or "Pacific Islander" in val_str:
            race_counts["Asian or Pacific Islander"] += 1
        if "American Indian" in val_str or "Alaska Native" in val_str:
            race_counts["American Indian/Alaska Native or Other"] += 1
        elif "Other" in val_str and "White" not in val_str:
            race_counts["American Indian/Alaska Native or Other"] += 1

    for grp, target in race_targets.items():
        obs = (race_counts[grp] / total_valid * 100) if total_valid > 0 else 0
        dev = obs - target
        status = "OK" if abs(dev) <= 10 else "OUT OF RANGE"
        print(f"  {grp:40s}  target={target:5.1f}%  observed={obs:5.1f}%  "
              f"dev={dev:+5.1f}pp  [{status}]")
        results.append({
            "Quota": "Race (soft)", "Category": grp, "Target %": target,
            "Observed %": round(obs, 1), "Deviation (pp)": round(dev, 1),
            "Status": status,
        })
    print()

    # ── Ethnicity (soft) ──
    print("── ETHNICITY (soft quota) ──")
    eth_targets = {
        "Hispanic, Latino, or Spanish Origin": 48,
        "Not Hispanic, Latino, or Spanish Origin": 52,
    }
    eth_valid = df[df["Q_D_7"] != "Prefer not to answer"]["Q_D_7"]
    eth_dist = eth_valid.value_counts(normalize=True) * 100
    eth_short_names = {
        "Hispanic, Latino, or Spanish Origin": "Hispanic",
        "Not Hispanic, Latino, or Spanish Origin": "Non-Hispanic",
    }
    for grp, target in eth_targets.items():
        obs = eth_dist.get(grp, 0)
        dev = obs - target
        status = "OK" if abs(dev) <= 10 else "OUT OF RANGE"
        short = eth_short_names[grp]
        print(f"  {short:15s}  target={target:5.1f}%  observed={obs:5.1f}%  "
              f"dev={dev:+5.1f}pp  [{status}]")
        results.append({
            "Quota": "Ethnicity (soft)", "Category": short,
            "Target %": target, "Observed %": round(obs, 1),
            "Deviation (pp)": round(dev, 1), "Status": status,
        })
    print()

    # ── Household Income (soft) ──
    print("── HOUSEHOLD INCOME (soft quota) ──")
    income_targets = {
        "Less than $14,999": (10, 14),
        "$15,000 - $34,999": (20, 25),
        "$35,000 - $49,999": (10, 15),
        "$50,000 - $74,999": (15, 20),
        "$75,000 - $99,999": (10, 15),
        "$100,000 - $149,999": (10, 15),
        "$150,000 - $199,999": (5, 10),
        "$200,000 and over": (5, 10),
    }
    # Map text labels (CSV uses "Less than $14,999" not "Less than $15,000")
    income_dist = df["Q_D_4"].value_counts(normalize=True) * 100
    for grp, (lo, hi) in income_targets.items():
        obs = income_dist.get(grp, 0)
        status = "OK" if (lo - 10) <= obs <= (hi + 10) else "OUT OF RANGE"
        print(f"  {grp:25s}  target={lo:2d}-{hi:2d}%  "
              f"observed={obs:5.1f}%  [{status}]")
        results.append({
            "Quota": "Income (soft)", "Category": grp,
            "Target %": f"{lo}-{hi}", "Observed %": round(obs, 1),
            "Deviation (pp)": "", "Status": status,
        })
    print()

    return pd.DataFrame(results)


# ── 3. Main ────────────────────────────────────────────────────────────

if __name__ == "__main__":
    # --- Build codebook ---
    print("Parsing survey DOCX...")
    paragraphs = parse_docx_paragraphs(DOCX_PATH)
    questions = extract_questions_from_docx(paragraphs)
    print(f"  Found {len(questions)} questions/variables")

    rows = build_codebook_rows(questions)
    codebook_df = pd.DataFrame(
        rows, columns=["Variable", "Short Label", "Variable Type",
                        "Value", "Value Label", "Notes"]
    )

    # Add section headers as separator rows (like LADPU codebook)
    blocks_seen = set()
    final_rows = []
    for var_name, info in questions.items():
        block = info["block"]
        if block and block not in blocks_seen:
            blocks_seen.add(block)
            final_rows.append({
                "Variable": block,
                "Short Label": "",
                "Variable Type": "",
                "Value": "",
                "Value Label": "",
                "Notes": "",
            })
        # Add all rows for this variable
        for r in rows:
            if r["Variable"] == var_name or (
                r["Variable"] == "" and final_rows
                and any(fr["Variable"] == var_name for fr in final_rows)
            ):
                pass  # handled below

    # Rebuild with block headers
    final_rows = []
    blocks_seen = set()
    var_idx = 0
    for var_name, info in questions.items():
        block = info["block"]
        if block and block not in blocks_seen:
            blocks_seen.add(block)
            final_rows.append({
                "Variable": block,
                "Short Label": "",
                "Variable Type": "",
                "Value": "",
                "Value Label": "",
                "Notes": "",
            })
        # Get rows for this variable from codebook_df
        q_text = info["question"]
        options = info["options"]
        vtype = determine_variable_type(var_name, options, q_text)
        notes = info["notes"]

        if options:
            for idx, (code, label) in enumerate(options):
                final_rows.append({
                    "Variable": var_name if idx == 0 else "",
                    "Short Label": q_text if idx == 0 else "",
                    "Variable Type": vtype if idx == 0 else "",
                    "Value": code if code else "",
                    "Value Label": label,
                    "Notes": notes if idx == 0 else "",
                })
        else:
            final_rows.append({
                "Variable": var_name,
                "Short Label": q_text,
                "Variable Type": vtype,
                "Value": "",
                "Value Label": "",
                "Notes": notes,
            })

    codebook_df = pd.DataFrame(
        final_rows,
        columns=["Variable", "Short Label", "Variable Type",
                  "Value", "Value Label", "Notes"],
    )

    codebook_df.to_excel(CODEBOOK_OUT, index=False, sheet_name="Codebook")
    print(f"  Codebook saved to {CODEBOOK_OUT}")
    print(f"  Total rows: {len(codebook_df)}")

    # --- Quota check ---
    quota_df = run_quota_check(TEXT_CSV)

    # Save quota results to a second sheet
    with pd.ExcelWriter(CODEBOOK_OUT, engine="openpyxl", mode="a") as writer:
        quota_df.to_excel(writer, sheet_name="Quota Check", index=False)
    print(f"\nQuota check results added to {CODEBOOK_OUT} (sheet: 'Quota Check')")
