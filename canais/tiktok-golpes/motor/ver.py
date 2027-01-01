"""olhar quadros do vídeo pronto: python3 ver.py VIDEO SAIDA.jpg t1 t2 ..."""
import sys,cv2,numpy as np
v=cv2.VideoCapture(sys.argv[1]);o=[]
for t in map(float,sys.argv[3:]):
    v.set(0,t*1000);k,f=v.read();o.append(cv2.resize(f,(480,854)))
n=5;o+=[o[-1]*0]*(-len(o)%n);cv2.imwrite(sys.argv[2],np.vstack([np.hstack(o[i:i+n]) for i in range(0,len(o),n)]))
