# Etapa 6 — Testabilidade de `open_url()`

Click 8.2.1, `src/click/_termui_impl.py:663`: CC = 19; 0/52 linhas e 0/24 desvios cobertos no baseline da função. O módulo tem C0 48,37% e C1 38,89%. A função combina detecção de plataforma, montagem de argumentos e efeitos externos, dificultando o isolamento. SRP e DIP fundamentam a proposta de extração de lógica e injeção do executor.

## Antes (trecho original do ramo Windows)

```python
elif WIN:
    if locate:
        url = _unquote_file(url)
        args = ["explorer", f"/select,{url}"]
    else:
        args = ["start"]
        if wait:
            args.append("/WAIT")
        args.append("")
        args.append(url)
    try:
        return subprocess.call(args)
    except OSError:
        # Command not found
        return 127
```

## Depois (proposta documental, não aplicada)

```python
def _build_windows_args(url, wait, locate, unquote_file):
    if locate:
        return ["explorer", f"/select,{unquote_file(url)}"]
    return ["start"] + (["/WAIT"] if wait else []) + ["", url]


def _open_windows_url(url, wait, locate, unquote_file, executor):
    args = _build_windows_args(url, wait, locate, unquote_file)
    try:
        return executor(args)
    except OSError:
        return 127
```

No ramo original, delegar mantendo a função `_unquote_file` existente:

```python
elif WIN:
    return _open_windows_url(
        url, wait, locate, _unquote_file, subprocess.call
    )
```

## Esboço de testes

```python
from unittest.mock import Mock


def test_build_windows_args():
    assert _build_windows_args("https://example.com", True, False, lambda u: u) == [
        "start", "/WAIT", "", "https://example.com"
    ]


def test_open_windows_url():
    executor = Mock(return_value=0)
    assert _open_windows_url("https://example.com", False, False, lambda u: u, executor) == 0
    executor.assert_called_once_with(["start", "", "https://example.com"])


def test_open_windows_url_error():
    def executor(args):
        raise OSError("Command not found")
    assert _open_windows_url("https://example.com", False, False, lambda u: u, executor) == 127
```

O Mock verifica interação; o executor que lança OSError é um Stub de exceção. Esses esboços pressupõem os helpers propostos. A refatoração é parcial e não foi implementada nem validada pela suíte; não há CC posterior medida. Não modificar `src/click` para esta etapa.
