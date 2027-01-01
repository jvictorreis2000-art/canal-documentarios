import sys; T=[float(x) for x in sys.argv[1:]]; sys.argv=['montar.py']; exec(open('montar.py').read().split("if __name__ ==")[0])
cv2.imwrite('render/ver.jpg',np.hstack([cv2.resize(quadro(int(t*30)),(540,960),interpolation=cv2.INTER_AREA) for t in T]))
