import pandas as pd
import yaml
import numpy as np
from sklearn.feature_extraction.text import CountVectorizer

def load_emolex_words(filepath):
    """
    Lädt die Wortliste aus YAML-Datei.
    """
    words = []
    with open(filepath, 'r', encoding='utf-8') as file:
        yaml_data = yaml.safe_load(file)
        
        words = yaml_data.get('Emolex_wordlist', [])
        
        # Zu String konvertieren, Duplikate entfernen und sortieren
        words = [str(item) for item in words]
        words = sorted(list(set(words)))
        
        return words

def pathos_count_emolex_words(df_interventions, yaml_path, text_column):
    """Zählt Emolex-Wörter in einer spezifischen Spalte des DataFrames."""
    
    df = df_interventions.copy()
    
    if text_column not in df.columns:
        print(f"Warnung: Spalte '{text_column}' nicht gefunden.")
        return df
    
    words = load_emolex_words(yaml_path)

    # 2. Vokabular vorbereiten
    unique_lowercase_words = list(set(word.lower() for word in words))
    
    # 3. CountVectorizer initialisieren
    vectorizer = CountVectorizer(
        vocabulary=unique_lowercase_words, 
        lowercase=True,                  
        token_pattern=r"(?u)\b\w+\b",    
        binary=False                    
    )
    
    texts = df[text_column].fillna('')

    word_counts_matrix = vectorizer.transform(texts)
    counts_per_row = np.array(word_counts_matrix.sum(axis=1)).flatten()
    
    # Jetzt schreiben wir in die Kopie 'df'
    df['pathos_emolex_hits'] = counts_per_row
    
    return df