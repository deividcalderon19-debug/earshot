"""Proyecta las fotografías reales de las camisetas de 1998 y 2026 sobre el plano canónico del modelo (x -.55…+.55, y -.05…1.05).
La esquina inferior izquierda de la camiseta de 1998 está tapada en la fotografía por otra prenda: se completa por simetría con la mitad visible.
  python tools/camiseta.py   →  public/tex/j98.jpg, public/tex/j26.jpg"""
import cv2, numpy as np, pathlib
from scipy.interpolate import RBFInterpolator
R=pathlib.Path(__file__).resolve().parent.parent; L=2048; E=L/900
def deforma(img, pares, suav=0.):
    a=np.array(pares,float); src,dst=a[:,:2],a[:,2:]
    f=RBFInterpolator(dst,src,kernel="thin_plate_spline",smoothing=suav); n=129; g=np.linspace(0,900,n); X,Y=np.meshgrid(g,g)
    q=f(np.stack([X.ravel(),Y.ravel()],1)).reshape(n,n,2).astype(np.float32); m=cv2.resize(q,(L,L),interpolation=cv2.INTER_CUBIC); return cv2.remap(img,m[...,0],m[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def silueta(lado=1):
    """Máscara de la prenda vista de frente (lado=1) o por la espalda (lado=-1), en el plano canónico."""
    import trimesh; m=trimesh.load(str(R/"public/modelos/camiseta.glb"),force="mesh",process=False); v=m.vertices*[lado,1,lado]; q=np.stack([(v[:,0]+.55)/1.1,(1.05-v[:,1])/1.1],1)*L*16; im=np.zeros((L,L),np.uint8)
    for t in q[m.faces].astype(np.int32): cv2.fillConvexPoly(im,t,255,shift=4)
    return im
def extiende(t,mk):
    """Prolonga el color del borde hacia fuera de la prenda, para que los costados del modelo no reciban el fondo de la foto."""
    k=(mk==0).astype(np.uint8); _,l=cv2.distanceTransformWithLabels(k,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); ys,xs=np.nonzero(k==0); m=np.zeros(l.max()+1,np.int64); m[l[ys,xs]]=np.arange(len(ys)); i=m[l]; e=t[ys[i],xs[i]]; b=cv2.GaussianBlur(e,(0,0),9); a=cv2.GaussianBlur((k*255).astype(np.uint8),(0,0),3)[...,None]/255.; return (t*(1-a)+b*a).astype(np.uint8)
def limpia(t,k=7,u=22):
    """Quita las motas blancas del cristal de la vitrina."""
    m=cv2.medianBlur(t,k); d=(t.astype(int)-m).max(2); w=cv2.GaussianBlur((d>u).astype(np.float32),(0,0),1.2).clip(0,1)[...,None]; return (t*(1-w)+m*w).astype(np.uint8)
Y=lambda y:175+(y-480)*.783
def j98():
    im=cv2.imread(str(R/"fuentes/fotos/j98.jpg")); s=im.shape[1]/1000
    p=[(395,330,322,62),(680,325,590,62),(450,272,362,48),(620,270,549,48),(518,432,455,145),(437,428,378,143),(640,438,540,145),
     (180,402,160,137),(893,422,745,136),(290,362,245,92),(792,384,660,86),
     (128,756,88,366),(188,803,178,394),(234,808,236,408),(985,784,814,370),(888,850,684,416),(152,560,120,250),(948,585,785,255),
     (285,868,242,Y(868)),(795,890,658,Y(890)),(778,1000,652,Y(1000)),(770,1080,650,Y(1080)),(752,1160,654,Y(1160)),(748,1225,658,845),
     (505,700,455,Y(700)),(505,560,455,Y(560)),(510,900,455,Y(900)),(530,1000,455,Y(1000)),(542,1080,455,Y(1080)),(542,1135,455,836),(605,1185,520,838),(680,1220,590,843),
     (345,690,306,Y(690)),(700,690,610,Y(690)),(300,1000,250,Y(1000)),(330,1130,250,Y(1130)),(300,1225,238,835)]
    q=[(x*s,y*s,u,v) for x,y,u,v in p]; t=deforma(im,q,1.)
    mk=np.zeros(im.shape[:2],np.float32); poly=np.array([(0,800),(150,815),(225,850),(330,890),(415,935),(436,1000),(445,1150),(470,1300),(470,1500),(0,1500)],np.float32)*s; cv2.fillPoly(mk,[poly.astype(np.int32)],1.); mk=cv2.dilate(mk,np.ones((25,25)))
    tm=deforma(cv2.merge([mk]*3),q,1.)[...,0]; tm=cv2.GaussianBlur((tm>.4).astype(np.float32),(0,0),9); esp=np.roll(t[:,::-1],int(round(10*E)),1); t=np.clip(t*(1-tm[...,None])+esp*tm[...,None],0,255).astype(np.uint8)
    t=limpia(t); g=np.linspace(0,1,L)[:,None,None]; w=np.clip((g-.62)/.2,0,1)*.55; t=np.clip(t*(1-w)+limpia(cv2.bilateralFilter(t,9,40,7),9,10)*w,0,255).astype(np.uint8)
    return extiende(t,cv2.erode(silueta(1),np.ones((27,27))))
def j26():
    im=cv2.imread(str(R/"fuentes/fotos/j26.jpg")); k=.775; A=lambda x,y:(422+x/k,925+y/k)
    # la estampa pegada con cinta sobre la espalda se sustituye por el mismo anillo del estampado, girado 18° en torno a su centro
    c=A(718,848); g=cv2.warpAffine(im,cv2.getRotationMatrix2D(c,18,1),(im.shape[1],im.shape[0]),flags=cv2.INTER_CUBIC); q=np.array([A(612,222),A(756,228),A(746,382),A(606,382)],np.int32); m=np.zeros(im.shape[:2],np.uint8); cv2.fillConvexPoly(m,q,255); x,y,w,h=cv2.boundingRect(q); im=cv2.seamlessClone(g,im,m,(x+w//2,y+h//2),cv2.NORMAL_CLONE)
    Z=lambda y:50+(y-120)*.571
    p=[(510,142,350,52),(860,132,545,50),(690,108,455,62),(400,215,262,88),(205,395,160,142),(1040,205,648,90),(1150,300,740,138),
     (120,570,120,260),(48,770,90,372),(330,836,232,416),(1215,500,784,250),(1230,694,812,364),(1077,742,668,406),(690,250,455,Z(250)),
     (700,600,455,Z(600)),(718,848,455,Z(848)),(725,1200,455,Z(1200)),(735,1500,455,Z(1500)),(345,900,242,Z(900)),(308,1100,242,Z(1100)),(302,1500,240,Z(1500)),
     (1078,860,652,Z(860)),(1085,1000,644,Z(1000)),(1080,1200,654,Z(1200)),(1060,1350,655,Z(1350)),(996,1508,658,846),(470,850,316,Z(850)),(940,850,582,Z(850))]
    t=deforma(im,[(*A(x,y),u,v) for x,y,u,v in p],1.); return extiende(t,cv2.erode(silueta(-1),np.ones((37,37))))
def guarda(k,t): cv2.imwrite(str(R/f"public/tex/{k}.jpg"),t,[1,92]); print(k,t.shape)
if __name__=="__main__":
    import sys
    for k in sys.argv[1:] or ["j98","j26"]: guarda(k,globals()[k]())
