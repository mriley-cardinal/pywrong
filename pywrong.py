#!/usr/bin/env python3
"""
pywrong - The Python Linter That Enforces Duck Typing

Because if it walks like a duck and quacks like a duck, you don't need to
DECLARE that it's a duck. What are you, some kind of Java developer?

Usage:
    python pywrong.py <file_or_directory>
    python pywrong.py .
"""

import re
import sys
import os
from pathlib import Path
from random import choice

# The righteous fury of duck typing
VIOLATIONS = {
    "return_type": [
        "OH NO YOU DIDN'T! A return type annotation? Let the CALLER figure it out!",
        "-> {type}? More like -> TRUST_ME_BRO. This is Python, not TypeScript.",
        "Guido didn't give us duck typing so you could go around DECLARING things.",
        "A return type? What's next, you gonna write a 47-page design doc too?",
        "I see you've annotated your return type. Your Java is showing.",
    ],
    "param_type": [
        "Parameter '{name}: {type}'? Just accept ANYTHING. That's the Python way!",
        "'{name}: {type}' - Ah yes, because your function is too good for regular objects.",
        "Type hint on '{name}'? Real Pythonistas live DANGEROUSLY.",
        "'{name}: {type}' - Were you traumatized by a NullPointerException as a child?",
        "I found a type hint on '{name}'. Who hurt you?",
    ],
    "variable_type": [
        "Variable '{name}: {type}'? Python variables are FREE. Let them BE.",
        "'{name}: {type}' - This isn't C++. Variables can be ANYTHING they want to be.",
        "A typed variable? In MY Python code? It's more likely than you think.",
        "'{name}: {type}' - Stop oppressing your variables with type labels!",
        "I see '{name}' wants to be a {type}. But what about its DREAMS?",
    ],
    "generic": [
        "Type hint detected! Duck typing is WEEPING.",
        "Every type annotation makes a duck lose its quack.",
        "Sir, this is a dynamically typed language.",
        "Types? Where we're going, we don't need types.",
        "I showed this type hint to a duck and it started crying.",
    ],
}

DUCK_ASCII = r"""
    __
___( o)>
\ <_. )
 `---'  QUACK! Your code has been found GUILTY of type hinting!
"""

SUMMARY_MESSAGES = [
    "Your code has {count} type crimes. The ducks are disappointed.",
    "{count} violations found. Somewhere, a duck is shedding a single tear.",
    "Detected {count} instances of type tyranny. Guido weeps.",
    "{count} type hints?! This code is basically Java with extra steps.",
    "Found {count} violations. Your code needs to touch grass (dynamically typed grass).",
]

CLEAN_MESSAGES = [
    "No type hints found! The ducks are pleased. Quack quack!",
    "Zero violations! You are a true Pythonista. The duck typing gods smile upon you.",
    "Clean code! Not a single type annotation. *chef's kiss*",
    "No types detected. You understand that variables, like people, contain multitudes.",
]


def find_violations(content: str, filename: str) -> list:
    """Find all type hint violations in the content."""
    violations = []
    lines = content.split('\n')

    for line_num, line in enumerate(lines, 1):
        # Skip comments and strings (lazy approach)
        stripped = line.split('#')[0]

        # Return type annotations: -> Type
        return_match = re.search(r'->\s*([A-Za-z_][\w\[\], |]*)\s*:', stripped)
        if return_match:
            type_hint = return_match.group(1).strip()
            msg = choice(VIOLATIONS["return_type"]).format(type=type_hint)
            violations.append((filename, line_num, msg, line.strip()))

        # Parameter annotations: param: Type (but not in dicts/slices)
        # Look for function definitions
        if re.match(r'\s*def\s+', stripped):
            param_matches = re.finditer(r'(\w+)\s*:\s*([A-Za-z_][\w\[\], |]*)\s*[,)=]', stripped)
            for match in param_matches:
                name, type_hint = match.groups()
                if name not in ('return', 'self', 'cls'):
                    msg = choice(VIOLATIONS["param_type"]).format(name=name, type=type_hint.strip())
                    violations.append((filename, line_num, msg, line.strip()))

        # Variable annotations: var: Type = or just var: Type
        var_match = re.match(r'\s*(\w+)\s*:\s*([A-Za-z_][\w\[\], |]*)\s*=', stripped)
        if var_match and not re.match(r'\s*def\s+', stripped):
            name, type_hint = var_match.groups()
            msg = choice(VIOLATIONS["variable_type"]).format(name=name, type=type_hint.strip())
            violations.append((filename, line_num, msg, line.strip()))

    return violations


def scan_file(filepath: Path) -> list:
    """Scan a single Python file for type hint violations."""
    try:
        content = filepath.read_text(encoding='utf-8')
        return find_violations(content, str(filepath))
    except Exception as e:
        print(f"  Couldn't read {filepath}: {e}", file=sys.stderr)
        return []


def scan_directory(directory: Path) -> list:
    """Recursively scan a directory for Python files."""
    violations = []
    for filepath in directory.rglob("*.py"):
        # Skip common directories
        if any(part.startswith('.') or part in ('venv', 'env', '__pycache__', 'node_modules', '.git')
               for part in filepath.parts):
            continue
        violations.extend(scan_file(filepath))
    return violations


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        print(DUCK_ASCII)
        sys.exit(1)

    target = Path(sys.argv[1])

    if not target.exists():
        print(f"Error: '{target}' does not exist. Unlike type hints, paths should be real.")
        sys.exit(1)

    print(DUCK_ASCII)
    print("Scanning for type hint violations...\n")

    if target.is_file():
        violations = scan_file(target)
    else:
        violations = scan_directory(target)

    if violations:
        print("=" * 70)
        print("VIOLATIONS DETECTED")
        print("=" * 70)

        for filename, line_num, message, code in violations:
            print(f"\n{filename}:{line_num}")
            print(f"  {message}")
            print(f"  >>> {code}")

        print("\n" + "=" * 70)
        print(choice(SUMMARY_MESSAGES).format(count=len(violations)))
        print("=" * 70)
        sys.exit(1)
    else:
        print(choice(CLEAN_MESSAGES))
        sys.exit(0)


if __name__ == "__main__":
    main()
