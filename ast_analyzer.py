import ast


def analyze_python_code(code_snippet):
    """
    Reads Python code structurally (no AI involved) and returns
    a dictionary of facts about it: functions, loops, conditionals,
    and whether any function is recursive.
    """
    try:
        tree = ast.parse(code_snippet)
    except SyntaxError:
        return {"error": "Could not parse code (invalid Python syntax)."}

    functions = []
    loop_count = 0
    if_count = 0

    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            param_count = len(node.args.args)
            is_recursive = function_calls_itself(node)
            functions.append({
                "name": node.name,
                "param_count": param_count,
                "is_recursive": is_recursive
            })
        elif isinstance(node, (ast.For, ast.While)):
            loop_count += 1
        elif isinstance(node, ast.If):
            if_count += 1

    max_nesting = get_max_loop_nesting(tree)
    has_recursion = any(fn["is_recursive"] for fn in functions)
    complexity_estimate = estimate_complexity(max_nesting, has_recursion)

    return {
        "functions": functions,
        "loop_count": loop_count,
        "if_count": if_count,
        "max_loop_nesting": max_nesting,
        "complexity_estimate": complexity_estimate
    }

def get_max_loop_nesting(tree):
    """
    Finds the deepest level of nested loops in the code.
    0 = no loops, 1 = single loop, 2 = nested loop, etc.
    """
    def depth_at(node, current_depth):
        max_depth = current_depth
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.For, ast.While)):
                child_depth = depth_at(child, current_depth + 1)
            else:
                child_depth = depth_at(child, current_depth)
            max_depth = max(max_depth, child_depth)
        return max_depth

    return depth_at(tree, 0)


def estimate_complexity(loop_nesting, has_recursion):
    """
    Very rough Big-O heuristic based on structure alone.
    This is an estimate, not a guarantee.
    """
    if has_recursion and loop_nesting == 0:
        return "O(n) or worse (recursive, exact bound depends on recursion pattern)"
    if loop_nesting == 0:
        return "O(1) — constant time (no loops detected)"
    if loop_nesting == 1:
        return "O(n) — linear time (single loop)"
    if loop_nesting == 2:
        return "O(n^2) — quadratic time (nested loops, depth 2)"
    return f"O(n^{loop_nesting}) — polynomial time (loop nesting depth {loop_nesting})"

def function_calls_itself(function_node):
    """
    Checks whether a function's own name appears as a function call
    anywhere inside its own body. This is our recursion detector.
    """
    function_name = function_node.name

    for node in ast.walk(function_node):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            if node.func.id == function_name:
                return True
    return False


def format_facts_for_prompt(facts):
    """
    Turns our facts dictionary into a short, readable text block
    we can hand to the AI as 'ground truth'.
    """
    if "error" in facts:
        return f"(Structural analysis unavailable: {facts['error']})"

    lines = []
    for fn in facts["functions"]:
        recursive_note = " (recursive)" if fn["is_recursive"] else ""
        lines.append(f"- Function '{fn['name']}' takes {fn['param_count']} parameter(s){recursive_note}")

    lines.append(f"- Loop count: {facts['loop_count']}")
    lines.append(f"- If-statement count: {facts['if_count']}")
    lines.append(f"- Estimated time complexity (heuristic, AST-based): {facts['complexity_estimate']}")
    return "\n".join(lines)


# Quick self-test when running this file directly
if __name__ == "__main__":
    test_code = """
def factorial(n):
    if n == 0:
        return 1
    return n * factorial(n - 1)
"""
    facts = analyze_python_code(test_code)
    print(facts)
    print()
    print(format_facts_for_prompt(facts))