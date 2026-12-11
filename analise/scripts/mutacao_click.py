"""Experimento de mutação dirigido a get_app_dir (Click 8.2.1)."""
import ast
import csv
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

MUTANTS = [
    ('M01', 'Inverter plataforma Windows', 'if WIN:', 'if not WIN:'),
    ('M02', 'Inverter escolha roaming', 'if roaming else', 'if not roaming else'),
    ('M03', 'Inverter fallback Windows', 'if folder is None:', 'if folder is not None:'),
    ('M04', 'Inverter force_posix', 'if force_posix:', 'if not force_posix:'),
    ('M05', 'Remover ponto do diretório POSIX', '~/.{_posixify(app_name)}', '~/{_posixify(app_name)}'),
    ('M06', 'Inverter detecção macOS', 'sys.platform == "darwin"', 'sys.platform != "darwin"'),
    ('M07', 'Ignorar XDG_CONFIG_HOME', '"XDG_CONFIG_HOME"', '"XDG_CONFIG_HOME_MUTANT"'),
    ('M08', 'Alterar diretório padrão Linux', '"~/.config"', '"~/.wrong-config"'),
]


def main():
    root = Path.cwd()
    output = root / 'analise/bonus-mutacao'
    output.mkdir(parents=True, exist_ok=True)
    if not (root / 'tests/test_app_dir.py').is_file():
        raise SystemExit('Execute na raiz do Click com os nove testes adicionados.')
    if not (root / 'docs/conf.py').is_file():
        raise SystemExit('Arquivo docs/conf.py ausente: execute na raiz do repositorio completo do Click.')
    with tempfile.TemporaryDirectory(prefix='click-mutation-') as folder:
        work = Path(folder)
        for name in ('src', 'tests', 'docs'):
            shutil.copytree(root / name, work / name, ignore=shutil.ignore_patterns('__pycache__', '*.pyc', '.pytest_cache'))
        shutil.copy2(root / 'pyproject.toml', work)
        if not (work / 'docs/conf.py').is_file():
            raise RuntimeError('Copia temporaria incompleta: docs/conf.py ausente.')
        if (root / 'conftest.py').exists():
            shutil.copy2(root / 'conftest.py', work)
        target = work / 'src/click/utils.py'
        original = target.read_text(encoding='utf-8')
        node = next(n for n in ast.parse(original).body if isinstance(n, ast.FunctionDef) and n.name == 'get_app_dir')
        lines = original.splitlines(keepends=True)
        start, end = node.lineno - 1, node.end_lineno
        body = ''.join(lines[start:end])
        env = dict(os.environ, PYTHONPATH=str(work / 'src'), PYTHONDONTWRITEBYTECODE='1')
        env.pop('PYTEST_ADDOPTS', None)
        env.pop('COVERAGE_PROCESS_START', None)
        imported = subprocess.check_output([sys.executable, '-B', '-c', 'import click.utils; print(click.utils.__file__)'], cwd=work, env=env, text=True).strip()
        if Path(imported).resolve() != target.resolve():
            raise RuntimeError(f'Importação fora da cópia: {imported}')

        def run(label, before):
            cmd = [sys.executable, '-B', '-m', 'pytest', '-q', '--tb=short']
            if before:
                cmd += ['--ignore=tests/test_app_dir.py']
            try:
                p = subprocess.run(cmd, cwd=work, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=120)
                log = p.stdout.decode('utf-8', errors='replace')
                code = p.returncode
                status = {0: 'sobrevivente', 1: 'morto'}.get(code, 'erro')
            except subprocess.TimeoutExpired as exc:
                log = (exc.stdout or b'').decode('utf-8', errors='replace')
                code, status = None, 'timeout'
            (output / f'{label}.txt').write_text(f'Comando: {cmd!r}\nCodigo de saida: {code}\n{log}', encoding='utf-8')
            display = ('aprovada' if code == 0 else 'falhou') if label.startswith('baseline-') else status
            print(f'{label}: {display} (exit={code})', flush=True)
            return status

        for label, before in [('baseline-antes', True), ('baseline-depois', False)]:
            if run(label, before) != 'sobrevivente':
                raise SystemExit('Baseline com falha: consulte o log antes de medir mutantes.')
        rows = []
        for mid, desc, old, new in MUTANTS:
            if body.count(old) != 1:
                raise RuntimeError(f'{mid}: trecho ausente ou ambíguo')
            mutated = ''.join(lines[:start]) + body.replace(old, new, 1) + ''.join(lines[end:])
            compile(mutated, str(target), 'exec')
            target.write_text(mutated, encoding='utf-8')
            try:
                a = run(mid + '-antes', True)
                b = run(mid + '-depois', False)
                rows.append((mid, desc, old, new, a, b))
            finally:
                target.write_text(original, encoding='utf-8')
        with (output / 'mutantes.csv').open('w', encoding='utf-8-sig', newline='') as f:
            w = csv.writer(f, delimiter=';')
            w.writerow(['id', 'descricao', 'original', 'mutacao', 'antes', 'depois'])
            w.writerows(rows)
        summary = []
        for col, label in [(4, 'Antes'), (5, 'Depois')]:
            killed = sum(r[col] == 'morto' for r in rows)
            survived = sum(r[col] == 'sobrevivente' for r in rows)
            other = len(rows) - killed - survived
            score = f'{100*killed/(killed+survived):.2f}%' if killed+survived else 'N/A'
            summary.append(f'{label}: mortos={killed}; sobreviventes={survived}; erros/timeout={other}; score observado={score}')
        report = '\n'.join(summary) + '\nMutantes dirigidos; equivalência semântica não verificada automaticamente. Revisar logs e baselines.\n'
        (output / 'resumo-mutacao.txt').write_text(report, encoding='utf-8')
        print(report)


if __name__ == '__main__':
    main()
