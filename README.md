# Rhetorical Analysis of the European Parliament: Logos, Pathos, and Ethos

## 📖 About the Project

This project focuses on the Natural Language Processing (NLP) analysis of parliamentary debates. Specifically, it investigates the usage of the rhetorical modes of persuasion—**Logos, Pathos, and Ethos**—within the European Parliament.

The pipeline processes raw debate transcripts, normalizes the text using different linguistic models, and applies a custom classification approach to quantify rhetorical strategies over time (1999–2017).

## 📂 Project Structure

Below is an overview of the file structure to help you navigate the repository:

```text
├── code
│   ├── executables
│   │   ├── load_data.py          # Script to parse raw XML into CSV
│   │   └── load_emolex.py        # Script to extract emotions from emotion lexicon
│   ├── functions
│   │   ├── ethos_attack_support.py # Functions for Ethos detection
│   │   ├── logos_argumentation.py  # Functions for Logos argumentation
│   │   ├── logos_evidence_data.py  # Functions for Logos evidence
│   │   ├── normalizer.py           # Custom spaCy-based normalization logic
│   │   └── pathos_emolex_count.py  # Functions for Pathos scoring
│   ├── data_exploration.ipynb      # Initial EDA (Exploratory Data Analysis)
│   ├── logos_pathos_ethos_analysis.ipynb # Core analysis logic
│   ├── logos_pathos_ethos_visualisations.ipynb # Plotting and reporting
│   └── normalize_interventions.ipynb # Main normalization workflow
├── data
│   ├── en/                       # Contains the raw XML files
│   └── lexica/                   # Configuration files and dictionaries
│       ├── argumentation_indicators.yaml
│       ├── ethos_attack_support.yaml
│       ├── evidence_data_patterns.yaml
│       ├── hu_liu_negative.txt
│       ├── hu_liu_positive.txt
│       ├── NRC-Emotion-Lexicon.csv
│       └── pathos_lexicon.yaml
├── Plots/                        # Saved visualization outputs
├── .gitignore
├── README.md
└── requirements.txt              # Python dependencies
```

## 🚀 Getting Started

Follow these steps to set up the environment and run the analysis pipeline.

### Prerequisites

Ensure you have Python 3.8+ installed. You will also need to download the specific spaCy models used in the normalization step.

### Installation

Clone the repository and navigate to the project folder.

Install the required Python packages:

```Bash
pip install -r requirements.txt
```

## ⚙️ Workflow & Usage

The project is structured as a sequential pipeline. Please run the scripts and notebooks in the following order:

1. Data Loading ([load_data.py](code/executables/load_data.py))
    - **Goal:** Parse raw XML transcripts into a structured format.
    - **Input:** Raw XML files located in [data/en/](data/en/).
    - **Action:** Extracts relevant metadata (speaker, date, text) and debate content.
    - **Output:** A structured CSV file saved to the [data](data/) directory.

    ```Bash
    python code/executables/load_data.py
    ```

2. Data Exploration ([data_exploration.ipynb](code/data_exploration.ipynb))
    - **Goal:** Gain initial insights into the dataset.
    - Opens the CSV created in step 1.
    - Provides statistics on word counts, number of speeches per year, and data distribution.

3. Normalization ([normalize_interventions.ipynb](code/normalize_interventions.ipynb))
    - **Goal:** Preprocess and clean the text data.
    - Uses the [normalizer.py](code/functions/normalizer.py) module to tokenize, lemmatize, and clean the text.
    - **Feature:** Runs the normalization **using two different spaCy models** to allow for a comparative analysis of model performance.
    - **Output:** Two normalized datasets stored in the [data](data/) folder.

4. Rhetorical Analysis ([logos_pathos_ethos_analysis.ipynb](logos_pathos_ethos_analysis.ipynb))
    - **Goal:** Detect and quantify rhetorical devices.
    - Applies the detection algorithms from [code/functions/](code/functions/) to both normalized datasets.
    - Compares the results between the different normalization approaches.
    - **Output:** Final datasets containing scores/labels for Logos, Pathos, and Ethos stored in the [data](data/) directory.

5. Visualization ([logos_pathos_ethos_visualisations.ipynb](logos_pathos_ethos_visualisations.ipynb))
    - **Goal:** Visualize trends and results.
    - Generates charts showing the evolution of rhetorical strategies over the years.
    - Saves key figures to the [plots](plots/) directory for use in reports.

## 🤝 Contributing

Contributions are welcome! If you have suggestions for improving the rhetorical detection algorithm or the normalization pipeline, please feel free to open an issue or submit a pull request.

## 📝 License

This project is open-source and available under the [MIT License](LICENSE).
