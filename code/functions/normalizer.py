import spacy
import yaml
import re
import os
import pandas as pd
from spacy.matcher import PhraseMatcher
from tqdm import tqdm

class Normalizer:
    def __init__(self, config_paths):
        self.config_paths = config_paths
        self.configs = self._load_yaml_configs(config_paths)
        
        self.nlp_lg = spacy.load("en_core_web_lg", disable=["parser"])
        self.nlp_sm = spacy.load("en_core_web_sm", disable=["parser"])
        
        self.protected_words = set()
        self.phrases_to_merge = []
        self._setup_lists()
    
        self._configure_model(self.nlp_lg)
        self._configure_model(self.nlp_sm)

    def _configure_model(self, nlp):
        """Wendet Stopwords und Matcher auf das übergebene Modell an."""
        
        for word in self.protected_words:
            if word in nlp.vocab:
                nlp.vocab[word].is_stop = False
        
        matcher = PhraseMatcher(nlp.vocab, attr="LOWER")
        patterns = list(nlp.tokenizer.pipe(self.phrases_to_merge))
        matcher.add("YAML_PHRASES", patterns)
        
        nlp.my_custom_matcher = matcher

    def _load_yaml_configs(self, paths):
        loaded = {}
        for key, path in paths.items():
            if str(path).endswith(('.yaml', '.yml')):
                with open(path, 'r', encoding='utf-8') as f:
                    loaded[key] = yaml.safe_load(f)
        return loaded

    def _load_txt_file(self, filepath):
        words = set()
        if os.path.exists(filepath):
            with open(filepath, 'r', encoding='utf-8') as f:
                for line in f:
                    clean = line.strip()
                    if clean and not clean.startswith(';'):
                        words.add(clean.lower())
        return words

    def _setup_lists(self):
        # Logos / Phrasen
        arg_cats = self.configs.get('argumentation', {}).get('categories', {})
        for items in arg_cats.values():
            for item in items:
                text = item.lower()
                if " " in text:
                    self.phrases_to_merge.append(text)
                else:
                    self.protected_words.add(text)

        # Ethos / Sentiment / Sonstiges
        ethos_targets = self.configs.get('ethos', {}).get('targets', {})
        self.protected_words.update([p.lower() for p in ethos_targets.get('pronouns', [])])
        self.phrases_to_merge.extend([r.lower() for r in ethos_targets.get('role_phrases', [])])
        
        if 'sentiment_positive' in self.config_paths:
            self.protected_words.update(self._load_txt_file(self.config_paths['sentiment_positive']))
        if 'sentiment_negative' in self.config_paths:
            self.protected_words.update(self._load_txt_file(self.config_paths['sentiment_negative']))

        self.protected_words.update(["percent", "per", "cent", "euro", "euros", "dollar", "dollars", "eur", "usd", "gbp", "billion", "million"])
        self.protected_words.update(["not", "no", "never", "neither", "nor", "without"])

    def _clean_article_refs(self, text):
        if not isinstance(text, str): return ""
        return re.sub(r'(?i)\b(article|rule|paragraph)\s+\d+\b', '', text)

    def _process_doc_to_string(self, doc, matcher):
        spans_to_merge = []

        matches = matcher(doc)
        for match_id, start, end in matches:
            spans_to_merge.append(doc[start:end])
            
        for ent in doc.ents:
            if ent.label_ in ['PERSON', 'ORG', 'GPE', 'NORP']:
                spans_to_merge.append(ent)

        filtered_spans = spacy.util.filter_spans(spans_to_merge)

        with doc.retokenize() as retokenizer:
            for span in filtered_spans:
                retokenizer.merge(span)

        normalized_tokens = []
        for token in doc:
            if token.ent_type_ in ['DATE', 'TIME']: continue

            is_keyword = token.text.lower() in self.protected_words
            is_symbol = token.text in ['%', '$', '€', '£']

            if token.like_num or is_symbol or token.is_currency:
                normalized_tokens.append(token.text)
                continue
            
            if token.is_punct or token.is_space: continue
            
            if token.is_stop and not is_keyword: continue

            if " " in token.text: 
                normalized_tokens.append(token.text.replace(" ", "_"))
            else:
                normalized_tokens.append(token.lemma_.lower())
        
        return " ".join(normalized_tokens)

    def normalize_column(self, series: pd.Series, model_size="lg") -> pd.Series:
        
        if model_size == "sm":
            nlp = self.nlp_sm
            batch_size = 200
        else:
            nlp = self.nlp_lg
            batch_size = 50
            
        cleaned_texts = [self._clean_article_refs(str(text)) for text in series]
        
        docs = nlp.pipe(cleaned_texts, batch_size=batch_size)
        
        result_list = []
        
        matcher = nlp.my_custom_matcher
        
        for doc in tqdm(docs, total=len(series), desc=f"Normalizing ({model_size})"):
            result_list.append(self._process_doc_to_string(doc, matcher))
            
        return pd.Series(result_list, index=series.index)