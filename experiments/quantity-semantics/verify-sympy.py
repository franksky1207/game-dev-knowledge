"""Real SymPy unit-system boundaries. Trusted specific expressions only."""
import json,sympy as S
from sympy.physics.units import meter,second,kilogram,joule,newton,radian,centimeter
from sympy.physics.units.util import check_dimensions,convert_to
from sympy.physics.units.systems.si import SI
sys=SI.get_dimension_system()
def dims(e):
 return {str(k.name):str(v) for k,v in sorted(sys.get_dimensional_dependencies(SI.get_dimensional_expr(e)).items(),key=lambda x:str(x[0].name))}
energy=kilogram*meter**2/second**2
momentum=kilogram*meter/second
torque=newton*meter
assert dims(energy)==dims(joule)==dims(torque)
assert dims(momentum)!=dims(joule)
assert dims(2*energy)==dims(energy) # coefficient mistake cannot be detected by dimension analysis
assert convert_to(torque,joule)==joule
assert convert_to(250*centimeter,meter)==S.Rational(5,2)*meter
x=S.Symbol('x')
assert check_dimensions(meter+x)==meter+x # unknown symbol ignored, not proof of valid dimension
try:check_dimensions(meter+second)
except ValueError as e:reject='incompatible addends'
else:raise AssertionError('expected incompatible dimensions')
print(json.dumps({'sympy':S.__version__,'dimensions':{'energy':dims(energy),'torque':dims(torque),'momentum':dims(momentum),'radian':dims(radian)},
 'conversion_energy_torque_kind_not_checked':str(convert_to(torque,joule)), '250_cm':str(convert_to(250*centimeter,meter)),
 'unknown_symbol_addition_not_rejected':str(check_dimensions(meter+x)),
 'explicit_incompatible_addition_rejected':reject,'wrong_dimensionless_coefficient_not_detected':dims(2*energy)==dims(energy)},indent=2))
