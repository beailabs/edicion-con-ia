# Detecta la cara más grande cada N s (OpenCV 4, haar). Uso: <python con opencv-python-headless<5> caras.py video [paso]

import cv2, sys, os, subprocess, numpy as np, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "herramientas"))
from camara import sdr  # noqa: E402  (HDR en Mac: la copia SDR, con las mismas medidas que la base)
# uso: caras.py video [paso]  -> por segundo: cx,cy,w (en px de la fuente) de la cara mas grande
v=sdr(sys.argv[1]); paso=float(sys.argv[2]) if len(sys.argv)>2 else 1.0
cap=cv2.VideoCapture(v); fps=cap.get(5); n=int(cap.get(7)); W=cap.get(3); H=cap.get(4)
casc=cv2.CascadeClassifier(cv2.data.haarcascades+'haarcascade_frontalface_default.xml')
out=[]
t=0.0
while t*fps<n:
    cap.set(1,int(t*fps)); ok,f=cap.read()
    if not ok: break
    s=960/f.shape[1]; g=cv2.cvtColor(cv2.resize(f,None,fx=s,fy=s),cv2.COLOR_BGR2GRAY)
    fs=casc.detectMultiScale(g,1.1,6,minSize=(50,50))
    if len(fs):
        x,y,w,h=max(fs,key=lambda r:r[2]); out.append([round(t,1),round((x+w/2)/s),round((y+h/2)/s),round(w/s)])
    else: out.append([round(t,1),None,None,None])
    t+=paso
print(json.dumps({"W":W,"H":H,"caras":out}))
