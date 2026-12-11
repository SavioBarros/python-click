"""Valida contagens estáticas da amostra contra a versão local do código."""
import ast
import csv
from pathlib import Path

root = Path('.')
path = root / 'analise/etapa-5-qualitativa/amostra-qualitativa.csv'
with path.open(encoding='utf-8-sig', newline='') as f:
    rows = list(csv.DictReader(f, delimiter=';'))
for row in rows:
    module, name = row['funcao'].split('::')
    tree = ast.parse((root / module).read_text(encoding='utf-8'))
    fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name)
    count = sum(isinstance(n, ast.Assert) for n in ast.walk(fn))
    raises = sum(isinstance(n, ast.Call) and ast.unparse(n.func) == 'pytest.raises' for n in ast.walk(fn))
    assert count == int(row['asserts']), row['funcao']
    assert raises == int(row['pytest_raises']), row['funcao']
    assert fn.lineno == int(row['linha']), row['funcao']
print('Funções:', len(rows))
for col in ('casos', 'aprovados', 'ignorados', 'asserts', 'pytest_raises'):
    print(col, sum(int(row[col]) for row in rows))
