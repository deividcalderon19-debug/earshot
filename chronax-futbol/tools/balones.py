"""Texturas equirectangulares de los balones (2048 × 1024) y relieve de costuras.

  azteca   Se obtiene de una fotografía real del balón de 1986: se ajusta la orientación de sus costuras y se completa la cara oculta con la simetría del icosaedro.
  loxus    Recreación esquemática: círculos unidos por líneas, azul y blanco, según las descripciones publicadas. No copia el diseño comercial.
  clasico  Balón genérico de pentágonos y hexágonos, sin marca."""
import cv2, numpy as np, pathlib, itertools
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
R=pathlib.Path(__file__).resolve().parent.parent; W,H=2048,1024; f=(1+5**.5)/2; un=lambda v:v/np.linalg.norm(v,axis=-1,keepdims=True)
P12=un(np.array([p for a,b in itertools.product((-1,1),(-f,f)) for p in ((0,a,b),(a,b,0),(b,0,a))],float))                      # centros de pentágono
P20=un(np.array([un(P12[[i,j,k]].sum(0)) for i,j,k in itertools.combinations(range(12),3) if min(P12[i]@P12[j],P12[j]@P12[k],P12[i]@P12[k])>.4]))
# vértices del icosaedro truncado
V=[]
for i,j in itertools.permutations(range(12),2):
    if P12[i]@P12[j]>.4: V.append((i,j,un(P12[i]*2+P12[j])))
def giros():
    """Las 60 rotaciones del icosaedro."""
    G=[]; a=P12[0]; b=next(p for p in P12 if .4<p@a<.9); B0=np.stack([a,un(np.cross(a,b)),np.cross(a,un(np.cross(a,b)))],1)
    for p in P12:
        for q in P12:
            if .4<p@q<.9: B=np.stack([p,un(np.cross(p,q)),np.cross(p,un(np.cross(p,q)))],1); G.append(B@B0.T)
    return np.array(G)
u,v=np.meshgrid((np.arange(W)+.5)/W,(np.arange(H)+.5)/H); lo,la=u*2*np.pi,(.5-v)*np.pi; D=np.stack([-np.cos(la)*np.cos(lo),np.sin(la),np.cos(la)*np.sin(lo)],-1).astype(np.float32)  # misma convención que SphereGeometry
def paneles():
    k=np.concatenate([D@P12.T*1.0,D@P20.T*1.0],-1); # distancia angular corregida: el pentágono abarca menos que el hexágono
    c=np.concatenate([np.arccos(np.clip(D@P12.T,-1,1))/.3484,np.arccos(np.clip(D@P20.T,-1,1))/.4131],-1); o=np.partition(c,1,-1); ar=np.argmin(c,-1); return ar,o[...,1]-o[...,0]
AR,BO=paneles()
def costura(): s=np.clip(BO/.055,0,1); s=s*s*(3-2*s); cv2.imwrite(str(R/"public/tex/balon_r.jpg"),cv2.GaussianBlur((s*255).astype(np.uint8),(0,0),.8),[1,94])
def proy(p,q):
    z=q[...,2]; return np.stack([p[4]+p[6]*q[...,0]/(p[3]-z),p[5]-p[6]*q[...,1]/(p[3]-z)],-1)
def azteca():
    im=cv2.imread(str(R/"fuentes/fotos/azt_ball.jpg")); e=im.shape[1]/1280
    px=np.array([(632,273),(845,415),(770,660),(512,665),(432,415),(630,97),(1035,395),(910,870),(380,885),(205,398)],float)
    i=0; vs=[(j,x) for a,j,x in V if a==i]; ej=P12[i]; t=un(np.cross(ej,[.1,.2,.97])); s=np.cross(ej,t); vs.sort(key=lambda q:-np.arctan2(q[1]@s,q[1]@t)); m=np.array([x for _,x in vs]+[un(P12[j]*2+ej) for j,_ in vs])
    mejor=None
    for k in range(5):
        w=np.concatenate([np.roll(m[:5],k,0),np.roll(m[5:],k,0)])
        for si in (1,):
            r0,_=Ro.align_vectors(np.column_stack([(px[:,0]-640)/640,(640-px[:,1])/640,np.sqrt(np.clip(1-((px-640)/640)**2@[1,1],.02,1))]),w)
            g=least_squares(lambda p:(proy(p,Ro.from_rotvec(p[:3]).apply(w))-px).ravel(),[*r0.as_rotvec(),6,640,645,620*5.9],x_scale=[.1,.1,.1,1,10,10,500])
            if mejor is None or g.cost<mejor.cost: mejor=g
    p=mejor.x; print("ajuste azteca: error medio",np.sqrt(2*mejor.cost/len(px)).round(2),"px; distancia",p[3].round(2)); Q=Ro.from_rotvec(p[:3]).as_matrix()
    hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV); rojo=((hsv[...,1]>90)&(hsv[...,2]>70)&((hsv[...,0]>150)|(hsv[...,0]<12))).astype(np.uint8); rojo=cv2.dilate(cv2.morphologyEx(rojo,cv2.MORPH_OPEN,np.ones((2,2))),np.ones((9,9))); brillo=cv2.dilate((im.min(2)>250).astype(np.uint8),np.ones((9,9))); xx,yy=np.meshgrid(np.arange(im.shape[1]),np.arange(im.shape[0])); brillo[(xx-640*e)**2+(yy-640*e)**2>(560*e)**2]=0
    letras=np.zeros_like(rojo); [cv2.rectangle(letras,tuple(int(q*e) for q in a),tuple(int(q*e) for q in b),1,-1) for a,b in (((452,366),(812,458)),((536,500),(722,566)))]
    lim=cv2.inpaint(im,cv2.bitwise_or(cv2.bitwise_or(rojo,brillo),letras),9,cv2.INPAINT_TELEA); sal=np.zeros((H,W,3),np.uint8); GS=giros()
    # cada panel completo sale del panel del mismo tipo que mejor mira a la cámara: así los trazos de la greca no se cortan
    for ps,b0 in ((P12,0),(P20,12)):
        obj=ps[np.argmax((ps@Q.T)[:,2])]
        for n,c in enumerate(ps):
            G=next(G for G in GS if (G@c)@obj>.9999); m=AR==b0+n; q=D[m]@G.T.astype(np.float32)@Q.T.astype(np.float32); xy=(proy(p,q)*e).astype(np.float32); sal[m]=np.concatenate([cv2.remap(lim,z[None,:,0],z[None,:,1],cv2.INTER_LANCZOS4)[0] for z in np.array_split(xy,len(xy)//30000+1)])
    # iluminación pareja y textos en su sitio
    q=D@Q.T.astype(np.float32); xy=(proy(p,q)*e).astype(np.float32); o=cv2.remap(im,xy[...,0],xy[...,1],cv2.INTER_LANCZOS4); tm=cv2.remap(cv2.GaussianBlur(cv2.bitwise_or(rojo,letras).astype(np.float32),(0,0),2),xy[...,0],xy[...,1],cv2.INTER_LINEAR)*(q[...,2]>.35)*(AR<12)
    sal=(sal*(1-tm[...,None])+o*tm[...,None]).clip(0,255).astype(np.uint8)
    print("cuaternión que pone de frente la cara fotografiada:",Ro.from_matrix(Q).as_quat().round(4).tolist())
    cv2.imwrite(str(R/"public/tex/balon_azteca.jpg"),sal,[1,93])
def clasico():
    n=AR<12; t=np.where(n[...,None],np.array([26,24,22]),np.array([232,238,240])).astype(np.float32); s=np.clip(BO/.05,0,1)[...,None]; t=t*(.45+.55*s); cv2.imwrite(str(R/"public/tex/balon_clasico.jpg"),cv2.GaussianBlur(t,(0,0),.7).astype(np.uint8),[1,92])
def loxus():
    B=np.array([244,242,238],np.float32); azul,azul2,oro=np.array([140,62,16],np.float32),np.array([196,120,36],np.float32),np.array([60,150,205],np.float32); t=np.tile(B,(H,W,1)); aa=lambda x,w=.006: np.clip(.5-x/w,0,1)[...,None]
    ang=np.arccos(np.clip(D@P12.T,-1,1)); a=ang.min(-1)
    for i,j in itertools.combinations(range(12),2):
        if P12[i]@P12[j]>.4:
            n=un(np.cross(P12[i],P12[j])); d=np.abs(np.arcsin(np.clip(D@n,-1,1))); m=(D@P12[i]>.5)&(D@P12[j]>.5); 
            for off,c in ((.030,azul),(.011,B)): k=aa(d-off)*m[...,None]; t=t*(1-k)+c*k
    for r,c in ((.335,azul),(.318,B),(.300,azul),(.205,azul2),(.190,B),(.176,azul),(.085,B),(.070,azul2)): k=aa(a-r); t=t*(1-k)+c*k
    cv2.imwrite(str(R/"public/tex/balon_loxus.jpg"),t.clip(0,255).astype(np.uint8),[1,93])
costura(); clasico(); loxus(); azteca()
