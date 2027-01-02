"""Small authored quantity schema; exact rational values, no freeform unit parsing."""
from dataclasses import dataclass
from fractions import Fraction as F
from decimal import Decimal, ROUND_HALF_UP
import json
@dataclass(frozen=True)
class Unit:
    factor:F
    offset:F
    dimension:tuple
    kind:str
    mode:str='linear'

T=(0,0,0,1); E=(2,1,-2,0); L=(1,0,0,0); Z=(0,0,0,0)
u={
'K':Unit(F(1),F(0),T,'temperature','point'),
'degC':Unit(F(1),F('273.15'),T,'temperature','point'),
'degF':Unit(F(5,9),F('459.67')*F(5,9),T,'temperature','point'),
'dK':Unit(F(1),F(0),T,'temperature','difference'),
'dC':Unit(F(1),F(0),T,'temperature','difference'),
'dF':Unit(F(5,9),F(0),T,'temperature','difference'),
'J-energy':Unit(F(1),F(0),E,'energy'),
'Nm-torque':Unit(F(1),F(0),E,'torque'),
'm':Unit(F(1),F(0),L,'length'),
'cm':Unit(F(1,100),F(0),L,'length'),
'probability':Unit(F(1),F(0),Z,'probability'),
'probability-percent':Unit(F(1,100),F(0),Z,'probability'),
'progress-percent':Unit(F(1,100),F(0),Z,'progress'),
}
def num(v):
 if type(v) is float or type(v) is bool:raise ValueError('only exact decimal text/integer/Fraction here')
 return F(v)
def canonical(v,u1):return num(v)*u1.factor+u1.offset
def cv(v,src,dst):
 a,b=u[src],u[dst]
 if a.dimension!=b.dimension:raise ValueError('dimension mismatch')
 if a.kind!=b.kind:raise ValueError('quantity kind mismatch')
 if a.mode!=b.mode:raise ValueError('point/difference mismatch')
 return (canonical(v,a)-b.offset)/b.factor
def subtract_points(v,s,w,t,out):
 a,b,c=(u[k] for k in (s,t,out))
 if not(a.kind==b.kind==c.kind=='temperature' and a.mode==b.mode=='point' and c.mode=='difference'):
  raise ValueError('expected two points and interval output')
 return (canonical(v,a)-canonical(w,b))/c.factor
def move_point(v,s,delta,d,out):
 a,b,c=(u[k] for k in (s,d,out))
 if not(a.kind==b.kind==c.kind=='temperature' and a.mode==c.mode=='point' and b.mode=='difference'):
  raise ValueError('expected point and interval')
 return (canonical(v,a)+canonical(delta,b)-c.offset)/c.factor
checks={}
for name,v,s,t,expected in [
 ("celsius_freeze_to_f",0,'degC','degF',32),
 ("celsius_boiling_to_f",100,'degC','degF',212),
 ("negative_intersection",-40,'degC','degF',-40),
 ("delta_f_to_k",18,'dF','dK',10),
 ("cm_to_m",250,'cm','m',F(5,2)),
 ("probability_percent_to_ratio",75,'probability-percent','probability',F(3,4)),
]:
 got=cv(v,s,t);assert got==expected
 checks[name]=str(got)
checks['point_subtraction']=str(subtract_points(30,'degC',68,'degF','dK'))
checks['point_plus_delta']=str(move_point(68,'degF',10,'dC','degF'))
assert checks['point_subtraction']=='10' and checks['point_plus_delta']=='86'
faults={}
for name,func,args in [
 ('energy_to_torque',cv,(1,'J-energy','Nm-torque')),
 ('probability_to_progress',cv,(50,'probability-percent','progress-percent')),
 ('point_to_difference',cv,(10,'degC','dC')),
 ('length_to_temperature',cv,(1,'m','K')),
 ('point_plus_point',move_point,(20,'degC',20,'degC','degC')),
 ('float_not_exact',cv,(0.1,'m','cm'))]:
 try:func(*args)
 except ValueError as err:faults[name]=str(err)
 else:raise AssertionError(name)
# Independent physical conversion formula, not using Unit implementation.
roundtrip=0; oracle=0
for val in [F(i,4) for i in range(-160,801)]:
 f=F(9,5)*val+32
 k=val+F('273.15')
 assert cv(val,'degC','degF')==f and cv(val,'degC','K')==k
 assert cv(f,'degF','degC')==val and cv(k,'K','degC')==val
 oracle+=2;roundtrip+=2
 assert cv(val,'dC','dF')==F(9,5)*val
 oracle+=1
# Display rounding differs from actual threshold.
raw=Decimal('24.999');shown=raw.quantize(Decimal('0.1'),rounding=ROUND_HALF_UP)
assert raw<25 and shown==25
print(json.dumps({'known_checks':checks,'faults':faults,'independent_formula_checks':oracle,'roundtrip_checks':roundtrip,
 'threshold_counterexample':{'raw':str(raw),'display':str(shown),'threshold':25,'raw_passes':raw>=25}},indent=2))
