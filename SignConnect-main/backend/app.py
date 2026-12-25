import os, sys, base64, json, sqlite3
from pathlib import Path
from datetime import datetime, timezone
import numpy as np
from flask import Flask, jsonify, request
from flask_cors import CORS

BASE = Path(__file__).resolve().parent
ROOT = BASE.parent
DATA = BASE / 'data'
DATA.mkdir(exist_ok=True)
DB = BASE / 'database' / 'signconnect.db'
DB.parent.mkdir(exist_ok=True)
SAMPLES = DATA / 'isl_samples.jsonl'
MODEL_PATH = BASE / 'models' / 'static_sign_model.joblib'
app = Flask(__name__)
CORS(app, origins=os.getenv('CORS_ORIGINS', '*').split(','))

VOCAB = [
 {'label':'HELLO','meaning':'Hello / greeting','category':'Everyday','verified':False,'note':'Add verified ISL media and examples before presenting as a validated sign.'},
 {'label':'THANK_YOU','meaning':'Thank you','category':'Everyday','verified':False,'note':'Training examples required.'},
 {'label':'PLEASE','meaning':'Please','category':'Everyday','verified':False,'note':'Training examples required.'},
 {'label':'YES','meaning':'Yes','category':'Everyday','verified':False,'note':'Training examples required.'},
 {'label':'NO','meaning':'No','category':'Everyday','verified':False,'note':'Training examples required.'},
 {'label':'SORRY','meaning':'Sorry','category':'Everyday','verified':False,'note':'Training examples required.'},
 {'label':'HELP','meaning':'Help','category':'Everyday','verified':False,'note':'Training examples required.'},
 {'label':'WATER','meaning':'Water','category':'Everyday','verified':False,'note':'Training examples required.'},
 {'label':'FOOD','meaning':'Food','category':'Everyday','verified':False,'note':'Training examples required.'},
 {'label':'HOME','meaning':'Home','category':'Everyday','verified':False,'note':'Training examples required.'},
 {'label':'SCHOOL','meaning':'School','category':'College','verified':False,'note':'Training examples required.'},
 {'label':'FRIEND','meaning':'Friend','category':'Everyday','verified':False,'note':'Training examples required.'},
]

def db_init():
 with sqlite3.connect(DB) as c:
  c.execute("CREATE TABLE IF NOT EXISTS corrections(id INTEGER PRIMARY KEY, original TEXT, corrected TEXT, created_at TEXT)")
  c.execute("CREATE TABLE IF NOT EXISTS conversations(id INTEGER PRIMARY KEY, speaker TEXT, message TEXT, created_at TEXT)")

def get_detector():
 try:
  import cv2, mediapipe as mp
  return cv2, mp
 except Exception as e:
  app.logger.exception('MediaPipe unavailable')
  return None, None

def landmarks_from_image(data_url):
 cv2, mp = get_detector()
 if cv2 is None: return None, 'OpenCV/MediaPipe is not installed on the backend.'
 try:
  raw = base64.b64decode(data_url.split(',',1)[-1])
  arr=np.frombuffer(raw,dtype=np.uint8); frame=cv2.imdecode(arr,cv2.IMREAD_COLOR)
  if frame is None: return None,'Could not decode camera frame.'
  with mp.solutions.hands.Hands(static_image_mode=True,max_num_hands=1,min_detection_confidence=.55) as hands:
   result=hands.process(cv2.cvtColor(frame,cv2.COLOR_BGR2RGB))
  if not result.multi_hand_landmarks: return [],None
  lm=result.multi_hand_landmarks[0].landmark
  pts=np.array([[v.x,v.y,v.z] for v in lm],dtype=float)
  pts-=pts[0]
  scale=np.max(np.linalg.norm(pts[:,:2],axis=1))
  if scale>1e-6: pts/=scale
  return pts.reshape(-1).tolist(),None
 except Exception as e: return None, f'Frame processing failed: {e}'

def load_model():
 try:
  import joblib
  return joblib.load(MODEL_PATH) if MODEL_PATH.exists() else None
 except Exception: return None

@app.get('/')
def home(): return jsonify({'name':'SignConnect API','status':'running','docs':'/api/health'})
@app.get('/api/health')
def health():
 model=load_model()
 return jsonify({'status':'success','message':'SignConnect backend is running.','hand_detection_available':get_detector()[0] is not None,'recognition_model_available':model is not None,'recognition_note':'Recognition stays unavailable until genuine labelled ISL samples are collected and a model is trained.' if model is None else 'A trained model is loaded.'})
@app.get('/api/vocabulary')
def vocabulary(): return jsonify({'items':VOCAB})
@app.post('/api/detect')
def detect():
 body=request.get_json(silent=True) or {}; image=body.get('image')
 if not image:return jsonify({'status':'error','message':'Missing image data.'}),400
 features,error=landmarks_from_image(image)
 if error:return jsonify({'status':'unavailable','message':error}),503
 if not features:return jsonify({'status':'no_hand','message':'No hand detected.','landmarks':None,'prediction':None})
 model=load_model()
 prediction=None
 if model is not None:
  try:
   probs=model.predict_proba([features])[0]; idx=int(np.argmax(probs)); prediction={'label':str(model.classes_[idx]),'confidence':float(probs[idx])}
   if prediction['confidence']<.70: prediction=None
  except Exception: prediction=None
 return jsonify({'status':'hand_detected','message':'Hand landmarks detected.','landmarks':features,'prediction':prediction,'recognition_ready':model is not None})
@app.post('/api/collect')
def collect():
 body=request.get_json(silent=True) or {}; label=str(body.get('label','')).strip().upper(); features=body.get('landmarks')
 allowed={x['label'] for x in VOCAB}
 if label not in allowed:return jsonify({'status':'error','message':'Choose one of the supported vocabulary labels.'}),400
 if not isinstance(features,list) or len(features)!=63:return jsonify({'status':'error','message':'A valid 21-point hand landmark vector is required.'}),400
 row={'label':label,'landmarks':features,'captured_at':datetime.now(timezone.utc).isoformat(),'source':'user_camera_sample'}
 with SAMPLES.open('a',encoding='utf-8') as f:f.write(json.dumps(row)+'\n')
 return jsonify({'status':'success','message':f'Sample saved for {label}.','label':label})
@app.get('/api/sample-counts')
def sample_counts():
 counts={x['label']:0 for x in VOCAB}
 if SAMPLES.exists():
  for line in SAMPLES.read_text(encoding='utf-8').splitlines():
   try:
    label=json.loads(line)['label']; counts[label]=counts.get(label,0)+1
   except Exception: pass
 return jsonify({'counts':counts,'total':sum(counts.values())})
@app.post('/api/translate')
def translate():
 body=request.get_json(silent=True) or {}; text=str(body.get('text','')).strip()
 words={x['meaning'].lower():x for x in VOCAB}
 matches=[]
 for token in text.lower().replace('.','').replace(',','').split():
  for phrase,item in words.items():
   if token==phrase or token==item['label'].lower(): matches.append(item); break
 return jsonify({'text':text,'matches':matches,'unmatched_note':'Only the starter vocabulary is indexed. This is a vocabulary lookup, not grammar-level ISL translation.'})
@app.post('/api/corrections')
def correction():
 b=request.get_json(silent=True) or {}; original=str(b.get('original','')).strip(); corrected=str(b.get('corrected','')).strip()
 if not original or not corrected:return jsonify({'status':'error','message':'Both original and corrected text are required.'}),400
 with sqlite3.connect(DB) as c:c.execute('INSERT INTO corrections(original,corrected,created_at) VALUES(?,?,?)',(original,corrected,datetime.now(timezone.utc).isoformat()))
 return jsonify({'status':'success','message':'Correction saved locally on the backend.'})
@app.get('/api/corrections')
def get_corrections():
 with sqlite3.connect(DB) as c: rows=c.execute('SELECT original,corrected,created_at FROM corrections ORDER BY id DESC LIMIT 30').fetchall()
 return jsonify({'items':[{'original':a,'corrected':b,'created_at':d} for a,b,d in rows]})
@app.post('/api/conversations')
def add_conversation():
 b=request.get_json(silent=True) or {}; speaker=str(b.get('speaker','You')); message=str(b.get('message','')).strip()
 if not message:return jsonify({'status':'error','message':'Message is empty.'}),400
 with sqlite3.connect(DB) as c:c.execute('INSERT INTO conversations(speaker,message,created_at) VALUES(?,?,?)',(speaker,message,datetime.now(timezone.utc).isoformat()))
 return jsonify({'status':'success'})
@app.get('/api/conversations')
def conversations():
 with sqlite3.connect(DB) as c: rows=c.execute('SELECT speaker,message,created_at FROM conversations ORDER BY id DESC LIMIT 100').fetchall()
 return jsonify({'items':[{'speaker':a,'message':b,'created_at':d} for a,b,d in reversed(rows)]})

db_init()
if __name__=='__main__': app.run(host='0.0.0.0',port=int(os.getenv('PORT',5000)),debug=False)
