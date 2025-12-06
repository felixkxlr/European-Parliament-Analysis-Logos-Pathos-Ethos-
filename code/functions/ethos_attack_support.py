import pandas as pd
import yaml
import os

def load_ethos_resources(config_paths):
    """
    Lädt die Konfiguration und Lexika für die Ethos-Analyse.
    Berücksichtigt die Normalisierungslogik (Underscores für Phrasen).
    """
    resources = {}
    
    ethos_path = config_paths.get('ethos')

    with open(ethos_path, 'r', encoding='utf-8') as f:
        cfg = yaml.safe_load(f)
        
    targets_cfg = cfg.get('targets', {})
    
    # Rollen-Phrasen laden und normalisieren
    raw_roles = targets_cfg.get('role_phrases', [])
    resources['role_targets'] = {r.strip().lower().replace(" ", "_") for r in raw_roles}
    
    # Pronomen laden
    resources['pronouns'] = {p.lower() for p in targets_cfg.get('pronouns', [])}
    
    # Helper Funktion zum Laden von Textdateien
    def load_lexicon_set(filepath):
        words = set()
        if not filepath or not os.path.exists(filepath):
            print(f"Warning: Lexicon file not found or path empty: {filepath}")
            return words
            
        with open(filepath, 'r', encoding='utf-8') as f:
            for line in f:
                clean_line = line.split(';')[0].strip()
                if clean_line:
                    words.add(clean_line.lower())
        return words

    # Sentiment Lexika laden
    resources['pos_lexicon'] = load_lexicon_set(config_paths.get('sentiment_positive'))
    resources['neg_lexicon'] = load_lexicon_set(config_paths.get('sentiment_negative'))

    return resources

def calculate_ethos_for_text(text, res, window_size):
    """
    Analysiert einen Text auf Support/Attack-Muster um Zielbegriffe herum.
    Erwartet normalisierten Text (Tokens durch Leerzeichen getrennt, keine Satzzeichen).
    """
    if not isinstance(text, str) or not text:
        return 0, 0, 0

    tokens = text.split()
    n = len(tokens)
    
    target_indices = set()
    
    for i, token in enumerate(tokens):
        token_lower = token.lower()
        
        # Explizite Rollen 
        if token_lower in res['role_targets']:
            target_indices.add(i)
            continue
            
        # Pronomen
        if token_lower in res['pronouns']:
            target_indices.add(i)
            continue
            
        # Eigennamen mit Underscore
        if "_" in token and any(c.isupper() for c in token):
            target_indices.add(i)

    if not target_indices:
        return 0, 0, 0

    # Kontext-Fenster berechnen
    context_indices = set()
    for idx in target_indices:
        start = max(0, idx - window_size)
        end = min(n, idx + window_size + 1)
        
        for j in range(start, end):
            if j != idx:
                context_indices.add(j)

    support = 0
    attack = 0
    
    # Sentiment im Kontext zählen
    for idx in context_indices:
        word = tokens[idx].lower()
        
        if word in res['pos_lexicon']:
            support += 1
        elif word in res['neg_lexicon']:
            attack += 1
            
    return support, attack, support + attack

def ethos_analyze_attack_support(df_interventions, config_paths, text_column='text_normalized', window_size=5):
    """
    Hauptfunktion: Führt die Analyse auf einem DataFrame durch.
    """
    df = df_interventions.copy()
    
    res = load_ethos_resources(config_paths)

    results = df[text_column].apply(
        lambda x: calculate_ethos_for_text(x, res, window_size)
    )
    
    support_col, attack_col, total_col = zip(*results)
    
    df['ethos_support_count'] = support_col
    df['ethos_attack_count'] = attack_col
    df['ethos_total_count'] = total_col
    
    return df