import pandas as pd
import yaml
import os

def main():

    script_dir = os.path.dirname(os.path.abspath(__file__))
    
    input_file = os.path.join(script_dir, '../../data/lexica/NRC-Emotion-Lexicon.csv')
    output_file = os.path.join(script_dir, '../../data/lexica/pathos_lexicon.yaml')

    input_file = os.path.normpath(input_file)
    output_file = os.path.normpath(output_file)
    df_emolexicon = pd.read_csv(input_file, sep=';')
        
    """
    KONTEXT / LOGIK:
    Define Your Pathos Dictionary: Create your master "Pathos list" by combining 
    all words from the anger, fear, sadness, disgust, and joy categories.

    Why these? These represent the most potent and unambiguous emotional appeals 
    used in political rhetoric (e.g., "The outrageous policy will damage our hope for the future").

    Why not trust or anticipation? These are more ambivalent. Trust often blurs with Ethos, 
    and anticipation can be neutral. Focusing on the core emotions provides a clearer, 
    more potent signal.
    """
    
    df_emolexicon = df_emolexicon[(df_emolexicon['Trust'] == 0) & (df_emolexicon['Anticipation'] == 0)]

    word_list = df_emolexicon['English (en)'].dropna().tolist()

    yaml_daten = {
        'Emolex_wordlist': word_list
    }

    os.makedirs(os.path.dirname(output_file), exist_ok=True)


    with open(output_file, 'w', encoding='utf-8') as file:
        yaml.dump(yaml_daten, file, allow_unicode=True, default_flow_style=False)
    
if __name__ == "__main__":
    main()