from xml.etree import ElementTree as E
from sympy.printing.mathml import mathml
import sympy as S
import json
NS='http://www.w3.org/1998/Math/MathML'
x=S.Symbol('x')
def parse_fragment(fragment,entity=False):
    # Controlled, author-generated strings, not a generic or untrusted MathML parser.
    if entity: fragment=fragment.replace('&InvisibleTimes;','&#x2062;')
    root=E.fromstring(f'<math xmlns="{NS}" xmlns:mml="{NS}">'+fragment+'</math>')
    assert len(root)==1
    return root[0]
def local(tag):return tag.split('}')[-1]
def fingerprint(node):
    return (local(node.tag),tuple(sorted(node.attrib.items())),node.text or '',tuple(fingerprint(c) for c in node))
def leaf_text(node):return ''.join(node.itertext())
def pair(expr):
    return {p:mathml(expr,printer=p) for p in ['presentation','content']}
def main():
    out={'sympy':S.__version__}
    # Same presentation and content cannot recover assumptions needed for math meaning.
    xr=S.Symbol('x',real=True); xp=S.Symbol('x',positive=True)
    out['same_markup_different_contract']={'real':pair(xr),'positive':pair(xp),
        'sqrt_x_squared_real':str(S.sqrt(xr**2)), 'sqrt_x_squared_positive':str(S.sqrt(xp**2))}
    assert pair(xr)==pair(xp) and S.sqrt(xr**2)!=S.sqrt(xp**2)
    symbol=S.Symbol('x_2'); indexed=S.IndexedBase('x')[2]
    p1,p2=pair(symbol),pair(indexed)
    out['subscript_ambiguity']={'symbol':p1,'indexed':p2,
      'presentation_leaves':[leaf_text(parse_fragment(p['presentation'])) for p in [p1,p2]],
      'content_equal':fingerprint(parse_fragment(p1['content']))==fingerprint(parse_fragment(p2['content']))}
    out['invisible_times']={'presentation':pair(2*x)['presentation']}
    try: parse_fragment(out['invisible_times']['presentation']); out['invisible_times']['raw_xml_parse']=True
    except E.ParseError:out['invisible_times']['raw_xml_parse']=False
    p=parse_fragment(out['invisible_times']['presentation'],entity=True)
    out['invisible_times']['normalized_leaf_codepoints']=[hex(ord(c)) for c in leaf_text(p)]
    out['invisible_times']['drop_format_character']=''.join(c for c in leaf_text(p) if c!='\u2062')
    assert '\u2062' in leaf_text(p)
    correct=1/(x+1); incorrect=1/x+1
    original=pair(correct); revised=pair(incorrect)
    def semantics_document(content):
        m=E.Element(f'{{{NS}}}math')
        sem=E.SubElement(m,f'{{{NS}}}semantics')
        sem.append(parse_fragment(original['presentation'],entity=True))
        a=E.SubElement(sem,f'{{{NS}}}annotation-xml',{'encoding':'MathML-Content'})
        a.append(parse_fragment(content,entity=True))
        return E.fromstring(E.tostring(m))
    def check(doc,expected):
        sem=doc[0]
        return fingerprint(sem[0])==fingerprint(parse_fragment(expected['presentation'],entity=True)) and fingerprint(sem[1][0])==fingerprint(parse_fragment(expected['content'],entity=True))
    good=semantics_document(original['content']); stale=semantics_document(revised['content'])
    out['parallel_markup']={'same_visible_tree':fingerprint(good[0][0])==fingerprint(stale[0][0]),
      'well_formed_both':True,'authority_check_good':check(good,original),'authority_check_stale':check(stale,original),
       'intended_at_x3':str(correct.subs(x,3)),'stale_content_at_x3':str(incorrect.subs(x,3))}
    assert check(good,original) and not check(stale,original)
    print(json.dumps(out,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
