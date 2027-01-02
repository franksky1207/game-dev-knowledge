import sklearn
from sklearn.calibration import calibration_curve
from sklearn.metrics import brier_score_loss,roc_auc_score
from sklearn.isotonic import IsotonicRegression
from fractions import Fraction as F
import numpy as np
import json

def group(rows, bins=10):
    y=np.array([r[2] for r in rows]); p=np.array([float(r[1]) for r in rows])
    rate,mean=calibration_curve(y,p,n_bins=bins,strategy='uniform')
    exact={}
    for _,p_i,v in rows:
        exact.setdefault(p_i,[]).append(v)
    ece=sum(F(len(vals),len(rows))*abs(p_i-F(sum(vals),len(vals))) for p_i,vals in exact.items())
    return {'N':len(rows),'rate':float(y.mean()),'mean_score':float(p.mean()),
            'exact_score_group_ECE':str(ece),'brier':brier_score_loss(y,p),
            'sklearn_curve':[[float(v),float(w)] for v,w in zip(mean,rate)]}

def main():
    rows=[(g,F(4,5),int(i<positives)) for g,positives in [('A',95),('B',65)] for i in range(100)]
    out={'sklearn':sklearn.__version__,
         'aggregate_masks_subgroups':{'overall':group(rows), **{g:group([r for r in rows if r[0]==g]) for g in ['A','B']}}}
    assert out['aggregate_masks_subgroups']['overall']['exact_score_group_ECE']=='0'
    # Same base outcomes, perfectly calibrated but uninformative constant vs discriminative miscalibrated probabilities.
    r=[(g,F(1,2),int(i<n)) for g,n in [('low',10),('high',90)] for i in range(100)]
    r2=[(g,F(1,5) if g=='low' else F(4,5),y) for g,_,y in r]
    out['brier_not_calibration']={'constant':group(r),'informative':group(r2)}
    p=np.array([float(row[1]) for row in r2]); y=np.array([row[2] for row in r2])
    out['ranking']={'before_AUC':roc_auc_score(y,p),'monotone_transform_AUC':roc_auc_score(y,p*p)}
    # Isotonic can tie previously different score ranks; real sklearn fit on separate tiny synthetic calibration examples.
    iso=IsotonicRegression(out_of_bounds='clip').fit([0.1,0.2,0.3,0.4],[0,1,0,1])
    out['isotonic_ties']=[float(v) for v in iso.predict([0.2,0.3])]
    # A bad confidence score can make threshold selection worse.
    rows=[(g,F(p),int(i<correct)) for g,p,correct in [('simple','0.7',90),('hard','0.95',70)] for i in range(100)]
    out['risk_coverage']=[]
    for threshold in [F(0),F(4,5),F(99,100)]:
        kept=[r for r in rows if r[1]>=threshold]
        out['risk_coverage'].append({'threshold':str(threshold),'coverage':str(F(len(kept),len(rows))),
                                    'error':None if not kept else str(F(sum(1-y for _,_,y in kept),len(kept)))})
    # Fixed 20 distinct scores under random exchangeable held-out index. Split conformal n=19, alpha=.1.
    records=[('ordinary',i) for i in range(1,19)]+[('rare',19),('rare',20)]
    scores=[s for _,s in records]; n=19; alpha=F(1,10); k=((n+1)*(1-alpha)).__ceil__()
    holds=[]
    for i,s in enumerate(scores):
        cal=scores[:i]+scores[i+1:]; q=sorted(cal)[k-1] if k<=n else float('inf')
        holds.append((records[i][0],s<=q))
    out['conformal']={'n':n,'k':k,'marginal_coverage':str(F(sum(v for _,v in holds),len(holds))),
                     'ordinary_group_coverage':str(F(sum(v for g,v in holds if g=='ordinary'),18)),
                     'rare_group_coverage':str(F(sum(v for g,v in holds if g=='rare'),2)),
                     'shifted_test21_coverage':str(F(sum(21<=sorted(scores[:i]+scores[i+1:])[k-1] for i in range(20)),20)),
                     'alpha_0.01_rank':((n+1)*F(99,100)).__ceil__()}
    assert out['conformal']['marginal_coverage']=='9/10' and out['conformal']['rare_group_coverage']=='0'
    # Majority-good class can be probabilistically calibrated without distinguishing samples.
    print(json.dumps(out,indent=2))
if __name__=='__main__':main()
