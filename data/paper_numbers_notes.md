# Paper numbers: notes

- Paper: Laban, Hayashi, Zhou, Neville, "LLMs Get Lost In Multi-Turn Conversation". Sources checked (all give the same Table 1 numbers for the two models):
  1. the project's ICLR 2026 PDF, `docs/original-paper/13781_LLMs_Get_Lost_In_Multi_T.pdf` (Table 1 on page 7);
  2. the latest arXiv PDF (arXiv:2505.06120), `data/raw/paper/laban2025_lost_in_conversation.pdf`, downloaded 2026-11-29 (Table 1 on page 8);
  3. the arXiv v1 HTML page, read as tables (`data/raw/paper/arxiv_html_tables.json`, `arxiv_html_text.txt`).
- Values are percentages (0 to 100) of **average performance (P)** on the **Math** task, from Table 1. The caption lists the six tasks in this order: Code, Database, Actions, Data-to-text, Math, Summary, so Math is the fifth value in each setting block (Full, Concat, Sharded).
- Cross-checks: (a) the three setting blocks line up, because the "Overall" columns equal the mean over tasks of Concat/Full and Sharded/Full (Llama 91.7 and 62.5, table 91.6 and 62.5; Phi-4, mean over its 5 tasks, 99.0 and 61.7). This proves the blocks, **not** which cell inside a block is Math; that rests on the caption order and on the values looking right (Math scores are high, Data-to-text low, Summary lowest). (b) Opus 5.5 (medium effort) read the tables independently on 2026-11-29 and confirmed all six values. Its first review used only the v1 HTML, which is why the PDFs were checked afterwards.
- Not in the tables, only drawn in figures: Aptitude (A90) and Unreliability (U) per task. They are not in the CSV. If we want them, they must be read from the figures.
- Runs per setting in the paper: N = 10 simulations per instruction, model and setting. Temperature 1 for the main simulations. 103 sharded Math instructions from GSM8K. The paper's simulator, checker and answer extractor: GPT-4o-mini (ours: Qwen3.8-27B), so exact agreement is not expected.
- Paper gap, Sharded vs Full (Math): Llama-3.1-8B 63.9 to 37.4 (26.5 points); Phi-4 89.2 to 52.5 (36.7 points). The Phase 3 gate (SHARDED at least 10 points below FULL for both models) applies to our own runs.
- Extracted by Claude (Sonnet 5.5) in the Mac session on 2026-11-29; reviewed by Opus 5.5 (medium); a human second check is still welcome before the final report.
