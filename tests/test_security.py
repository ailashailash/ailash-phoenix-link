import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from backend.file_manager import safe_path

def test_path_traversal_rejected():
    try: safe_path('../../etc/passwd')
    except ValueError: return
    assert False, 'path traversal must be rejected'

def test_storage_root_allowed():
    assert safe_path('').exists()
