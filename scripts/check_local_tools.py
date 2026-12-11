"""Synthetic retrieval and Apple GPU checks; no personal notes or model downloads."""
from pathlib import Path
import mlx.core as mx
from retrieve_notes import search
root=Path(__file__).resolve().parents[1]
files=list((root/'tooling/fixtures').glob('*.md'))
for query,expected in [('keyboard contrast','design.md'),('deployment migrations rollback','engineering.md'),('weekly priorities overdue','planning.md')]:
    found=search(files,query)
    assert found and found[0]['source']==expected,(query,found)
    print('PASS retrieval:',expected)
x=mx.array([1.,2.,3.]);value=mx.sum(x*x);mx.eval(value)
assert value.item()==14
assert mx.metal.is_available(),'Apple GPU unavailable'
print('PASS MLX computation on Apple Silicon')
