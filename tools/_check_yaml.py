import sys
from pathlib import Path
sys.path.insert(0, str(Path(r"D:\projects\Barok\barok\source\brava")))
from src.subject_generator.subject_library import _load_subject_pair_from_yaml
p = _load_subject_pair_from_yaml(Path(r"D:\projects\Barok\barok\source\brava\output\test_compat\freude_C_42_00.yaml"))
print("Loaded OK")
print(f"subject_degrees={p.subject_degrees}")
print(f"skeleton={p.skeleton}")
print(f"bar_length={p.bar_length}")
