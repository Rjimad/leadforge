#!/usr/bin/env python3
"""Project audit script for LeadForge AI."""

import os
import ast
from collections import defaultdict

def analyze_file(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    lines = len(content.splitlines())
    try:
        tree = ast.parse(content)
    except SyntaxError:
        return lines, 0, 0, 0
    
    classes = sum(1 for node in ast.walk(tree) if isinstance(node, ast.ClassDef))
    functions = sum(1 for node in ast.walk(tree) if isinstance(node, ast.FunctionDef) or isinstance(node, ast.AsyncFunctionDef))
    imports = sum(1 for node in ast.walk(tree) if isinstance(node, ast.Import) or isinstance(node, ast.ImportFrom))
    return lines, classes, functions, imports

# Collect all Python files
py_files = []
for root, dirs, files in os.walk('.'):
    dirs[:] = [d for d in dirs if not d.startswith('.') and d not in ['__pycache__', 'output', 'test_output', '.cache', '.pytest_cache']]
    for file in files:
        if file.endswith('.py'):
            py_files.append(os.path.join(root, file))

# Analyze each file
file_data = []
for filepath in py_files:
    lines, classes, functions, imports = analyze_file(filepath)
    file_data.append({
        'path': filepath.replace('.\\', '').replace('./', ''),
        'lines': lines,
        'classes': classes,
        'functions': functions,
        'imports': imports,
    })

# Sort by lines
file_data.sort(key=lambda x: x['lines'], reverse=True)

print("=" * 80)
print("TOP 30 FILES BY LINE COUNT")
print("=" * 80)
for i, fd in enumerate(file_data[:30], 1):
    print(f"{i:2}. {fd['lines']:5d} lines | {fd['classes']:2d} classes | {fd['functions']:3d} functions | {fd['path']}")

# Module summary
print("\n" + "=" * 80)
print("MODULE SUMMARY")
print("=" * 80)

modules = defaultdict(lambda: {'files': 0, 'lines': 0, 'classes': 0, 'functions': 0})
for fd in file_data:
    parts = fd['path'].split(os.sep)
    if len(parts) >= 2:
        module = parts[0] + '/' + parts[1] if parts[0] == 'tests' else parts[0]
    else:
        module = parts[0]
    modules[module]['files'] += 1
    modules[module]['lines'] += fd['lines']
    modules[module]['classes'] += fd['classes']
    modules[module]['functions'] += fd['functions']

for module, data in sorted(modules.items(), key=lambda x: x[1]['lines'], reverse=True):
    print(f"{module:35s} | {data['files']:3d} files | {data['lines']:6d} lines | {data['classes']:3d} classes | {data['functions']:4d} functions")

# Total stats
total_lines = sum(fd['lines'] for fd in file_data)
total_files = len(file_data)
total_classes = sum(fd['classes'] for fd in file_data)
total_functions = sum(fd['functions'] for fd in file_data)

# Test files
test_files = [fd for fd in file_data if fd['path'].startswith('tests/')]
test_lines = sum(fd['lines'] for fd in test_files)

print("\n" + "=" * 80)
print("TOTAL PROJECT STATS")
print("=" * 80)
print(f"Total files:     {total_files}")
print(f"Total lines:     {total_lines}")
print(f"Total classes:   {total_classes}")
print(f"Total functions: {total_functions}")
print(f"\nTest files:      {len(test_files)}")
print(f"Test lines:      {test_lines}")
print(f"Test coverage:   {test_lines/total_lines*100:.1f}% of codebase")

# Largest files detail
print("\n" + "=" * 80)
print("LARGEST FILES DETAIL")
print("=" * 80)
for fd in file_data[:10]:
    print(f"\n{fd['path']} ({fd['lines']} lines)")
    print(f"  Classes: {fd['classes']}, Functions: {fd['functions']}, Imports: {fd['imports']}")
