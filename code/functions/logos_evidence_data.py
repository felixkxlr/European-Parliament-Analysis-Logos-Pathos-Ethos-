import pandas as pd
import yaml
import re
import numpy as np

def load_evidence_patterns(filepath):
    """Lädt die Regex-Patterns aus der YAML-Datei."""
    
    compiled_patterns = {}
    with open(filepath, 'r', encoding='utf-8') as file:
        data = yaml.safe_load(file)
        
    categories = data.get("categories", {})
    for cat_name, cat_data in categories.items():
        patterns = []
        for entry in cat_data.get("patterns", []):
            regex_str = entry.get("regex")
            if regex_str:
                patterns.append(re.compile(regex_str, re.IGNORECASE))
        compiled_patterns[cat_name] = patterns
    
    return compiled_patterns


def logos_count_evidence_data(df_interventions, yaml_path, text_column):
    """Zählt Logos-Evidenz (Zahlen, Prozent, Währung) basierend auf Regex."""
    
    pattern_dict = load_evidence_patterns(yaml_path)

    texts = df_interventions[text_column].fillna('').astype(str)

    total_evidence_counts = np.zeros(len(df_interventions), dtype=int)

    for category, patterns in pattern_dict.items():
        col_name = f"logos_ed_{category}_count"
        
        cat_counts = np.zeros(len(df_interventions), dtype=int)
        
        for pat in patterns:
            matches = texts.str.count(pat)
            cat_counts += matches.astype(int)
        
        df_interventions[col_name] = cat_counts
        total_evidence_counts += cat_counts

    df_interventions['logos_ed_data_count'] = total_evidence_counts
        
    return df_interventions