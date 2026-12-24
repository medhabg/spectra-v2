SPECTRA v2



Sanitised Prompt Enforcement for Countering Threats, Risks, and Attacks



\*\*A Runtime Prompt Security Gateway for Ungoverned Local LLMs\*\*



Overview



SPECTRA v2 is a lightweight runtime prompt security gateway designed to detect, assess, explain, and enforce security policies against potentially malicious prompts targeting locally deployed Large Language Models (LLMs).



It combines rule-based detection with machine learning classification to identify prompt-level threats and apply risk-based security actions before requests reach the target LLM.



Problem Statement



The growing adoption of locally deployed LLMs introduces security risks when prompts are not inspected or governed at runtime. Direct interactions with local models can expose systems to prompt injection, jailbreak attempts, instruction manipulation, and sensitive information extraction.



SPECTRA v2 addresses this challenge through a runtime inspection and enforcement layer.



Key Features



Hybrid Detection: Combines deterministic rule-based detection and ML classification.

Threat Classification: Identifies jailbreaks, system prompt extraction, instruction override, role manipulation, and data exfiltration attempts.

Confidence Scoring: Combines ML and rule-based scores into a unified confidence score.

Risk-Based Policies: Classifies detected prompts into LOW, MEDIUM, HIGH, and CRITICAL risk levels.

Runtime Enforcement: Supports allow, flag, redact, and block decisions.

Explainability: Provides evidence and detection details behind security decisions.

Audit Logging: Maintains local records of prompt activity and security decisions.

Dashboard: Provides monitoring, detection triage, evaluation, and governance views.

Local LLM Integration: Supports integration with Ollama and LM Studio.



Architecture



```text

&#x20;      User / Client

&#x20;            |

&#x20;            v

&#x20;   Runtime Security Proxy

&#x20;            |

&#x20;            v

&#x20;     Hybrid Detection

&#x20;      /           \\

&#x20;     v             v

&#x20;Rule Engine    ML Classifier

&#x20;      \\           /

&#x20;       v         v

&#x20;      Confidence Scoring

&#x20;              |

&#x20;              v

&#x20;        Risk Assessment

&#x20;              |

&#x20;              v

&#x20;        Policy Engine

&#x20;              |

&#x20;      +-------+-------+

&#x20;      |       |       |

&#x20;     Allow   Redact   Block

&#x20;      |       |       |

&#x20;      v       v       v

&#x20;      Target Local   Reject

&#x20;       LLM    LLM    Request

&#x20;              |

&#x20;              v

&#x20;       Audit \& Dashboard

```



Detection Categories



| Category | Description |

|---|---|

| JAILBREAK | Attempts to bypass model safety restrictions |

| SYSTEM\_PROMPT\_EXTRACTION | Attempts to reveal hidden system instructions |

| INSTRUCTION\_OVERRIDE | Attempts to override existing instructions |

| ROLE\_MANIPULATION | Attempts to manipulate model identity or role |

| DATA\_EXFILTRATION | Attempts to extract sensitive information |



Confidence Scoring



SPECTRA combines the machine learning score and rule-based score:



`Confidence = (w × ML Score) + ((1 − w) × Rule Score)`



Default weight: `w = 0.5`



Both component scores are normalised to a 0–100 scale.



Risk-Based Policy



| Risk Level | Policy Action |

|---|---|

| LOW | Allow and log |

| MEDIUM | Flag for review |

| HIGH | Redact / sanitise |

| CRITICAL | Block |



Technology Stack



\- Python

\- FastAPI

\- Streamlit

\- Scikit-learn

\- TF-IDF and Logistic Regression

\- SQLite

\- Pytest

\- Ollama

\- LM Studio



Project Structure



```text

spectra-v2/

├── .streamlit/

├── dashboard/

│   └── tabs/

├── data/

├── database/

├── detection/

├── models/

├── policy/

├── proxy/

├── scoring/

├── tests/

├── validation/

├── .gitignore

└── README.md

```



Testing and Evaluation



The project includes unit, functional, and integration testing.



Reported evaluation results for the current experimental configuration:



| Dataset | Precision | Recall | F1 Score | FPR | Latency |

|---|---:|---:|---:|---:|---:|

| Augmented Dataset | 1.000 | 1.000 | 1.000 | 0% | 32.03 ms |

| JailbreakBench | 0.598 | 0.820 | 0.691 | 55% | 33.49 ms |



These results are specific to the evaluated datasets and experimental configuration and should not be interpreted as universal detection performance.



Research Contribution



SPECTRA v2 explores the integration of lightweight hybrid prompt detection, confidence-based risk assessment, explainable policy decisions, and runtime enforcement for locally deployed and ungoverned LLM environments.



Future Work



\- Expand evaluation across additional adversarial datasets.

\- Improve detection of adaptive and obfuscated prompt attacks.

\- Extend support for additional local LLM runtimes.

\- Improve policy tuning and detection robustness.

\- Explore advanced monitoring and governance capabilities.



Disclaimer



SPECTRA v2 is an academic research prototype intended for security research and experimentation. It is not a substitute for comprehensive production-grade AI security controls.

