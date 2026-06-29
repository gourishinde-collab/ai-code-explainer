import os
import difflib
from dotenv import load_dotenv
from google import genai
from ast_analyzer import analyze_python_code, format_facts_for_prompt

# Load our secret key
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

def looks_like_python(code_snippet):
    """A simple heuristic: does this look more like Python or JavaScript?"""
    python_hints = ["def ", "import ", "print(", "elif ", ":\n"]
    js_hints = ["function ", "const ", "let ", "console.log", "=>"]

    python_score = sum(hint in code_snippet for hint in python_hints)
    js_score = sum(hint in code_snippet for hint in js_hints)

    return python_score >= js_score


def build_prompt(code_snippet, structural_facts=None):
    """Builds the instructions we send to the AI, wrapped around the user's code."""

    facts_section = ""
    if structural_facts:
        facts_section = f"""
Verified structural facts about this code (extracted mechanically, guaranteed accurate):
{structural_facts}

Use these facts to ground your explanation. If your understanding of the code's
behavior conflicts with these facts, trust the facts above.
"""

    prompt = f"""You are a precise code explanation assistant.

Explain what the following code does in plain English, in 2 to 4 sentences.

Rules you must follow:
- Only describe behavior that is actually present in the code below.
- Do not assume inputs, libraries, or behavior that isn't shown.
- Do not guess at the programmer's intent beyond what the code literally does.
- Avoid jargon where possible; write for someone with basic programming knowledge.
{facts_section}
Code:
{code_snippet}
"""
    return prompt


def explain_code(code_snippet):
    """Sends the code to Gemini and returns the explanation text, using AST facts when possible."""

    structural_facts = None

    if looks_like_python(code_snippet):
        facts = analyze_python_code(code_snippet)
        if "error" not in facts:
            structural_facts = format_facts_for_prompt(facts)
            print("Detected language: Python")
            print("Structural facts found:")
            print(structural_facts)
            print()
        else:
            print("Detected language: Python (but couldn't parse — possibly invalid syntax)")
    else:
        print("Detected language: JavaScript (or non-Python) — skipping AST analysis")

    prompt = build_prompt(code_snippet, structural_facts)
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )
    return response.text

def suggest_optimization(code_snippet):
    """Asks the AI for an optimized version of the code. Advisory only — not auto-applied."""
    prompt = f"""You will be given a code snippet. Rewrite it to be more efficient or more
idiomatic, if there is a genuine improvement to make. If the code is already optimal
or near-optimal, return it unchanged.

Respond with ONLY the rewritten code itself. No explanation, no markdown formatting,
no triple backticks — just the raw code.

Code:
{code_snippet}
"""
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )
    return response.text.strip()


def show_diff(original_code, optimized_code):
    """Prints a readable diff between the original and AI-suggested optimized code."""
    original_lines = original_code.splitlines()
    optimized_lines = optimized_code.splitlines()

    diff = difflib.unified_diff(
        original_lines,
        optimized_lines,
        fromfile="original",
        tofile="ai_optimized",
        lineterm=""
    )

    diff_text = "\n".join(diff)

    if not diff_text.strip():
        print("(No changes suggested — AI considers this already optimal.)")
    else:
        print(diff_text)

def main():
    print("=== AI Code Explainer ===")
    print("Paste a Python or JavaScript snippet below.")
    print("When done pasting, type END on its own line and press Enter.")
    print("Type EXIT instead of code to quit.\n")

    while True:
        print("-" * 40)
        lines = []
        first_line = input("Paste code (or EXIT): ")

        if first_line.strip().upper() == "EXIT":
            print("Goodbye!")
            break

        lines.append(first_line)

        while True:
            line = input()
            if line.strip().upper() == "END":
                break
            lines.append(line)

        code_snippet = "\n".join(lines)

        print("\nThinking...\n")
        explanation = explain_code(code_snippet)
        print("Explanation:")
        print(explanation)
        print()

        print("Checking for possible optimization...\n")
        optimized = suggest_optimization(code_snippet)
        print("Diff (original vs AI-suggested optimization):")
        show_diff(code_snippet, optimized)
        print()


if __name__ == "__main__":
    main()