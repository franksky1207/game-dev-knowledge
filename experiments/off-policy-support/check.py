from fractions import Fraction as F
from itertools import product
from math import exp,log1p
import json

# Three actions, two observed contexts; target chooses action 1 for x=0 and 2 for x=1.
B=[[F(1,2),F(1,4),F(1,4)],[F(1,4),F(1,2),F(1,4)]]
Q=[[F(2,10),F(6,10),F(5,10)],[F(7,10),F(3,10),F(9,10)]]
T=[[F(0),F(1),F(0)],[F(0),F(0),F(1)]]
badB=[[F(1,3)]*3]*2
badQ=[[F(1,2)]*3]*2
def target_value(q): return sum(T[x][a]*q[x][a]/2 for x,a in product(range(2),range(3)))
def estimate(b,q):
    dm=target_value(q); ips=F(); dr=F()
    for x,a,y in product(range(2),range(3),range(2)):
        p=B[x][a]/2*(Q[x][a] if y else 1-Q[x][a])
        w=T[x][a]/b[x][a]
        ips+=p*w*y
        dr+=p*w*(y-q[x][a])
    return {'DM':dm,'IPS':ips,'DR':dm+dr}

def paths(H):
    ratios=[]
    for seq in product((0,1),repeat=H):
        # behavior uniform; target always action 1.
        p=F(1,2**H)
        ratio=2**H if all(seq) else 0
        # Terminal reward is 1 iff all actions match.
        terminal=int(all(seq))
        # Early reward observed at first action, not terminal.
        early=seq[0]
        ratios.append((p,ratio,terminal,early))
    terminal_mean=sum(p*w*r for p,w,r,e in ratios)
    terminal_second=sum(p*(w*r)**2 for p,w,r,e in ratios)
    early_trajectory_second=sum(p*(w*e)**2 for p,w,r,e in ratios)
    early_prefix_second=sum(p*(2*e)**2 for p,w,r,e in ratios)
    return {'H':H,'terminal_mean':terminal_mean,'terminal_variance':terminal_second-terminal_mean**2,
            'early_trajectory_variance':early_trajectory_second-1,'early_prefix_variance':early_prefix_second-1}

def main():
    out={'true_target_value':target_value(Q),'estimators':{}}
    for p,b in [('correct',B),('incorrect',badB)]:
        for r,q in [('correct',Q),('incorrect',badQ)]:
            e=estimate(b,q)
            out['estimators'][p+'_propensity_'+r+'_reward']=e
            if p=='correct' or r=='correct':assert e['DR']==F(3,4)
            else:assert e['DR']!=F(3,4)
    out['exact_trajectory_enumeration']=[paths(H) for H in [1,2,5,10,12]]
    for x in out['exact_trajectory_enumeration']:
        H=x['H']; assert x['terminal_variance']==2**H-1 and x['early_prefix_variance']==1
    out['horizon_20_10000_trajectories']={'expected_target_matches':10000/2**20,
        'probability_no_matches':exp(10000*log1p(-2**-20)),
        'exact_terminal_IS_variance_per_trajectory':2**20-1}
    print(json.dumps(out,indent=2,default=str))
if __name__=='__main__':main()
