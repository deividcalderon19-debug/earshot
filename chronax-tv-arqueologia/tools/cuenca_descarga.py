import requests,numpy as np,cv2,math,json
from concurrent.futures import ThreadPoolExecutor
Z=11; n=2**Z; X=lambda lon:(lon+180)/360*n; Y=lambda lat:(1-math.log(math.tan(math.radians(lat))+1/math.cos(math.radians(lat)))/math.pi)/2*n
x0,x1,y0,y1=int(X(-99.45)),int(X(-98.55)),int(Y(19.85)),int(Y(18.98))
def t(a):
    x,y=a; r=requests.get(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{x}/{y}.png',timeout=30); i=cv2.imdecode(np.frombuffer(r.content,np.uint8),1)[:,:,::-1].astype(np.float32); return a,i[:,:,0]*256+i[:,:,1]+i[:,:,2]/256-32768
W=(x1-x0+1)*256; H=(y1-y0+1)*256; E=np.zeros((H,W),np.float32)
with ThreadPoolExecutor(8) as p:
    for (x,y),h in p.map(t,[(x,y) for x in range(x0,x1+1) for y in range(y0,y1+1)]): E[(y-y0)*256:(y-y0+1)*256,(x-x0)*256:(x-x0+1)*256]=h
np.save('cuenca.npy',E); print(E.shape,E.min(),E.max(),np.percentile(E,[1,5,25,50,75,95]))
json.dump(dict(n=n*256,x0=x0*256,y0=y0*256,w=W,h=H),open('cuenca.json','w')); print(open('cuenca.json').read())
