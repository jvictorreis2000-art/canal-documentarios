# Mapas de profundidade para a paralaxe. Uso: python3 scripts/profundidade.py ep001 model-f6b98070.onnx
# Modelo MiDaS v2.1 (MIT): https://github.com/isl-org/MiDaS/releases/download/v2_1/model-f6b98070.onnx (precisa de onnxruntime)
import cv2,numpy as np,onnxruntime as o,glob,os,sys
E=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','episodios',sys.argv[1],'recon','') if '/' not in sys.argv[1] else sys.argv[1].rstrip('/')+'/'   # ou uma pasta qualquer
s=o.InferenceSession(sys.argv[2]);os.makedirs(E+'profundidade',exist_ok=True)
for f in sorted(glob.glob(E+('R*_imagem.jpg' if 'recon' in E else '*.jpg'))):
    a=cv2.imread(f);x=cv2.resize(a,(384,384),interpolation=cv2.INTER_AREA)[:,:,::-1].astype(np.float32)/255
    x=x**(np.log(.42)/np.log(max(.02,x.mean()))) if x.mean()<.42 else x
    d=s.run(None,{'0':x.transpose(2,0,1)[None].astype(np.float32)})[0].squeeze()
    lo,hi=np.percentile(d,[2,98]);d=np.clip((d-lo)/(hi-lo),0,1);d=cv2.GaussianBlur(cv2.dilate(d,np.ones((7,7))),(0,0),4)
    n=os.path.basename(f)[:3] if 'recon' in E else os.path.basename(f)[:-4];cv2.imwrite(E+f'profundidade/{n}.png',cv2.resize((d*255).astype(np.uint8),(680,382)))

