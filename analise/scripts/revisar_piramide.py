import ast,csv,zipfile,re,collections,pathlib,json
import sys
root=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else '.')
P=root/'analise/etapa-2-piramide'
rows=list(csv.DictReader(open(P/'classificacao-testes-click.csv',encoding='utf-8-sig'),delimiter=';'))
# targeted review, exact nodeids
changes={}
def add(module,names,reason,cat='Integração'):
 for n in names.split(): changes[f'tests/{module}.py::{n}']=(cat,reason)
add('test_imports','test_light_imports','Subprocesso real verifica importação, não fluxo funcional de aplicação CLI completa.')
add('test_termui','test_fast_edit test_edit','Integra API de edição, processo sed e arquivo; não percorre uma aplicação CLI completa.')
add('test_utils','test_echo_via_pager','Integra API, paginador real, terminal simulado e arquivo; não é aplicação CLI completa.')
add('test_context','test_context_pushing test_with_resource test_propagate_opt_prefixes','Exercita colaboração Context/Command, callbacks, gerenciador de recursos ou contexto pai.')
add('test_custom_classes','test_command_context_class test_context_formatter_class test_group_command_class test_group_group_class test_group_group_class_self','Verifica colaboração entre classes customizadas e criação/uso de componentes Click.')
add('test_info_dict','test_command test_context','Verifica serialização de composição Command/Group/Context.')
add('test_types','test_file_surrogates','Conversão de arquivo consulta sistema de arquivos real.')
add('test_utils','test_prompts_abort test_prompt_cast_default','Integra prompt, fluxo de entrada e/ou saída e tratamento de exceção, ainda que com substituição.')
# style remains integration: two API operations in same test, previous rule consistent.
# Use log for per-case statuses, avoid matching duplicate function names across modules.
raw=(root/'analise/etapa-5-qualitativa/duracao-testes.txt').read_bytes(); log=raw.decode('utf-16' if raw.startswith(b'\xff\xfe') else 'utf-8-sig')
status=collections.defaultdict(collections.Counter)
for line in log.splitlines():
 m=re.match(r'^(tests/.*?::test_\w+)(?:\[.*\])?\s+(PASSED|SKIPPED|XFAIL|FAILED)\b',line)
 if m: status[m[1]][m[2]]+=1
out=[]
for r in rows:
 k=r['funcao']; c,reason=changes.get(k,(r['categoria_preliminar'],r['criterio'])); s=status[k]; assert sum(s.values())==int(r['casos']),(k,s,r['casos']); out.append(dict(funcao=k,linha=r['linha'],casos=int(r['casos']),categoria_preliminar=r['categoria_preliminar'],categoria_revisada=c,criterio=reason,aprovados=s['PASSED'],ignorados=s['SKIPPED'],xfail=s['XFAIL'],falhas=s['FAILED'],alterada='sim' if c!=r['categoria_preliminar'] else 'não'))
assert set(changes)<=set(r['funcao'] for r in rows)
with open(P/'piramide-revisada.csv','w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(out[0]),delimiter=';'); w.writeheader();w.writerows(out)
for cat in ['Unidade','Integração','Sistema']:
 a=[r for r in out if r['categoria_revisada']==cat]; print(cat,len(a),{k:sum(r[k] for r in a) for k in ['casos','aprovados','ignorados','xfail','falhas']})
print('changes',len(changes),sum(r['casos'] for r in out if r['alterada']=='sim'))
