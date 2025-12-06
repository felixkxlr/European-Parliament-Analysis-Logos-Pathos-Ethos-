import pandas as pd
import yaml
import numpy as np
from sklearn.feature_extraction.text import CountVectorizer

def load_argumentation_lexicon(filepath):
    """Lädt die Argumentation Indikatoren aus YAML-Datei."""

    phrases = []

    with open(filepath, 'r', encoding='utf-8') as file:
        data = yaml.safe_load(file)
        
        categories = data.get("categories", {})
        
        for items in categories.values():
            if items:
                phrases.extend(items)
        
        formatted_phrases = []
        for p in phrases:
            if isinstance(p, str) and p.strip():
                clean_p = p.strip().lower().replace(" ", "_")
                formatted_phrases.append(clean_p)

        final_phrases = sorted(list(set(formatted_phrases)))
        
        return final_phrases

def logos_count_argumentation_indicators(df_interventions, yaml_path, text_column):
    """Zählt Argumentations-Indikatoren"""
    
    df = df_interventions.copy()
    
    if text_column not in df.columns:
        print(f"Warnung: Spalte '{text_column}' nicht gefunden.")
        return df

    # Argumentationindikatoren laden
    vocabulary = load_argumentation_lexicon(yaml_path)
    
    if not vocabulary:
        df['logos_ai_count'] = 0
        return df

    vectorizer = CountVectorizer(
        vocabulary=vocabulary,
        lowercase=True,          
        token_pattern=r"(?u)\b\w+\b", 
        binary=False
    )
    
    texts = df[text_column].fillna('')

    matches = vectorizer.transform(texts)
    counts = np.array(matches.sum(axis=1)).flatten()
    
    # Jetzt schreiben wir in die Kopie 'df'
    df['logos_ai_count'] = counts
        
    return df