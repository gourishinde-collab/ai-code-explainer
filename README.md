\# AI-Powered Code Explainer



A command-line tool that takes a Python or JavaScript code snippet and returns a plain-English explanation, grounded in mechanically-verified structural facts rather than relying purely on the AI's own reading of the code.



\## How to run it



1\. Clone this repo

2\. Create a virtual environment: `python -m venv venv`

3\. Activate it: `venv\\Scripts\\activate` (Windows) or `source venv/bin/activate` (Mac/Linux)

4\. Install dependencies: `pip install -r requirements.txt`

5\. Create a `.env` file in the project root with: `GEMINI\_API\_KEY=your\_key\_here`

6\. Run: `python explainer.py`

7\. Paste a code snippet, type `END` on its own line, and press Enter. Type `EXIT` to quit.



\## Architecture



The tool has two independent halves that meet in the prompt:



1\. \*\*Structural analysis (`ast\_analyzer.py`)\*\* — uses Python's built-in `ast` module to deterministically extract facts about the code: function names and parameter counts, loop count and nesting depth, conditional count, and whether any function calls itself (recursion).

2\. \*\*AI explanation (`explainer.py`)\*\* — builds a prompt that includes both the raw code AND the structural facts as "verified ground truth," then asks Gemini 2.5 Flash to explain the code in plain English, explicitly instructed to defer to the structural facts if its own reading conflicts with them.



This split exists because of one core design principle: \*\*don't ask the AI to do anything a deterministic tool can already do reliably.\*\* Recursion detection, loop counting, and parameter counts don't need an AI's judgment — they're mechanically checkable. Reserving the AI for the part that genuinely needs language understanding (explaining intent and behavior in plain English) narrows its job to where it's actually useful, and reduces the surface area where it can hallucinate.



Python's `ast` module only parses Python, so JavaScript snippets skip structural analysis and go straight to AI-only explanation. This is a known, stated scope limitation rather than a hidden gap.



\## AI tool selection



I used \*\*Google's Gemini API (gemini-2.5-flash)\*\*. Reasoning:

\- The assignment allows any public LLM, and the major providers (OpenAI, Claude, Gemini) are largely interchangeable for a task like plain-English code explanation — none has a unique advantage here.

\- Gemini's free tier requires no credit card and has generous-enough limits for development and demo use, which removed a setup barrier without compromising output quality.

\- Swapping providers later would only require changing the API call inside `explain\_code()` and `suggest\_optimization()` — the rest of the architecture (AST analysis, prompt construction, diffing) is provider-agnostic.



\## How hallucination is handled



This was treated as a design constraint, not an afterthought:



1\. \*\*Ground facts come from code, not from the model.\*\* Recursion, parameter counts, loop counts, and loop nesting depth are computed via AST traversal — deterministic and 100% accurate by construction, since they're reading Python's own parsed representation of the code.

2\. \*\*The model is told to defer to those facts\*\* if its own reading disagrees, via an explicit instruction in the prompt.

3\. \*\*The two are shown side by side\*\* in the terminal output (structural facts, then explanation) so a human reviewer can visually spot disagreement — the tool doesn't hide its reasoning behind a single confident-sounding paragraph.

4\. \*\*Complexity estimates are explicitly labeled as heuristics\*\*, not guarantees. True time-complexity analysis is undecidable for arbitrary code (a consequence of the Halting Problem), so the tool estimates from loop nesting depth and presence of recursion, and says so plainly (e.g. "O(n) or worse" for recursion, rather than asserting a false-precision answer).

5\. \*\*The "optimized code" suggestion is advisory only.\*\* It is never auto-applied; it's shown as a diff against the original so a human can audit exactly what changed and judge correctness themselves, rather than trusting an unverified rewrite.



\### Known limitations (stated honestly rather than hidden)

\- The AST-based recursion/complexity checks only run on Python; JavaScript falls back to AI-only analysis.

\- Complexity estimation is structural and heuristic — it does not account for, e.g., the actual growth rate of recursive calls (linear vs. exponential recursion looks identical structurally without deeper analysis).

\- The "optimized" code suggestion is not verified for correctness/equivalence against the original — it's a suggestion for human review, not a guaranteed-safe transformation.



\## Bonus features implemented

\- \*\*Time/space complexity estimation\*\* — heuristic, AST-derived (loop nesting + recursion detection), shown alongside the AI's own complexity reasoning for cross-checking.

\- \*\*Diff view\*\* — shows a unified diff (same format as Git) between the original code and the AI's suggested optimization, so changes are auditable at a glance.



\## Files

\- `explainer.py` — main program: CLI loop, prompt construction, AI calls, diff display

\- `ast\_analyzer.py` — structural analysis: AST parsing, recursion detection, complexity heuristic

\- `requirements.txt` — Python dependencies

\- `.env` (not committed) — holds the Gemini API key

