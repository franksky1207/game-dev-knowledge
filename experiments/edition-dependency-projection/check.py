"""Original structured exercise and derived artifact example; no real/private data."""
from copy import deepcopy
from hashlib import sha256
import json
import zipfile,io
from xml.etree.ElementTree import Element,SubElement,tostring

def digest(v):
 if isinstance(v,str):v=v.encode()
 return sha256(v).hexdigest()
def canonical(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def fact_key(ex):return digest(canonical({'id':ex['id'],'inputs':ex['inputs']}))
def ledger_node(key,scope,payload,deps=(),fact=None):
 return {'id':key,'scope':scope,'content':payload,'sha':digest(payload),'deps':list(deps),'fact':fact}

def diagram(ex,solution=False):
 # Generate from authored immutable fact; no symbol in student diagram identifies calculated answer.
 a,b=ex['inputs']['a'],ex['inputs']['b']
 svg=Element('svg',{'xmlns':'http://www.w3.org/2000/svg','viewBox':'0 0 200 120'})
 SubElement(svg,'title').text=f'Right triangle with leg lengths {a} and {b}.'
 SubElement(svg,'path',{'d':f'M 20 100 H {20+a*10} V {100-b*10} Z','fill':'none','stroke':'black'})
 if solution:SubElement(svg,'desc').text='CANARY_SOLUTION_8CF5'
 return tostring(svg,encoding='unicode')
def build(ex):
 key=fact_key(ex)
 fact=ledger_node('facts/triangle-a','public',canonical(ex['inputs']),fact=key)
 stmt=ledger_node('question/triangle-a','public','<p>Find the hypotenuse of the shown right triangle.</p><img src="media/triangle-a.svg">',['facts/triangle-a','media/triangle-a.svg'],key)
 image=ledger_node('media/triangle-a.svg','public',diagram(ex),['facts/triangle-a'],key)
 solution=ledger_node('teacher/triangle-a','teacher','CANARY_SOLUTION_8CF5: calculate the hypotenuse',['facts/triangle-a','question/triangle-a','media/solution.svg'],key)
 solimage=ledger_node('media/solution.svg','teacher',diagram(ex,True),['facts/triangle-a'],key)
 # Public package should omit the author/debug export even if its filename appears ordinary.
 cache=ledger_node('debug/render-input.json','teacher',canonical({'solution':'CANARY_SOLUTION_8CF5'}),['teacher/triangle-a'],key)
 return {item['id']:item for item in (fact,stmt,image,solution,solimage,cache)}

def package(graph,roots,audience,key):
 allowed={'public'} if audience=='student' else {'public','teacher'}
 selected={}; visiting=set()
 def visit(id):
  if id in visiting:raise ValueError('cycle')
  if id in selected:return
  n=graph.get(id)
  if n is None:raise ValueError('missing dependency')
  if n['id']!=id:raise ValueError('stable identifier mismatch')
  if n['scope'] not in allowed:raise ValueError('unapproved transitive dependency')
  if n['fact']!=key:raise ValueError('stale fact revision')
  if n['sha']!=digest(n['content']):raise ValueError('payload changed')
  visiting.add(id)
  for dep in n['deps']:visit(dep)
  visiting.remove(id)
  selected[id]=n['content']
 for root in roots:visit(root)
 # No private manifest names or author/debug data in public release.
 return selected
def canary(files):
 return [k for k,v in files.items() if 'CANARY_SOLUTION_8CF5' in k+v]
ex={'id':'triangle-a','inputs':{'a':3,'b':4}}
graph=build(ex);student=package(graph,['question/triangle-a'],'student',fact_key(ex));teacher=package(graph,['teacher/triangle-a'],'teacher',fact_key(ex))
naive_all={k:n['content'] for k,n in graph.items()}
leaky_public_metadata=deepcopy(graph);node=leaky_public_metadata['media/triangle-a.svg'];node['content']=diagram(ex,True);node['sha']=digest(node['content'])
# Scope/sha/revision alone cannot detect unexpectedly misclassified semantic content.
undetected=package(leaky_public_metadata,['question/triangle-a'],'student',fact_key(ex))
faults={}
def require_reject(name,g,key=fact_key(ex)):
 try:package(g,['question/triangle-a'],'student',key)
 except ValueError as e:faults[name]=str(e)
 else:raise AssertionError(name)
g=deepcopy(graph);g['question/triangle-a']['deps'].append('media/solution.svg');require_reject('transitive_teacher_asset',g)
g=deepcopy(graph);g['media/triangle-a.svg']['deps'].append('question/triangle-a');require_reject('cycle',g)
g=deepcopy(graph);del g['media/triangle-a.svg'];require_reject('missing',g)
g=deepcopy(graph);g['media/triangle-a.svg']['content']+=' ';require_reject('digest_changed',g)
new_ex=deepcopy(ex);new_ex['inputs']['b']=5;g=build(new_ex);g['media/triangle-a.svg']=graph['media/triangle-a.svg'];require_reject('fact_changed_stale_diagram',g,fact_key(new_ex))
g=deepcopy(graph);g['media/triangle-a.svg']['id']='duplicate-id';require_reject('renamed_identity',g)
assert not canary(student) and len(canary(teacher))==2 and len(canary(naive_all))==3 and len(canary(undetected))==1
def export_and_readback(files):
 memory=io.BytesIO()
 with zipfile.ZipFile(memory,'w',compression=zipfile.ZIP_DEFLATED) as z:
  for k,v in sorted(files.items()):z.writestr(k,v)
 with zipfile.ZipFile(io.BytesIO(memory.getvalue())) as z:
  assert z.testzip() is None
  return {k:z.read(k).decode() for k in z.namelist()}
readbacks={k:export_and_readback(v) for k,v in [('student',student),('teacher',teacher),('misclassified',undetected),('copy_all',naive_all)]}
assert readbacks['student']==student
print(json.dumps({'public_zip_readback_canary':canary(readbacks['student']),'teacher_zip_readback_canary':canary(readbacks['teacher']),'misclassified_zip_canary':canary(readbacks['misclassified']),'public_files' :sorted(student),'teacher_files':sorted(teacher),'naive_all_leak':canary(naive_all),'misclassified_svg_leak_despite_valid_scope_and_hash':canary(undetected),'fault_rejections':faults,
'stable_id':ex['id'],'old_revision':fact_key(ex),'new_revision':fact_key(new_ex),'source_fact_changed_under_same_id':fact_key(ex)!=fact_key(new_ex)},indent=2))
