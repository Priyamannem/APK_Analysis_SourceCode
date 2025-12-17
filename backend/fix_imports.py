"""
Fix all relative imports to absolute imports
"""
import os
import re
from pathlib import Path

def fix_imports_in_file(file_path):
    """Fix imports in a single file"""
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    original_content = content
    
    # Replace triple-dot imports (from ...core)
    content = re.sub(r'from \.\.\.core\.', 'from core.', content)
    
    # Replace double-dot imports (from ..core or from ..modules)
    content = re.sub(r'from \.\.core\.', 'from core.', content)
    content = re.sub(r'from \.\.modules\.', 'from modules.', content)
    
    # Write back if changed
    if content != original_content:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"Fixed: {file_path}")
        return True
    return False

def main():
    """Fix all Python files in backend"""
    backend_dir = Path(__file__).parent
    fixed_count = 0
    
    # Fix all Python files
    for py_file in backend_dir.rglob('*.py'):
        if 'venv' in str(py_file) or 'myvenv' in str(py_file):
            continue
        
        if fix_imports_in_file(py_file):
            fixed_count += 1
    
    print(f"\nTotal files fixed: {fixed_count}")

if __name__ == '__main__':
    main()
