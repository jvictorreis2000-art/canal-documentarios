"""ver.py t1 t2 ...: quadros lado a lado nos tempos dados (s)"""
import sys; T=[float(x) for x in sys.argv[1:]]; sys.argv=['x']
from montar import *
F=[cv2.resize(quadro(int(t*30)),(432,768),interpolation=cv2.INTER_AREA) for t in T]; cv2.imwrite(AQ+'render/ver.jpg',np.hstack(F))
