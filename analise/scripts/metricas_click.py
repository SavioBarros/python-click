"""LCOM1 e CBO estatico interno aproximado. Execute na raiz do Click."""
import ast, csv, itertools, pathlib, sys

def analisar(fontes):
    arvores={m:ast.parse(s) for m,s in fontes.items()}
    classes={(m,n.name):n for m,t in arvores.items() for n in t.body if isinstance(n,ast.ClassDef)}
    linhas=[]
    for (m,nome),c in classes.items():
        aliases={n:(m,n) for mm,n in classes if mm==m}
        for node in ast.walk(arvores[m]):
            if isinstance(node,ast.ImportFrom) and node.level==1 and node.module:
                for a in node.names:
                    if (node.module,a.name) in classes: aliases[a.asname or a.name]=(node.module,a.name)
        methods=[x for x in c.body if isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef)) and not any(ast.unparse(d).split('.')[-1] in ('overload','staticmethod','classmethod') for d in x.decorator_list) and x.args.args]
        sets=[]
        for f in methods:
            receiver=f.args.args[0].arg
            sets.append({x.attr for x in ast.walk(f) if isinstance(x,ast.Attribute) and isinstance(x.value,ast.Name) and x.value.id==receiver and x.attr not in {y.name for y in c.body if isinstance(y,(ast.FunctionDef,ast.AsyncFunctionDef))} and not isinstance(x.ctx,ast.Del)})
        p=q=0
        for a,b in itertools.combinations(sets,2):
            if a&b:q+=1
            else:p+=1
        deps={aliases[x.id] for x in ast.walk(c) if isinstance(x,ast.Name) and x.id in aliases} - {(m,nome)}
        linhas.append(dict(modulo=m,classe=nome,linha=c.lineno,metodos=len(methods),P=p,Q=q,LCOM1=max(0,p-q) if len(methods)>=2 else '',CBO=len(deps),dependencias='; '.join('.'.join(x) for x in sorted(deps))))
    return linhas

def salvar(rows,path):
    with open(path,'w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
if __name__=='__main__':
    base=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else 'src/click'); out=sys.argv[2] if len(sys.argv)>2 else 'analise/etapa-4-metricas/lcom-cbo.csv'
    salvar(analisar({p.stem:p.read_text(encoding='utf-8') for p in base.glob('*.py')}),out)
