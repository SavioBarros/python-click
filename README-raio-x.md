# Raio-X do Click 8.2.1

IFPI — Campus Picos | Tecnologia em Análise e Desenvolvimento de Sistemas  
Engenharia de Software III — Prof. Anthony  

| Integrante | Contribuição no Projeto |
|---|---|
| Sávio Ramon | Configuração do ambiente, baseline e scripts de análise |
| Arthur Vieira | Testes unitários (`tests/test_app_dir.py`) e análise de mutação |
| Pedro Arthur | Revisão documental, validação de métricas e entregáveis |
## Escopo

Análise acadêmica do Click (Pallets), tag 8.2.1, licença BSD-3-Clause. Este repositório acadêmico preserva os arquivos e a licença do projeto original. Não foi aberto Pull Request upstream (bônus externo dispensado). A contribuição local é `tests/test_app_dir.py`, três funções parametrizadas e nove casos. A refatoração de `open_url()` é uma proposta separada, não uma mudança de produção.

## Entregáveis

- `entregaveis/Relatorio_Raio_X_Click.pdf`: relatório detalhado das etapas 0–7 e bônus de mutação.
- `entregaveis/Apresentacao_Raio_X_Click.pptx`: 14 slides editáveis.
- `entregaveis/Roteiro_Defesa_Click.pdf`: guia por slide (14 min 30 s) e perguntas.
- `analise/etapa-2-piramide/piramide-revisada.csv`: 352 funções e 761 casos, classificação revisada e status.
- `analise/etapa-5-qualitativa/amostra-qualitativa.csv`: 20 funções, 212 casos, 38 asserts, FIRST e dublês.
- `analise/etapa-6-testabilidade/proposta.md`: proposta de refatoração, código antes/depois e esboço de testes.

## Resultados empíricos

| Métrica | Baseline | Depois da contribuição |
|---|---:|---:|
| Casos coletados | 761 | 770 |
| Aprovados | 687 | 696 |
| Skips / xfail | 73 / 1 | 73 / 1 |
| Falhas inesperadas | 0 | 0 |
| C0 global | 81,98% | 82,26% |
| C1 global | 73,22% | 73,75% |
| C0/C1 de get_app_dir | 0% / 0% | 100% / 100% |
| Mutation Score observado (8 mutantes) | 0% | 100% |

Pirâmide revisada (baseline): 231 casos de unidade (30,35%), 530 de integração (69,65%) e 0 identificados como sistema pelo critério E2E estrito. O arquivo original é preservado e a revisão é híbrida, não uma auditoria manual exaustiva. Os nove novos casos são unitários; após a contribuição, 240 unitários e 530 de integração, sob o mesmo critério.

## Reproduzir (PowerShell, raiz do repositório)

Ambiente de referência: Windows, Python 3.12.10, Pytest 8.4.2, Coverage.py 7.18.0. Ative o ambiente existente. Caso precise recriá-lo, instale a partir do registro de dependências da Etapa 1 e preserve as versões utilizadas.

```powershell
.\.venv\Scripts\Activate.ps1
python --version
python -m pytest --version
python -m coverage --version
python -m radon --version
python -m build
python -m pytest -q --ignore=tests/test_app_dir.py
python -m pytest -q tests/test_app_dir.py
python -m pytest -q
```

A baseline ignora somente os novos testes. Para medir cobertura de forma reproduzível sem substituir a evidência original:

```powershell
python -m coverage erase
python -m coverage run --branch --source=click -m pytest -q --ignore=tests/test_app_dir.py
python -m coverage json -o analise/etapa-3-cobertura/baseline-reproducao.json
python -m coverage erase
python -m coverage run --branch --source=click -m pytest -q
python -m coverage json -o analise/etapa-7-contribuicao/depois-reproducao.json
```

Para a pirâmide e amostra, preservar `classificacao-testes-click.csv` original e `analise/etapa-5-qualitativa/duracao-testes.txt` (baseline). O script reproduz os totais e cruza os status com esse log. A inspeção de asserções pode ser validada contra o código local.

```powershell
python analise/scripts/revisar_piramide.py
python analise/scripts/verificar_amostra.py
python analise/scripts/metricas_click.py
python -m radon cc src/click -s -a
```

Mutação: `python analise/scripts/mutacao_click.py` (usar a versão corrigida que copia `docs/`). Preserve os logs originais antes de repetir. Os oito mutantes são dirigidos; o score não é generalizável à biblioteca inteira. Revise os logs M01–M08 após a contribuição para confirmar que o exit=1 representa falhas dos testes, não infraestrutura. Ambas as baselines devem retornar 0.

## Fechamento do Git

O pacote final não substitui o README oficial, os testes já validados, os logs existentes ou os scripts de mutação/métricas já registrados. Extraia os arquivos na raiz do repositório acadêmico. Verifique o remoto antes de enviar; não faça push para `pallets/click`.

```powershell
git rev-list -n 1 8.2.1 | Out-File -Encoding utf8 analise/etapa-0-escolha/hash-versao.txt
git diff 8.2.1 -- src/click
git diff 8.2.1 -- tests/test_app_dir.py
git status
git log -12 --oneline
git remote -v
```

Se os commits dos testes e mutação ainda não existirem, registre-os separadamente antes da entrega. Depois:

```powershell
git add analise/etapa-2-piramide/ analise/scripts/revisar_piramide.py
git commit -m "docs: revisa classificacao da piramide de testes"
git add analise/etapa-5-qualitativa/amostra-qualitativa.csv analise/scripts/verificar_amostra.py analise/etapa-6-testabilidade/proposta.md
git commit -m "docs: consolida analise qualitativa e proposta de testabilidade"
git add entregaveis/ README-raio-x.md analise/etapa-0-escolha/hash-versao.txt
git commit -m "docs: finaliza relatorio slides e roteiro de defesa"
```

Se algum commit não tiver alterações, prossiga sem criar commit vazio. Após verificar que `origin` é o **seu repositório acadêmico** (não o oficial):

```powershell
git push -u origin (git branch --show-current)
```

Confirme no GitHub que os arquivos e histórico foram publicados e que o professor tem acesso. O hash real, o remoto, a reserva do projeto e os commits de todos os integrantes devem ser conferidos pelo grupo. O livro específico usado em aula não foi enviado: conferir se as definições de LCOM, CBO e sistema correspondem às exigidas e explicar as diferenças operacionais.
