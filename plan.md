# **Detailed Execution Plan: Burmese NLP Research Dataset**

I want to turn this into an actual research project that you can execute independently, from an empty GitHub repository to a published Hugging Face dataset and a research paper.

I'm going to treat this as a project you are personally leading, not just an academic exercise.

The project will have four main outputs:

1. A high-quality synthetic Burmese NLP dataset.
2. An automated data-generation and validation pipeline.
3. A reproducible model evaluation and benchmarking framework.
4. A research report documenting the findings.

# **Part 1. Define exactly what you are building**

## **1.1 Project identity**

Project specification v1.0

# **BurmeseNLP-Robust**

**A Synthetic Benchmark for Burmese Linguistic Variation and NLP Robustness**

**Research domain:** Natural Language Processing

**Language:** Burmese (Myanmar)

**Primary task:** Intent classification

**Data type:** Synthetic text

**Publication:** Hugging Face Datasets

**Implementation:** Python

**Research output:** Dataset + benchmark + technical paper

### **1.2 The problem you are investigating**

Here is the research problem I want you to focus on:

Burmese speakers do not always write the same sentence in the same way.

For example, someone might ask for an explanation using formal Burmese, conversational Burmese, or a mixture of Burmese and English.

Consider:

| Writing style  | Example                               |
| -------------- | ------------------------------------- |
| Formal         | Python အကြောင်း ရှင်းပြပေးပါ။         |
| Conversational | Python အကြောင်း ပြောပြပေးပါ။          |
| Code-switched  | Python အကြောင်း explain လုပ်ပေးပါ။    |
| Informal       | Python အကြောင်း explain လုပ်ပေးပါကွာ။ |

All four examples communicate a similar intent.

However, NLP models may perform differently depending on the writing style.

Your research will investigate:

- Whether multilingual models understand these variations.
- Which types of Burmese variation cause performance degradation.
- Whether fine-tuning with synthetic examples improves robustness.
- Whether improvements transfer to independently written Burmese sentences.

This gives your project a specific research question.

### **1.3 Research questions**

Write these into your project specification.

**RQ1:** How accurately do multilingual NLP models classify Burmese user intents across different linguistic variations?

**RQ2:** Which types of Burmese linguistic variation cause the greatest reduction in classification performance?

**RQ3:** Can synthetic Burmese training data improve model robustness across linguistic variations?

**RQ4:** Does training with synthetic data generalize to independently written, human-validated Burmese examples?

RQ4 is particularly important. Without it, you risk demonstrating that models perform well on data resembling the data used to train them, rather than demonstrating real-world improvement.

# **Part 2. Research before writing code**

## **2.1 Conduct a literature and dataset review**

Do not start generating data immediately.

Your first job is to understand what already exists.

Investigate these areas:

| Research area          | What to investigate                         |
| ---------------------- | ------------------------------------------- |
| Burmese NLP            | Existing Burmese NLP tasks and resources    |
| Code-switching         | Burmese-English language mixing             |
| Orthographic variation | Spelling, Unicode and writing differences   |
| Synthetic data         | LLM-generated training data                 |
| NLP robustness         | Model performance under distribution shifts |
| Cross-lingual models   | Multilingual model performance on Burmese   |

Use these resources:

- [ACL Anthology](https://aclanthology.org/?utm_source=chatgpt.com) — academic NLP papers.
- [Google Scholar](https://scholar.google.com/?utm_source=chatgpt.com) — broader academic research.
- [Hugging Face Datasets](https://huggingface.co/datasets?utm_source=chatgpt.com) — existing datasets.
- [Papers with Code](https://paperswithcode.com/?utm_source=chatgpt.com) — research and benchmark implementations.

### **Specific searches to perform**

Search these exact topics:

```plaintext
Burmese natural language processing datasets

Burmese-English code switching NLP

Burmese language orthographic variation

Synthetic data generation low resource languages

LLM generated synthetic data NLP classification

Robustness evaluation multilingual language models

Burmese NLP benchmark evaluation
```

### **Create a literature review spreadsheet**

For every relevant paper or dataset, record:

| Field              | Description                      |
| ------------------ | -------------------------------- |
| Title              | Paper or dataset name            |
| Authors            | Research authors                 |
| Year               | Publication year                 |
| Research objective | What problem it addresses        |
| Language           | Supported languages              |
| Dataset size       | Number of examples               |
| Methodology        | How data was collected/generated |
| Models             | Models evaluated                 |
| Limitations        | What remains unsolved            |
| Relevance          | How it relates to your project   |

**Target:** Review at least 15 relevant papers or dataset publications before finalizing your research gap.

Do not artificially force a gap. If existing research already covers your proposed contribution, refine the research question.

## **2.2 Create a research gap document**

Create:

```plaintext
research/
└── research_gap.md
```

It should contain:

1. Background.
2. Existing Burmese NLP resources.
3. Existing research on Burmese-English code-switching.
4. Existing research on orthographic variation.
5. Limitations in current datasets and evaluation methods.
6. Your proposed contribution.
7. Research questions.

**Deliverable:** A documented research gap supported by actual literature.

# **Part 3. Design the dataset properly**

This is where you need to be precise.

## **3.1 Define the dataset tasks**

For version 1, use only one supervised task:

**Burmese intent classification.**

Do not mix sentiment analysis, NER, question answering and intent classification into one initial benchmark.

You can develop those as separate datasets later.

## **3.2 Define the intent categories**

I recommend these eight labels:

| ID  | Label                    | Description                |
| --- | ------------------------ | -------------------------- |
| 1   | `information_request`    | Requesting information     |
| 2   | `explanation_request`    | Requesting an explanation  |
| 3   | `recommendation_request` | Requesting recommendations |
| 4   | `comparison_request`     | Requesting comparisons     |
| 5   | `help_request`           | Requesting assistance      |
| 6   | `complaint`              | Expressing dissatisfaction |
| 7   | `opinion_expression`     | Expressing an opinion      |
| 8   | `definition_request`     | Asking for a definition    |

Create a label specification file.

`configs/labels.yaml`

```yaml
labels:
  information_request:
    description: >
      A request for factual or general information.

  explanation_request:
    description: >
      A request to explain a concept, process, or subject.

  recommendation_request:
    description: >
      A request for suggestions or recommendations.

  comparison_request:
    description: >
      A request to compare two or more things.

  help_request:
    description: >
      A request for practical assistance.

  complaint:
    description: >
      An expression of dissatisfaction about an issue.

  opinion_expression:
    description: >
      An expression of a personal view or judgment.

  definition_request:
    description: >
      A request for the meaning of a term or concept.
```

These definitions must be mutually distinguishable. For example, a request for information and a request for an explanation can overlap. Write annotation rules for ambiguous cases before generating the dataset.

## **3.3 Define linguistic variation categories**

Use four initial categories.

**A. Standard Burmese**

Grammatically conventional written Burmese.

ကျေးဇူးပြု၍ Python အကြောင်း ရှင်းပြပေးပါ။

**B. Conversational Burmese**

Natural everyday conversational expressions.

Python အကြောင်း ပြောပြပေးပါ။

**C. Burmese-English code-switching**

Burmese and English mixed naturally.

Python အကြောင်း explain လုပ်ပေးပါ။

**D. Informal spelling and expressions**

Informal writing patterns, contractions and colloquial expressions.

Python အကြောင်း explain လုပ်ပေးပါကွာ။

Important: These categories are not necessarily mutually exclusive in real language. For the first benchmark, define a primary variation label based on the dominant characteristic. You can later add multilabel linguistic annotations.

Also, do not deliberately introduce incorrect Unicode sequences just to create a variation category. Unicode corruption, normalization differences and spelling variation are separate phenomena and should be studied separately.

## **3.4 Define domains**

Generate examples from different subject areas.

I recommend six:

1. Technology
2. Education
3. Daily life
4. Finance
5. Shopping
6. Travel

This prevents your dataset from becoming a technology-only benchmark.

## **3.5 Define dataset size**

My proposed initial target is:

# **2,400**

**Synthetic candidate examples**

Initial generation target, not the final accepted count.

| Variation              | Target    |
| ---------------------- | --------- |
| Standard Burmese       | 600       |
| Conversational Burmese | 600       |
| Code-switching         | 600       |
| Informal expressions   | 600       |
| **Total**              | **2,400** |

This produces approximately 75 examples per intent within each variation group.

But do not treat 2,400 as a mandatory publication size. Your final dataset may be smaller after quality filtering.

Aim for:

- 100% structurally valid records.
- No duplicate records.
- Clear label definitions.
- High human-verified linguistic quality.
- Balanced class and variation coverage.

# **Part 4. Build the synthetic generation engine**

Now we start engineering.

## **4.1 Create the project repository**

Create a GitHub repository:

`burmese-nlp-robust`

Suggested description:

> An open-source research project investigating linguistic variation and robustness in Burmese NLP through synthetic dataset generation and multilingual model evaluation.

Initialize the repository:

```bash
mkdir burmese-nlp-robust
cd burmese-nlp-robust

git init

python -m venv .venv
```

Activate the environment.

Windows:

```powershell
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install \
    datasets \
    transformers \
    accelerate \
    torch \
    scikit-learn \
    pandas \
    pyarrow \
    pydantic \
    pyyaml \
    sentencepiece \
    matplotlib \
    seaborn \
    evaluate \
    huggingface_hub \
    python-dotenv
```

For production, pin and record exact dependency versions. Check PyTorch installation instructions for your hardware before installing a CUDA-specific build.

## **4.2 Create the directory structure**

```plaintext
burmese-nlp-robust/
│
├── configs/
│   ├── labels.yaml
│   ├── domains.yaml
│   └── generation.yaml
│
├── prompts/
│   ├── generate_base.txt
│   ├── generate_variants.txt
│   └── quality_review.txt
│
├── src/
│   ├── generation/
│   │   ├── generator.py
│   │   └── provider.py
│   │
│   ├── processing/
│   │   ├── normalize.py
│   │   ├── deduplicate.py
│   │   └── split.py
│   │
│   ├── validation/
│   │   ├── schema.py
│   │   ├── structural.py
│   │   └── semantic.py
│   │
│   └── evaluation/
│       ├── train.py
│       ├── evaluate.py
│       └── robustness.py
│
├── data/
│   ├── raw/
│   ├── processed/
│   ├── validated/
│   └── final/
│
├── research/
│   ├── literature_review.md
│   ├── research_gap.md
│   └── methodology.md
│
├── experiments/
│
├── tests/
│
├── scripts/
│
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

Keep API keys in `.env`, never in source code or dataset files.

## **4.3 Design your dataset schema**

Every example should have a consistent structure.

I recommend this schema:

```json
{
  "id": "mmir-000001",
  "text": "Python အကြောင်း explain လုပ်ပေးပါ။",
  "intent": "explanation_request",
  "variation": "code_switched",
  "domain": "technology",
  "source": "synthetic",
  "generator_model": "model_identifier",
  "semantic_group_id": "scenario-000001",
  "generation_version": "v1",
  "review_status": "pending"
}
```

A few important decisions:

- `id`: Unique identifier.
- `text`: Original Burmese text.
- `intent`: Target classification label.
- `variation`: Linguistic variation.
- `domain`: Topic.
- `source`: Synthetic or human-authored.
- `generator_model`: Actual model identifier and version.
- `semantic_group_id`: Connects equivalent linguistic variants.
- `generation_version`: Identifies the generation pipeline.
- `review_status`: Validation status.

I would also keep normalization outputs in a separate field or processing artifact. Do not silently replace original text.

## **4.4 Implement data generation**

Your generation process should be hierarchical.

## **Generation architecture**

**Intent + Domain + Scenario**

**Generate canonical Burmese sentence**

**Generate linguistic variants**

**Validate semantic consistency**

**Candidate dataset**

### **Step A: Generate canonical examples**

For each intent and domain, generate a collection of natural Burmese sentences.

Example generation instruction:

```plaintext
You are generating a Burmese NLP research dataset.

Task:
Generate natural Burmese user utterances.

Intent:
explanation_request

Domain:
technology

Requirements:
1. Use natural Burmese.
2. Generate diverse sentence structures.
3. Avoid repetitive templates.
4. Do not mix English unnecessarily.
5. Each sentence must clearly express the specified intent.
6. Do not include explanations or metadata outside the requested JSON.
7. Do not include personal or sensitive information.

Return structured JSON.
```

### **Step B: Generate linguistic variations**

Take each canonical example and ask the model to generate equivalent expressions.

```plaintext
Original sentence:
Python အကြောင်း ရှင်းပြပေးပါ။

Generate equivalent expressions in:

1. Conversational Burmese
2. Burmese-English code-switching
3. Informal Burmese

Requirements:
- Preserve the original meaning.
- Preserve the original intent.
- Do not translate into English.
- Do not invent additional questions.
- Make each variation linguistically natural.

Return JSON.
```

### **Step C: Save generation metadata**

For every generation batch, save:

- Model provider.
- Model ID and version.
- Prompt version.
- Temperature and other generation settings.
- Timestamp.
- Number of requested examples.
- Number of accepted examples.
- Number of rejected examples.

This is important for reproducibility.

### **Step D: Batch generation**

Do not generate 2,400 examples in one API request.

Start with 50–100 canonical scenarios per batch. Generate variants in separate batches, then validate each batch.

This makes debugging and quality control much easier.

# **Part 5. Data validation and quality assurance**

This is arguably the most important engineering component.

Generating text is straightforward. Establishing that the generated text is correct is much harder.

I want you to build validation as an independent pipeline.

## **5.1 Structural validation**

Use Pydantic to enforce the dataset schema.

Create `src/validation/schema.py`:

```python
from typing import Literal
from pydantic import BaseModel, Field


Intent = Literal[
    "information_request",
    "explanation_request",
    "recommendation_request",
    "comparison_request",
    "help_request",
    "complaint",
    "opinion_expression",
    "definition_request",
]

Variation = Literal[
    "standard",
    "conversational",
    "code_switched",
    "informal",
]


class DatasetExample(BaseModel):
    id: str
    text: str = Field(min_length=3)
    intent: Intent
    variation: Variation
    domain: str
    source: Literal["synthetic", "human"]
    generator_model: str | None = None
    semantic_group_id: str
    generation_version: str
    review_status: Literal[
        "pending",
        "machine_reviewed",
        "human_verified",
        "rejected",
    ]
```

Your validator should reject records with:

- Missing fields.
- Invalid labels.
- Empty sentences.
- Invalid data types.
- Duplicate IDs.
- Invalid variation categories.
- Missing semantic group identifiers.

## **5.2 Unicode validation**

Burmese Unicode handling requires particular care.

Implement checks for:

- Unicode normalization.
- Unexpected control characters.
- Replacement characters.
- Invalid or suspicious character sequences.
- Unexpected whitespace.
- Mixed or inconsistent encoding.

Use Python's `unicodedata` module.

```python
import unicodedata


def normalize_text(text: str) -> str:
    text = unicodedata.normalize("NFC", text)
    text = " ".join(text.split())
    return text
```

Important: Keep the original text unchanged in your raw dataset. Store normalized text separately.

NFC normalization is a technical normalization step, not a complete Burmese orthographic correction system.

## **5.3 Deduplication**

You need three types of deduplication.

| Method              | Purpose                                                      |
| ------------------- | ------------------------------------------------------------ |
| Exact matching      | Remove identical sentences                                   |
| Normalized matching | Identify equivalent text after normalization                 |
| Semantic matching   | Identify near-duplicates expressing nearly identical content |

For semantic deduplication, you can experiment with multilingual sentence embeddings.

However, be careful: two sentences that express the same intent are not necessarily duplicates. You want linguistic diversity, not identical wording.

For example, different ways of asking for a definition should remain in the dataset.

## **5.4 Semantic validation**

Check whether:

- The sentence expresses the intended label.
- The linguistic variation is correctly assigned.
- The text preserves the original meaning.
- The sentence sounds natural.
- The sentence is not ambiguous.

Use an independent reviewer model for machine-assisted checks.

But do not use LLM agreement as proof of correctness.

A human review process is essential for Burmese linguistic quality.

## **5.5 Human verification**

Create a simple review spreadsheet or annotation interface.

Each reviewer should evaluate:

| Field                 | Possible values                 |
| --------------------- | ------------------------------- |
| Naturalness           | Natural / Unnatural             |
| Intent correctness    | Correct / Incorrect / Ambiguous |
| Variation correctness | Correct / Incorrect             |
| Meaning preservation  | Preserved / Changed             |
| Final decision        | Accept / Reject / Revise        |

For the initial dataset:

- Review every example if possible.
- Have a second reviewer independently assess a subset.
- Measure inter-annotator agreement.
- Resolve disagreements using documented rules.

You can use Cohen's kappa for two annotators on categorical decisions.

If you cannot find a second reviewer, disclose that limitation rather than pretending you have independent agreement.

## **5.6 Quality control dashboard**

Generate a report after every validation run.

For example:

**Example quality report**

Illustrative report format, not actual results.

# **2,400**

Generated candidates

# **2,100**

Accepted candidates

# **150**

Rejected candidates

# **150**

Pending review

**Validation categories**

- Schema validity
- Unicode validity
- Duplicate detection
- Label consistency
- Linguistic naturalness
- Semantic consistency

Do not publish this kind of report with invented or estimated quality statistics. Generate it from actual validation results.

# **Part 6. Dataset splitting and leakage prevention**

This is a critical part of your research methodology.

You need to prevent the same underlying sentence or semantic scenario from appearing across different splits.

## **6.1 Proposed split**

For the synthetic training and development data:

| Split      | Percentage | Target |
| ---------- | ---------- | ------ |
| Training   | 70%        | 1,680  |
| Validation | 15%        | 360    |
| Test       | 15%        | 360    |
| Total      | 100%       | 2,400  |

However, these numbers apply only to the initial candidate dataset before quality filtering.

## **6.2 Group-based splitting**

All linguistic variants generated from the same original scenario must remain in the same split.

Example:

```plaintext
scenario-001

├── Standard Burmese
├── Conversational Burmese
├── Code-switched
└── Informal Burmese
```

All four belong to one group.

If `scenario-001` belongs to training, all four variants belong to training.

Never put one variant into training and another into testing.

Use `GroupShuffleSplit` or `GroupKFold` from scikit-learn.

## **6.3 Build an independent human test set**

This is a separate and important component.

I recommend collecting approximately 400–600 human-written Burmese examples for evaluation.

These must be:

- Written independently of the synthetic generation pipeline.
- Created without copying synthetic examples.
- Reviewed by Burmese speakers.
- Balanced across intent categories.
- Annotated with linguistic variation.
- Kept separate from synthetic training data.

Ideally, use two annotation passes and adjudicate disagreements.

This gives you two evaluation settings:

**Evaluation A: Synthetic held-out test**

Tests generalization to unseen generated scenarios.

**Evaluation B: Human-written test**

Tests generalization to independently produced Burmese language.

The second evaluation is much more important for establishing practical usefulness.

If the independent human test set is not ready, do not claim real-world robustness improvements.

# **Part 7. Model benchmarking and experiments**

Now you can start the actual NLP experiments.

Your objective is not to develop a new language model.

Your objective is to investigate how different models behave under Burmese linguistic variation.

## **7.1 Select baseline models**

Start with three model families.

[XLM-RoBERTa - a Hugging Face Space by docs-demos](https://images.openai.com/static-rsc-4/ofKwrBFLbudJoBNMn9BU1HzmNW-9vJD9s4pm4XShZDEEwWFtPWVhIfToGmkkby9Xku88BcqrizDvUtGOgp7Ty2vWXfabp6Da5R9Hju0WP-teU04iiJ-tvj7OqY3apWA2gONt5jRRplhmshCM5AfCKuo3cdpFnFh7xldKg5gU6ZM?purpose=inline)

**XLM-RoBERTa**

[Model on Hugging Face](https://huggingface.co/FacebookAI/xlm-roberta-base?utm_source=chatgpt.com)

Primary baseline for multilingual sequence classification.

[BERT by Google DeepMind — Models, Pricing & API | LLM Reference](https://images.openai.com/static-rsc-4/qJBvsWpacbl6rdIoh7KekgUigD52iF0u4BGaab8idVLWld6Y3YQ7sDWcagf3ReEaO6VpwcxmdJ9XVmMSOx-ib3GGdXYeX0T9WKBkh6QXjLQeMygNaWxW1uwNiuz6S5W1ROozileijuxirVq43uMWe7bJUd90yvqO9GOynBXRZhY?purpose=inline)

**mBERT**

[Model on Hugging Face](https://huggingface.co/google-bert/bert-base-multilingual-cased?utm_source=chatgpt.com)

Useful comparison against another established multilingual encoder.

[Yatian Pang](https://images.openai.com/static-rsc-4/fjRwpS9EkbyertvWvwd_nwQpq_DUJRioUc1wHveDlpOnhvZ5DgIdYokEotZ3l7Yet04MQPZrKW-vwOW-UwjJY9ZDTiTpqnS6xswJeY_DIwnCe5blkFHlEVqMJkphToFhIB3nUmjSuQxAFQoB_-2dhCnRvpX2zRergkNajdcOrC0?purpose=inline)

**Qwen**

[Model collection](https://huggingface.co/Qwen?utm_source=chatgpt.com)

Choose a suitable instruction-tuned model for zero-shot or few-shot classification.

Check each model's tokenizer support, license, hardware requirements and model card before choosing the exact checkpoint.

## **7.2 Experiment A: Zero-shot baseline**

Before training anything, evaluate the pretrained models.

Give each model an utterance and ask it to classify the intent.

For encoder models, you can use an appropriate zero-shot classification setup or a simple classification head with a separately documented training protocol. Do not confuse a fine-tuned baseline with a true zero-shot result.

For an instruction-tuned model, provide the eight possible labels and request a structured prediction.

Measure performance across all four linguistic variations.

## **7.3 Experiment B: Synthetic-data fine-tuning**

Fine-tune XLM-RoBERTa and mBERT using your synthetic training data.

Compare:

| Experiment | Training data                            |
| ---------- | ---------------------------------------- |
| E1         | Existing model without fine-tuning       |
| E2         | Synthetic standard Burmese only          |
| E3         | Synthetic examples across all variations |
| E4         | Standard Burmese + code-switching        |
| E5         | Standard Burmese + all variations        |

Use the same training and evaluation protocol wherever possible.

## **7.4 Experiment C: Robustness analysis**

Calculate macro F1 separately for each variation.

Your results table should look like this:

| Model              | Standard | Conversational | Code-switching | Informal |
| ------------------ | -------- | -------------- | -------------- | -------- |
| Baseline           | —        | —              | —              | —        |
| Synthetic standard | —        | —              | —              | —        |
| Synthetic mixed    | —        | —              | —              | —        |

Do not fill these cells until you have actual experimental results.

## **7.5 Experiment D: Cross-variation generalization**

This is an especially interesting experiment.

Train on standard Burmese only.

Test separately on:

- Conversational Burmese.
- Code-switched Burmese.
- Informal Burmese.

Then train on mixed variations and repeat.

This will help you understand whether exposure to linguistic diversity during training improves generalization.

## **7.6 Experiment E: Human-set generalization**

Finally, evaluate all models on your independently written human test set.

This is where you test whether the improvements transfer beyond the synthetic data distribution.

### **Metrics to implement**

```python
from sklearn.metrics import (
    accuracy_score,
    precision_recall_fscore_support,
    classification_report,
)

def evaluate_predictions(y_true, y_pred):
    precision, recall, f1, _ = (
        precision_recall_fscore_support(
            y_true,
            y_pred,
            average="macro",
            zero_division=0,
        )
    )

    return {
        "accuracy": accuracy_score(y_true, y_pred),
        "macro_precision": precision,
        "macro_recall": recall,
        "macro_f1": f1,
        "classification_report": classification_report(
            y_true,
            y_pred,
            zero_division=0,
        ),
    }
```

Also implement:

- Per-class precision and recall.
- Per-variation macro F1.
- Confusion matrices.
- Semantic-group consistency.
- Confidence intervals.
- Multiple random seeds for fine-tuning.

Use paired bootstrap confidence intervals or another appropriate statistical method when comparing model performance.

Don't claim an improvement just because one run produced a higher score.

# **Part 8. Publish on Hugging Face**

Once your data has passed quality assurance and your documentation is ready, publish it.

## **8.1 Create your Hugging Face account**

[Habitat-GS: A High-Fidelity Navigation Simulator with Dynamic Gaussian Splatting](https://images.openai.com/static-rsc-4/VWIZ7E_UMS4IBW-nE4IbCceMyY68qm4DqujY8zHNyzSTqHN1UHdqUgr-5QQhxfYvu53rKwdL8BGPyFSFmwwckxnWYjCtKpt8ujKHLmR05fGPMvXvJVY345UlW6AqLqxw7K2b4AFn6-sXkn5hVxs3zf7SXB_aKo_E1g78oQkJpx4?purpose=inline)

**Hugging Face**

[Create an account](https://huggingface.co/join?utm_source=chatgpt.com)

Create a dataset repository with a name such as:

```plaintext
your-username/burmese-nlp-robust
```

Choose public visibility when you are ready.

## **8.2 Prepare the final dataset**

Recommended files:

```plaintext
burmese-nlp-robust/
│
├── README.md
│
├── data/
│   ├── train.parquet
│   ├── validation.parquet
│   └── test.parquet
│
├── metadata/
│   ├── labels.json
│   ├── domains.json
│   └── generation_metadata.json
│
├── evaluation/
│   ├── results.json
│   └── model_comparison.csv
│
└── LICENSE
```

Keep the independently human-written evaluation set in a separately controlled repository or release if necessary. Do not expose a private evaluation set prematurely.

## **8.3 Upload using Python**

Install the Hub client:

```bash
pip install huggingface_hub datasets
```

Authenticate:

```bash
hf auth login
```

Load and push your dataset:

```python
from datasets import load_dataset

dataset = load_dataset(
    "parquet",
    data_files={
        "train": "data/train.parquet",
        "validation": "data/validation.parquet",
        "test": "data/test.parquet",
    },
)

dataset.push_to_hub(
    "YOUR_USERNAME/burmese-nlp-robust",
    private=True,
)
```

Start with a private repository while validating the release. Publish it publicly after the final checks.

## **8.4 Write a proper dataset card**

Your `README.md` should explain:

1. Dataset description.
2. Research motivation.
3. Intended use.
4. Dataset structure.
5. Label definitions.
6. Linguistic variation categories.
7. Synthetic generation methodology.
8. Human verification methodology.
9. Data splitting methodology.
10. Evaluation results.
11. Known limitations.
12. Ethical considerations.
13. License.
14. Citation information.

Do not claim that your synthetic dataset represents all Myanmar speakers or regional Burmese varieties. That requires actual representative data and appropriate sampling.

# **Part 9. Write the research paper**

I strongly recommend preparing the research paper alongside implementation rather than waiting until everything is finished.

You will forget methodological decisions if you leave all the writing until the end.

## **9.1 Proposed paper structure**

Working title:

_Evaluating Linguistic Robustness in Burmese NLP: A Synthetic Benchmark for Code-Switching and Orthographic Variation._

Use this structure:

| Section                 | What to write                                             |
| ----------------------- | --------------------------------------------------------- |
| Abstract                | Problem, approach, results and contribution               |
| 1. Introduction         | Why Burmese NLP robustness matters                        |
| 2. Related Work         | Existing Burmese NLP and multilingual robustness research |
| 3. Dataset Construction | Generation, schemas and annotation                        |
| 4. Methodology          | Models, training and experiments                          |
| 5. Results              | Quantitative evaluation                                   |
| 6. Discussion           | Interpretation of findings                                |
| 7. Limitations          | Synthetic data limitations and biases                     |
| 8. Conclusion           | Findings and future research                              |

## **9.2 What should your contribution be?**

I would target three contributions:

1. A documented synthetic Burmese linguistic-variation benchmark.
2. An empirical comparison of multilingual NLP models across different Burmese writing styles.
3. An investigation into whether synthetic variation-aware training improves generalization to independently written Burmese text.

Do not promise these as established contributions until the experiments confirm them.

## **9.3 Where could you publish?**

Potential venues to investigate:

- [ACL Anthology](https://aclanthology.org/?utm_source=chatgpt.com) for NLP research.
- [arXiv](https://arxiv.org/?utm_source=chatgpt.com) for a preprint.
- [Hugging Face Papers](https://huggingface.co/papers?utm_source=chatgpt.com) for research visibility.

You could also explore workshops focused on low-resource languages and multilingual NLP.

Check submission deadlines, formatting requirements and review criteria before selecting a venue.

# **Part 10. Complete implementation schedule**

Here is the execution schedule I would actually follow.

I recommend an eight-week plan rather than rushing through six weeks. The additional time is useful for literature review, human validation and experimental reproducibility.

# **8-week execution roadmap**

Estimated workload: approximately 8–12 hours per week.

1. **Week 1 — Research foundation**

   Tasks:
   - Review 15 relevant papers or dataset publications.
   - Investigate existing Burmese NLP datasets.
   - Identify research gaps.
   - Finalize research questions.
   - Write research_gap.md.

   Deliverables:
   - Literature review.
   - Research specification.
   - Initial project proposal.

2. **Week 2 — Dataset design**

   Tasks:
   - Finalize eight intent categories.
   - Define four linguistic variations.
   - Define six domains.
   - Write annotation guidelines.
   - Finalize dataset schema.
   - Design generation prompts.

   Deliverables:
   - Dataset specification.
   - Label taxonomy.
   - Prompt library.

3. **Week 3 — Generation engine**

   Tasks:
   - Implement model provider abstraction.
   - Generate canonical examples.
   - Generate linguistic variants.
   - Store generation metadata.
   - Implement batch processing.

   Deliverables:
   - Working synthetic generation pipeline.
   - First 200–300 candidate examples.

4. **Week 4 — Dataset production**

   Tasks:
   - Generate the full candidate dataset.
   - Check class balance.
   - Check domain diversity.
   - Implement exact and semantic deduplication.
   - Implement Unicode validation.

   Deliverables:
   - Candidate dataset.
   - Data quality report.

5. **Week 5 — Human validation**

   Tasks:
   - Recruit or identify a Burmese-language reviewer.
   - Review generated sentences.
   - Correct incorrect labels.
   - Remove unnatural examples.
   - Create independent human-written examples.

   Deliverables:
   - Validated synthetic dataset.
   - Annotation records.
   - Independent evaluation set.

6. **Week 6 — Baseline experiments**

   Tasks:
   - Evaluate XLM-RoBERTa.
   - Evaluate mBERT.
   - Evaluate an instruction-tuned model.
   - Calculate per-variation metrics.
   - Analyze confusion matrices.

   Deliverables:
   - Baseline benchmark results.
   - Reproducible evaluation scripts.

7. **Week 7 — Fine-tuning and analysis**

   Tasks:
   - Fine-tune baseline encoder models.
   - Compare different training-data configurations.
   - Conduct cross-variation experiments.
   - Evaluate on human-written data.
   - Calculate confidence intervals.

   Deliverables:
   - Experimental results.
   - Error analysis.
   - Research findings.

8. **Week 8 — Publication**

   Tasks:
   - Finalize dataset card.
   - Publish Hugging Face dataset.
   - Publish GitHub source code.
   - Write research report.
   - Prepare reproducibility documentation.

   Deliverables:
   - Public dataset.
   - Open-source repository.
   - Research paper draft.

# **Part 11. Your project management checklist**

Use this as your master execution checklist.

**Master project checklist**

0/31 completed

Check items as you complete them. Your progress is maintained in this conversation's interactive view.

**Research**

Review existing Burmese NLP datasets

Review 15 relevant academic papers

Identify and document the research gap

Finalize research questions

**Design**

Define eight intent categories

Define linguistic variation taxonomy

Define six subject domains

Write annotation guidelines

Finalize dataset schema

**Engineering**

Create GitHub repository

Set up Python environment

Implement generation pipeline

Implement batch generation

Save generation metadata

**Validation**

Implement Pydantic schema validation

Implement Unicode checks

Implement deduplication

Implement semantic validation

Complete human quality review

Create independent human test set

**Experiments**

Implement grouped dataset splitting

Run multilingual model baselines

Fine-tune XLM-RoBERTa

Fine-tune mBERT

Run cross-variation experiments

Evaluate human-written test set

Calculate confidence intervals

**Publication**

Prepare Hugging Face dataset card

Publish dataset

Publish GitHub implementation

Write research paper

Reset checklist

# **Part 12. What I want you to do first: the first three days**

Do not start by installing every library or generating thousands of examples.

Start with the research foundation.

## **Day 1 — Understand the existing landscape**

Your tasks:

1. Create your GitHub repository.
2. Read the existing Burmese NLP datasets.
3. Find five academic papers about Burmese NLP.
4. Find five papers about synthetic data generation.
5. Find five papers about multilingual robustness.
6. Create `research/literature_review.md`.

**End-of-day deliverable:** A preliminary literature review with 15 relevant references or dataset publications.

## **Day 2 — Finalize the research problem**

Your tasks:

1. Examine the existing dataset limitations.
2. Identify which linguistic variations are insufficiently covered.
3. Finalize the research questions.
4. Define your eight intent classes.
5. Define your four variation categories.
6. Write your annotation guidelines.

**End-of-day deliverable:** `research/research_gap.md` and `research/methodology.md`.

## **Day 3 — Build a small proof of concept**

Your tasks:

1. Set up Python.
2. Implement the dataset schema.
3. Choose your first generation model.
4. Generate 50 canonical Burmese examples.
5. Generate linguistic variants.
6. Run schema validation.
7. Manually inspect the results.

**End-of-day deliverable:** A small dataset with approximately 200 candidate examples, including their semantic relationships.

Do not scale up until the proof of concept passes quality review.

# **My final recommendations**

There are five mistakes I specifically want you to avoid.

| Mistake                                            | What you should do instead             |
| -------------------------------------------------- | -------------------------------------- |
| Generating thousands of examples immediately       | Validate a small sample first          |
| Depending entirely on LLM-generated Burmese        | Include independent human verification |
| Using the same model for generation and evaluation | Use independent evaluation methods     |
| Randomly splitting linguistic variants             | Split by semantic scenario             |
| Publishing without experiments                     | Include reproducible benchmark results |

One additional point: you do not need to train a Burmese LLM as part of this project. That would substantially increase the scope without answering your current research questions.

Your initial research should be about data quality, linguistic variation and model robustness.

## **Three resources I would prioritize**

[Datasets · Hugging Face](https://images.openai.com/static-rsc-4/NZ2DMP3QVbI1nCJNPWkQFxp2lW4a4iaFs19Fn2QFphesHFEbQ6FOxXXa05EpzqR_Xuz4jj2RMADOoqDP9o1p7_HhCiVqREC024I8vBIdK_J7smyBtHv15tPisxEnNRXvCz0dQACugAAZvXp_4j5E-AkEcK7EYnMW66ghs5Bhv5I?purpose=inline)

**Hugging Face Datasets**

[Documentation](https://huggingface.co/docs/datasets/?utm_source=chatgpt.com)

For dataset construction, loading and publication.

[ACL Anthology (@aclanthology) on X](https://images.openai.com/static-rsc-4/ihYopqpKJ9t4u0LD2N2FtBZJ9yKxNOivqYJ83OSn_MwVpIBT2tjVNba6WZ82UwSFR_9eEF6OfBYPU7-svWMtkK_7OjBtLtfqh-BvQNsEBjNU2Noxk58lpB-CSkzzMECcmyHjjVHfvTAaWUtbg8MpIHdB2hlAdvpCxEKlJa5b1oU?purpose=inline)

**ACL Anthology**

[Research papers](https://aclanthology.org/?utm_source=chatgpt.com)

For establishing your research methodology and contribution.

[Hugging Face Transformers APIs | Niklas Heidloff](https://images.openai.com/static-rsc-4/oUnrNNi67RxEakscg0_ueUwlic5sQeijEzrzAAjVHzISxTYjSvvZBNjIshlpE-f5ycwpNSEun00pDOxtAniv5k4fQk-VPG_g7VQk3yZyIoso6mLkkbbFKFmmztDnq5jKEjtfnCe1U7N6lhR3iCGDuWaaziSfkjsMOTWTzwCLO1w?purpose=inline)

**Hugging Face Transformers**

[Documentation](https://huggingface.co/docs/transformers/?utm_source=chatgpt.com)

For model evaluation and fine-tuning.

**My expectation for your first milestone:** Within the first week, you should have a documented research gap, a finalized research question, an initial taxonomy and a dataset specification. Not 10,000 generated sentences.

That foundation determines whether this becomes a meaningful Myanmar NLP research contribution or simply another synthetic dataset on Hugging Face.
