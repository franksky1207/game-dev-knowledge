#!/usr/bin/env python3
"""Original synthetic Python modules and subprocess execution; restricted AST checker, not a generic analyzer."""
import ast
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import tempfile

COMMON={
'__init__.py':'',
'domain.py':'''def legal_amount(amount):
    return isinstance(amount,int) and 0<amount<=100
''',
'repo.py':'''import json,os
from pathlib import Path
path=Path(os.environ['FIXTURE_STATE'])
def read(): return json.loads(path.read_text())
def commit(amount,receipt=None):
    state=read();state['balance']-=amount
    if receipt is not None: state['receipts'].append(receipt)
    path.write_text(json.dumps(state));return state['balance']
''',
'service.py':'''from fixture import domain,repo
def use(amount):
    assert domain.legal_amount(amount)
    return repo.commit(amount,'intent-1')
''',
'main.py':'''from fixture import ui
def run(): return ui.run()
''',
}
CASE={
'valid_gateway':{'ui.py':'''from fixture import service
def run(): return service.use(20)
'''},
'direct_bypass':{'ui.py':'''from fixture import repo
def run(): return repo.commit(20)
'''},
'helper_bypass':{'ui.py':'''from fixture import helper
def run(): return helper.execute()
''','helper.py':'''from fixture import repo
def execute(): return repo.commit(20)
'''},
'computed_dynamic_bypass':{'ui.py':'''import importlib
def run():
    name='repo';module=importlib.import_module('fixture.'+name)
    return module.commit(20)
'''},
'duplicate_display_authority':{'ui.py':'''balance=100
def run():
    global balance
    balance-=20;return balance
'''},
'injected_overbroad_writer':{'ui.py':'''def run(write): return write(20)
''','main.py':'''from fixture import ui,repo
def run(): return ui.run(repo.commit)
'''},
'valid_narrow_capability':{'ui.py':'''def run(use): return use(20)
''','main.py':'''from fixture import ui,service
def run(): return ui.run(service.use)
'''},
'spoofed_receipt_bypass':{'ui.py':'''from fixture import repo
def run(): return repo.commit(20,'intent-1')
'''},
}

def static_graph(root):
    graph={p.stem:set() for p in root.glob('*.py') if p.name!='__init__.py'}
    unknown_dynamic=[]
    for p in root.glob('*.py'):
        if p.name=='__init__.py':continue
        tree=ast.parse(p.read_text())
        for node in ast.walk(tree):
            if isinstance(node,ast.ImportFrom) and node.module=='fixture':
                for name in node.names: graph[p.stem].add(name.name)
            elif isinstance(node,ast.Import):
                for name in node.names:
                    if name.name.startswith('fixture.'):
                        graph[p.stem].add(name.name.split('.')[1])
            elif (isinstance(node,ast.Call) and isinstance(node.func,ast.Attribute)
                  and isinstance(node.func.value,ast.Name) and node.func.value.id=='importlib'
                  and node.func.attr=='import_module'):
                unknown_dynamic.append({'module':p.stem,'line':node.lineno})
    assert all(y in graph for v in graph.values() for y in v)
    return graph,unknown_dynamic

def witness(graph,start,target,barrier=frozenset()):
    # Remove approved gateway nodes and find an unauthorized path, not all reachability.
    todo=[(start,)];seen=set()
    while todo:
        route=todo.pop(0);current=route[-1]
        if current in seen or current in barrier:continue
        if current==target:return list(route)
        seen.add(current)
        todo.extend(route+(x,) for x in sorted(graph[current]) if x not in seen)
    return None

def check_case(base,name,extra):
    root=base/name;fixture=root/'fixture';fixture.mkdir(parents=True)
    files={**COMMON,**extra}
    for p,body in files.items():(fixture/p).write_text(body,encoding='utf-8')
    graph,unknown=static_graph(fixture)
    direct='repo' in graph['ui']
    any_transitive=witness(graph,'ui','repo')
    uncovered=witness(graph,'ui','repo',{'service'})
    state=root/'ledger.json';state.write_text(json.dumps({'balance':100,'receipts':[]}),encoding='utf-8')
    env={**os.environ,'FIXTURE_STATE':str(state),'PYTHONDONTWRITEBYTECODE':'1','PYTHONPATH':str(root)}
    output=subprocess.check_output([sys.executable,'-c',"from fixture.main import run;import json; print(json.dumps({'display_balance':run()}))"],cwd=root,env=env)
    display=json.loads(output);ledger=json.loads(state.read_text())
    # Independent formal contract: visible amount equals authoritative persisted state, exact delta and one receipt.
    runtime_pass=(display=={'display_balance':80} and ledger=={'balance':80,'receipts':['intent-1']})
    return {'static_graph':{k:sorted(v) for k,v in sorted(graph.items())},'direct_ui_repo':direct,
            'any_transitive_path':any_transitive,'bypass_path_without_gateway':uncovered,
            'unresolved_dynamic_review':unknown,'display':display,'file_readback':ledger,
            'minimal_runtime_contract_pass':runtime_pass}

def main():
    with tempfile.TemporaryDirectory() as d:
        result={k:check_case(Path(d),k,v) for k,v in CASE.items()}
    assert result['valid_gateway']['minimal_runtime_contract_pass'] and result['valid_gateway']['any_transitive_path'] and not result['valid_gateway']['bypass_path_without_gateway']
    assert result['direct_bypass']['direct_ui_repo'] and result['direct_bypass']['bypass_path_without_gateway'] and not result['direct_bypass']['minimal_runtime_contract_pass']
    assert not result['helper_bypass']['direct_ui_repo'] and result['helper_bypass']['bypass_path_without_gateway']==['ui','helper','repo']
    assert result['computed_dynamic_bypass']['unresolved_dynamic_review'] and not result['computed_dynamic_bypass']['bypass_path_without_gateway'] and not result['computed_dynamic_bypass']['minimal_runtime_contract_pass']
    assert not result['duplicate_display_authority']['bypass_path_without_gateway'] and not result['duplicate_display_authority']['minimal_runtime_contract_pass']
    assert not result['injected_overbroad_writer']['bypass_path_without_gateway'] and not result['injected_overbroad_writer']['minimal_runtime_contract_pass']
    assert not result['valid_narrow_capability']['bypass_path_without_gateway'] and result['valid_narrow_capability']['minimal_runtime_contract_pass']
    # Deliberately insufficient receipt trust: teacher-style contract test is not an adversarial sandbox.
    assert result['spoofed_receipt_bypass']['bypass_path_without_gateway'] and result['spoofed_receipt_bypass']['minimal_runtime_contract_pass']
    print(json.dumps({'python':platform.python_version(),'scope':'restricted AST synthetic fixture; actual fresh subprocess + JSON file readback, not security enforcement','cases':result},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
