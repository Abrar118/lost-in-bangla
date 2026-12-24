# Papers to cite, by what they support

Checked on 23 December 2026: title and authors from arXiv or the ACL Anthology page. We have read abstracts only. Read each paper in full before citing a number from it. The proposal already cites 21 items (`docs/proposal/proposal.tex`); those are not repeated here, except where marked.

## 1. Models get lost over several messages
| Paper | Where | Why we need it |
| --- | --- | --- |
| Laban et al., LLMs Get Lost in Multi-Turn Conversation | ICLR 2026 (already cited) | our base: settings, tasks, simulator |
| Li et al., What If LLMs Ate Their Words: Causal History Effects in Multi-Turn Interaction, arXiv 2609.05882 | WSDM 2027 | replaces the model's own earlier replies with neutral text; closest to our RECAP question about the earlier chat |
| Tack, Laban et al., LLMs Get Lost in Evolving User Intent, arXiv 2607.20734 | preprint | follow-up from the original group |
| Khalid et al., ERGO, arXiv 2510.14077 | preprint | a fix that resets the chat |
| Chen et al., Breaking Contextual Inertia, arXiv 2603.04783 | preprint | models fail to take in new facts |
| Kruthof, Constraint Adherence in Multi-Turn LLM Ideation (DriftBench), arXiv 2604.28031 | NeurIPS 2026 datasets track | models can repeat a rule and still break it; compare with our dropped calls |
| Liu et al., Intent Mismatch, arXiv 2602.07338 | preprint (already cited) | a rival explanation we must discuss |

## 2. Several messages and other languages (closest rivals)
| Paper | Where | Why we need it |
| --- | --- | --- |
| Handa and Azad, Lost in Conversation or Lost in Translation?, arXiv 2609.36700 | preprint | same question for search-based answers; say how we differ |
| Pintor et al., Filipino underspecified multi-turn conversations | PCSC 2026 (already cited) | closest design in another language |
| He et al., Multi-IF, arXiv 2410.15553 | preprint (already cited) | several turns and 8 languages, no Bangla |

## 3. Function calls in other languages (our main result)
| Paper | Where | Why we need it |
| --- | --- | --- |
| Luo et al., Lost in Execution: On the Multilingual Robustness of Tool Calling, arXiv 2601.05366 | ACL 2026 | **must cite.** Also starts from BFCL. Finds that models leave values in the user's language; we see that rarely (3 to 5% of wrong-content cases) and find dropped calls instead |
| MASSIVE-Agents: Multilingual Function-Calling in 52 Languages, 2025.findings-emnlp.1099 | Findings of EMNLP 2025 | function calls across many languages, one message only |
| Kubrak et al., Arabic Prompts with English Tools, arXiv 2601.05101 | workshop | same set-up as ours: local language, English tools |
| Zhang et al., International Tool Calling, arXiv 2603.05515 | preprint | wider multilingual tool data |

## 4. Bangla: math, code, databases and Bangla models
| Paper | Where | Why we need it |
| --- | --- | --- |
| BanglaMATH, 2025.mathnlp-main.10 | MathNLP 2025 | Bangla math is harder for models than English |
| Paul et al., GSM-Plus-BN, arXiv 2607.13248 | preprint | Bangla math under small changes |
| Reveal-Bangla, 2025.banglalp-1.3 | BLP 2025 | step-by-step reasoning in Bangla and English |
| Joy and Shatabda, BnMMLU, arXiv 2505.18951 | preprint | **supports our model choice**: compares Bangla-specific and general models |
| Raihan and Zampieri, TigerLLM, 2025.acl-short.69 | ACL 2025 | the strongest Bangla-specific model |
| Nahin et al., TituLLMs, arXiv 2502.11187 | check venue | why we do not test it (1B and 3B only) |
| Dihan et al., BanglaForge, arXiv 2512.19122; Asib et al., Retriv, arXiv 2511.07382 | BLP 2025 shared task | code from Bangla instructions; supports the code task |
| Dawar et al., IndicDBBench, arXiv 2604.13686 | preprint | database questions in Bengali; supports the database task |

## 5. Banglish and other languages in English letters
| Paper | Where | Why we need it |
| --- | --- | --- |
| Jawad et al., 5-Dialects-BN, arXiv 2609.09964 | EMNLP 2026 | what English letters do to Bangla models |
| Kabir et al., BanglaShield, arXiv 2610.24288 | preprint | scores drop on romanized Bangla |
| Polas, Decision Models on Bengali, arXiv 2612.11745 | preprint | rule-made romanization differs from how people really type; a limit of our Banglish |
| Script Gap, arXiv 2512.10780 | preprint | romanized messages score lower in Indian languages |
| RomanSetu, 2024.acl-long.833 | ACL 2024 | the opposite view: English letters can help |

## 6. Token cost
| Paper | Where | Why we need it |
| --- | --- | --- |
| Petrov et al., Language Model Tokenizers Introduce Unfairness Between Languages, arXiv 2305.15425 | NeurIPS 2023 | the standard source for our token cost analysis |
| Ahia et al., Do All Languages Cost the Same?, arXiv 2305.13707 | check venue | same, for paid APIs |
