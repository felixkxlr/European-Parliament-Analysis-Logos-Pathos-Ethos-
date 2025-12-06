from __future__ import annotations
import re
from pathlib import Path
from typing import Dict, Iterable, List, Optional
import pandas as pd
from xml.etree import ElementTree as ET

COLUMN_ORDER = [
    "date",
    "intervention_id",
    "speaker_id",
    "name",
    "nationality",
    "n_party",
    "p_group",
    "text",
]

def normalize_text(chunks: Iterable[str]) -> Optional[str]:
    """Normalize whitespace in concatenated text chunks."""
    text = " ".join(chunks).strip()
    return re.sub(r"\s+", " ", text)

def parse_intervention(
    element: ET.Element,
    session_meta: Dict[str, str],
    file_name: str,
) -> Optional[Dict[str, object]]:
    """Return a row dict for a spoken intervention with text, else None."""
    if element.get("mode") != "spoken":
        return None

    p_texts = []
    for child in element.findall("p"):
        if child.text:
            cleaned = child.text.strip()
            if cleaned:
                p_texts.append(cleaned)
                
    text = normalize_text(p_texts)
    
    if not text:
        return None

    return {
        "date": session_meta["date"],
        "intervention_id": element.get("id"),
        "speaker_id": element.get("speaker_id"),
        "name": element.get("name"),
        "nationality": element.get("nationality"),
        "n_party": element.get("n_party"),
        "p_group": element.get("p_group"),
        "text": text,
    }

def parse_xml_file(path: Path) -> List[Dict[str, object]]:
    """Parse a single XML file into row dicts."""
    tree = ET.parse(path)
    root = tree.getroot()
    session_meta = {
        "session_id": root.get("id"),
        "date": root.get("date"),
    }

    rows: List[Dict[str, object]] = []
    for section in root.findall("section"):
        for intervention in section.findall("intervention"):
            row = parse_intervention(intervention, session_meta, path.name)
            if row:
                rows.append(row)
    return rows

def build_corpus_df(root_dir: Path) -> pd.DataFrame:
    """Build DataFrame from all XML files in directory."""
    records: List[Dict[str, object]] = []
    for xml_path in sorted(root_dir.glob("*.xml")):
        records.extend(parse_xml_file(xml_path))

    df = pd.DataFrame.from_records(records, columns=COLUMN_ORDER)

    df["date"] = pd.to_datetime(df["date"], errors="raise")
    return df[COLUMN_ORDER]

if __name__ == "__main__":
    ROOT_DIR = Path(r"data\en")
    OUTPUT_DIR = Path(r"data")
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH = OUTPUT_DIR / "interventions.csv"

    corpus_df = build_corpus_df(ROOT_DIR)
    
    # Filter für Jahr 2018 hinzugefügt
    corpus_df = corpus_df[corpus_df['date'].dt.year != 2018]
    
    corpus_df.to_csv(OUTPUT_PATH, index=False)