"""Train a starter static-pose classifier from genuine labelled camera samples.
Run: python backend/train_static_model.py
Collect at least 30-50 varied samples per label first. This is not a substitute
for validating sign correctness with fluent ISL users/teachers. Static model
cannot recognise signs whose meaning depends on motion or facial expression.
"""
import json, sys
from pathlib import Path
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.metrics import classification_report
import joblib
ROOT=Path(__file__).resolve().parent
source=ROOT/'data'/'isl_samples.jsonl'; target=ROOT/'models'/'static_sign_model.joblib'
if not source.exists(): raise SystemExit('No samples found. Collect labelled samples in the SignConnect camera page first.')
rows=[json.loads(x) for x in source.read_text(encoding='utf-8').splitlines() if x.strip()]
X=[]; y=[]
for r in rows:
 if len(r.get('landmarks',[]))==63: X.append(r['landmarks']); y.append(r['label'])
counts={k:y.count(k) for k in set(y)}
small={k:v for k,v in counts.items() if v<10}
if len(counts)<2 or small: raise SystemExit(f'Need at least 10 samples for each of 2+ labels. Current counts: {counts}')
X=np.asarray(X,dtype=float); y=np.asarray(y)
Xtr,Xte,ytr,yte=train_test_split(X,y,test_size=.2,random_state=42,stratify=y)
model=make_pipeline(StandardScaler(),SVC(kernel='rbf',probability=True,class_weight='balanced',random_state=42))
model.fit(Xtr,ytr)
print(classification_report(yte,model.predict(Xte),zero_division=0))
target.parent.mkdir(parents=True,exist_ok=True); joblib.dump(model,target)
print(f'Model saved to {target}. Validate with new signers and real-world camera conditions before demo/use.')
