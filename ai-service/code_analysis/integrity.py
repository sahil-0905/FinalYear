
import ast
from typing import Any, Dict, List


# Potentially risky functions
DANGEROUS_FUNCTIONS = {
    "eval",
    "exec",
    "compile",
    "__import__"
}

# Potentially risky modules
RISKY_MODULES = {
    "subprocess",
    "ctypes"
}

# Potentially risky system operations
RISKY_CALLS = {
    "system",
    "popen",
    "remove",
    "rmdir"
}


def check_code_integrity(code: str) -> Dict[str, Any]:

    issues: List[Dict[str, Any]] = []

    # Check empty code
    if not isinstance(code, str) or not code.strip():
        return {
            "status": "failed",
            "total_issues": 1,
            "issues": [{
                "type": "Empty Code",
                "message": "No code provided for integrity checking.",
                "line": None
            }]
        }

    # Parse Python code
    try:
        tree = ast.parse(code)

    except SyntaxError as error:
        return {
            "status": "failed",
            "total_issues": 1,
            "issues": [{
                "type": "Syntax Error",
                "message": error.msg,
                "line": error.lineno
            }]
        }

    # Analyze code structure
    for node in ast.walk(tree):

        # Check dangerous function calls
        if isinstance(node, ast.Call):

            if isinstance(node.func, ast.Name):
                function_name = node.func.id

                if function_name in DANGEROUS_FUNCTIONS:
                    issues.append({
                        "type": "Dynamic Code Execution",
                        "message": f"Potentially risky function '{function_name}' detected.",
                        "line": node.lineno
                    })

            # Check module function calls
            elif isinstance(node.func, ast.Attribute):
                function_name = node.func.attr

                if function_name in RISKY_CALLS:
                    issues.append({
                        "type": "Risky System Operation",
                        "message": f"Potentially risky operation '{function_name}' detected.",
                        "line": node.lineno
                    })

        # Check risky imports
        elif isinstance(node, (ast.Import, ast.ImportFrom)):

            if isinstance(node, ast.Import):
                modules = [alias.name.split(".")[0] for alias in node.names]
            else:
                modules = [(node.module or "").split(".")[0]]

            for module in modules:
                if module in RISKY_MODULES:
                    issues.append({
                        "type": "Risky Module Import",
                        "message": f"Potentially risky module '{module}' imported.",
                        "line": node.lineno
                    })

    return {
        "status": "success",
        "total_issues": len(issues),
        "issues": issues
    }
