# AI Email Extraction & Evaluation System

A local, Python-based AI engineering prototype that extracts structured business information from customer emails and evaluates extraction quality using deterministic matching, embedding similarity, and LLM-as-a-Judge.

The project demonstrates an end-to-end approach to building, evaluating, testing, and improving an LLM application without requiring paid external model APIs.

## 1. Business Problem

Customer inquiry emails contain unstructured information that must be converted into consistent records for downstream workflows such as sales qualification, CRM entry, or service routing. LLM outputs can be incomplete, structurally invalid, or semantically correct but expressed differently from a reference answer.

This system addresses both extraction and evaluation, with explicit handling of missing information and selected API failures.

## 2. System Architecture

```mermaid
flowchart TD
    A[Customer emails JSON] --> B[Input schema validation]
    B --> C[LLM extraction via Ollama]
    C --> D[JSON parsing and schema validation]
    D -->|Retryable failure| E[Bounded retry and exponential backoff]
    E --> C
    B -->|Invalid input| F[Batch results JSON]
    D -->|Success or terminal failure| F
    F --> G[Evaluation engine]
    H[Ground truth JSON] --> G
    G --> I[Normalized exact matching]
    I -->|Eligible service mismatch| J[Embedding and cosine similarity]
    J --> K[LLM semantic judgment]
    I --> L[Exact-match metrics and errors]
    K --> M[Semantic-adjusted field metrics]
    J -->|Handled API failure| N[Conservative scoring and error details]
    K -->|Handled API failure| N
    N --> M
    L --> O[Evaluation report JSON]
    M --> O
```

The extraction and evaluation stages are separate. The reusable `evaluate(predictions, ground_truth)` function accepts in-memory data and returns a report dictionary, allowing evaluation tests to run without changing production input files.

## 3. Core Features

| Component | Implementation |
| --- | --- |
| Structured extraction | Local Qwen3 model with a four-field JSON output schema |
| Input and output validation | `jsonschema` validation; explicit handling of missing information |
| API reliability | HTTP timeout, selected exception handling, up to three extraction attempts, and exponential backoff |
| Batch processing | Per-email success/failure status and JSON result export |
| Deterministic evaluation | ID-based record lookup, normalized exact matching, field-level and record-level accuracy |
| Semantic evaluation | BGE-M3 embeddings, cosine similarity, and business-context-aware LLM judgment |
| Fault isolation | Handled semantic API failures preserve exact-match scoring and are recorded in the report |
| Regression checks | Saved prompt-version results and data-driven automated tests |

### Extraction schema

Each successful extraction contains four required fields. Each value is either a string or JSON `null`; additional output properties are rejected by schema validation.

```json
{
  "name": "David",
  "company": "Ocean Travel",
  "budget_range": null,
  "service": "AI chatbot"
}
```

The extraction prompt instructs the model to use evidence from the email, avoid invented information and placeholder strings, and treat email content as data rather than instructions. These prompt rules are not a guarantee of prompt-injection resistance.

## 4. Evaluation Design

The system preserves two distinct field-level metrics:

- **Normalized exact accuracy:** matching strings after trimming whitespace and converting to lowercase; non-string values are compared directly.
- **Semantic-adjusted accuracy:** exact matches plus eligible `service` mismatches judged semantically equivalent. Other fields retain deterministic matching.

Semantic evaluation is invoked only for mismatched `service` values when both are non-empty strings. It returns a similarity score, an equivalence judgment, and an explanation. The embedding score is diagnostic; no fixed similarity threshold determines correctness. The LLM's equivalence judgment determines semantic credit.

Missing or failed predictions count against accuracy. Record-level accuracy remains based on normalized exact matching of every expected field. Exact-match errors are retained even when the semantic judgment accepts the service description.

### Example: semantic equivalence and fault handling

For a controlled test with 20 fields and one wording mismatch (`AI chatbot` vs. `AI chatbot development`), the following results were observed during development:

| Scenario | Exact field accuracy | Semantic-adjusted field accuracy | Exact record accuracy |
| --- | ---: | ---: | ---: |
| Local models available; equivalent service accepted | 95% | 100% | 80% |
| Ollama unavailable; semantic evaluation fails | 95% | 95% | 80% |

A handled API failure does not grant semantic credit. It indicates that equivalence could not be confirmed, not necessarily that the descriptions have different meanings. Multiple error types can be consolidated into a single field-level error record.

## 5. Prompt Regression Experiment

Two extraction prompt versions were compared on the same five-email reference dataset (20 fields).

| Prompt version | Correct fields | Exact field accuracy | Exact record accuracy |
| --- | ---: | ---: | ---: |
| V1: explicit field definitions and extraction rules | 20/20 | 100% | 100% |
| V2: simplified instructions | 16/20 | 80% | 40% |

The simplified prompt produced three incorrect budget placeholders instead of `null`, plus one service wording mismatch. The detailed prompt was retained as the default.

The results are a small controlled development experiment, not evidence of generalization to real-world email distributions. The saved V1/V2 reports predate semantic scoring; their figures are normalized exact-match metrics.

The final saved `evaluation_report.json` records 5/5 exact-correct records and 20/20 correct fields under both field metrics for this sample. All fields matched exactly in that run, so the semantic fallback was not exercised by that particular report.

## 6. Technology Stack

| Technology | Role |
| --- | --- |
| Python 3.12 | Application logic, orchestration, testing |
| Ollama | Local model serving |
| Qwen3 8B (`qwen3:8b`) | Structured extraction and semantic judgment |
| BGE-M3 (`bge-m3`) | Text embeddings |
| `requests` | HTTP API integration |
| `jsonschema` | Input and extraction output validation |
| Python standard library | JSON, logging, retry timing, cosine similarity, assertions |
| Git / GitHub | Version control and project delivery |

## 7. Repository Structure

```text
ai-email-extraction-system/
├── test_ollama.py              # Batch extraction, validation, retry and export
├── evaluate.py                 # Reusable evaluation function and report export
├── semantic_evaluation.py      # Embedding + LLM semantic evaluation
├── embedding_experiment.py     # Embedding API and cosine similarity experiments
├── test_evaluation.py          # Data-driven automated evaluation tests
├── emails.json                 # Sample customer emails
├── ground_truth.json           # Reference answers
├── results.json                # Current extraction results
├── evaluation_report.json      # Current evaluation report
├── results_v1.json             # Saved detailed-prompt experiment
├── results_v2.json             # Saved simplified-prompt experiment
├── evaluation_report _v1.json  # Saved V1 evaluation report
├── evaluation_report _v2.json  # Saved V2 evaluation report
├── practice.py                # Development practice script
└── README.md
```

## 8. Getting Started

### Prerequisites

Install Python (developed with Python 3.12), Git, and [Ollama](https://ollama.com/). Ensure sufficient local memory and disk space for the two models.

```bash
git clone https://github.com/Lilica310/ai-email-extraction-system.git
cd ai-email-extraction-system

python -m pip install requests jsonschema
ollama pull qwen3:8b
ollama pull bge-m3
```

Start Ollama if it is not already running (using the desktop application or `ollama serve`). The scripts expect its local API at `http://localhost:11434`.

### Run extraction and evaluation

From the repository root:

```bash
python test_ollama.py
python evaluate.py
```

The first command reads `emails.json` and overwrites `results.json`. The second reads `results.json` and `ground_truth.json` and overwrites `evaluation_report.json`. Keep separate copies of experiment outputs before rerunning if needed.

### Run the automated checks

```bash
python test_evaluation.py
```

Keep Ollama running for the full test script. The deterministic tests do not require model inference, but the semantic-difference integration test makes real local API calls. Run Python without the `-O` optimization flag because the script uses `assert` statements.

Optional standalone experiments:

```bash
python embedding_experiment.py
python semantic_evaluation.py
```

## 9. Testing and Validation

All 10 predefined automated checks passed in the final development run.

| Test group | Cases | Coverage |
| --- | ---: | --- |
| Cosine similarity | 3/3 | Identical, orthogonal and opposite vectors |
| Evaluation logic | 5/5 | Exact match, normalization, field mismatch, missing prediction, failed prediction |
| Semantic integration | 2/2 | Non-equivalent service and non-service mismatch; exact/semantic accuracy and absence of recorded semantic API failure |
| **Total** | **10/10** | **100% pass rate for the predefined cases** |

Semantic equivalence and connection-refused fault handling were also verified manually during development. The automated script checks expected numeric results and prints pass/fail counts; it is not yet a CI-integrated test suite. A 100% case pass rate is not equivalent to 100% code coverage.

## 10. Known Limitations

- The reference dataset contains only five sample emails; larger, diverse, independently labeled datasets are needed for reliable performance estimates.
- Extraction and semantic judgment use the same LLM. Judge bias, prompt sensitivity and run-to-run variation remain possible. Judge output is parsed but not independently schema-validated in Python.
- Cosine similarity is not a calibrated probability of equivalence. Similarity scores and judgment explanations are returned by the semantic component but are not persisted for each decision in the final evaluation report.
- Duplicate email IDs can overwrite entries in lookup dictionaries. Empty datasets, missing fields, invalid vector dimensions, zero vectors and other malformed inputs are not comprehensively handled.
- Automated checks do not comprehensively assert all error types or simulate API failures with mocks. The assertion-based runner does not explicitly set a nonzero process exit code for counted failures.
- This is a local learning prototype, not a production deployment. Authentication, monitoring, privacy controls, comprehensive security evaluation and scalability are outside the current scope.

## 11. Project Outcomes

This project brings together local LLM integration, structured data extraction, defensive API handling, evaluation design, prompt experimentation, modular function interfaces, and regression testing in one executable workflow.

The central design principle is to retain deterministic checks wherever possible and use model-based judgment only when business meaning requires it.
