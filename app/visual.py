"""Conservative pixel-level recognizer for simple horizontal flow diagrams.
It recognizes saturated rectangular node outlines, reads node text by OCR, and
validates dark arrows in gaps using component shape and arrowhead orientation.
It intentionally declines complex, monochrome, curved, or ambiguous graphs.
"""
import re
import numpy as np
from PIL import Image

def horizontal_flow(image, region):
    import cv2
    import pytesseract
    w,h=image.size
    x0,y0,x1,y1=[int(v*(w if i%2==0 else h)) for i,v in enumerate(region)]
    crop=image.crop((x0,y0,x1,y1)); a=np.asarray(crop).astype('int16'); H,W=a.shape[:2]
    if min(H,W)<60:return None
    sat=((a.max(2)-a.min(2)>50)&(a.mean(2)<180)).astype('uint8')*255
    contours,_=cv2.findContours(sat,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
    nodes=[]
    for c in contours:
        x,y,ww,hh=cv2.boundingRect(c)
        if not (.08*W<ww<.48*W and .12*H<hh<.9*H and 1.2<ww/hh<5):continue
        if cv2.contourArea(c)/(ww*hh)<.65:continue
        nodes.append((x,y,ww,hh))
    nodes.sort()
    if not 2<=len(nodes)<=8:return None
    centers=[y+hh/2 for x,y,ww,hh in nodes]
    if max(centers)-min(centers)>.12*min(n[3] for n in nodes):return None
    labels=[]
    for x,y,ww,hh in nodes:
        margin=max(4,int(min(ww,hh)*.10))
        sub=crop.crop((x+margin,y+margin,x+ww-margin,y+hh-margin))
        d=pytesseract.image_to_data(sub,config='--psm 7',output_type=pytesseract.Output.DICT,timeout=15)
        words=[s.strip() for s,c in zip(d['text'],d['conf']) if s.strip() and float(c)>=65]
        label=' '.join(words)
        if not label or not re.fullmatch(r'[\w][\w .&/()-]{0,70}',label):return None
        labels.append(label)
    if len(set(s.lower() for s in labels))!=len(labels):return None
    edges=[]
    dark=(a.max(2)<110)&(a.max(2)-a.min(2)<45)
    for i,(left,right) in enumerate(zip(nodes,nodes[1:])):
        lx,ly,lw,lh=left;rx,ry,rw,rh=right;gap=rx-(lx+lw)
        if gap<12:return None
        cy=int((centers[i]+centers[i+1])/2); margin=max(8,int(min(lh,rh)*.27))
        segment=dark[max(0,cy-margin):min(H,cy+margin+1),lx+lw:rx].astype('uint8')
        count,_,stats,_=cv2.connectedComponentsWithStats(segment)
        comps=[s for s in stats[1:] if s[2]>.55*gap and s[3]>=4]
        if len(comps)!=1:return None
        cx,yy,cw,ch,area=comps[0]; comp=segment[yy:yy+ch,cx:cx+cw]
        heights=comp.sum(axis=0); third=max(2,cw//3)
        # A horizontal shaft is thin; arrowhead is substantially taller at one end.
        lpeak=int(heights[:third].max());rpeak=int(heights[-third:].max());mid=int(np.median(heights[third:-third])) if cw>2*third else 0
        if mid<1 or max(lpeak,rpeak)<max(5,mid*1.8) or max(lpeak,rpeak)<1.5*max(1,min(lpeak,rpeak)):return None
        edges.append((labels[i],labels[i+1]) if rpeak>lpeak else (labels[i+1],labels[i]))
    # Only a single directed chain (no fork / mixed orientation) is returned.
    sources=[s for s in labels if s not in {b for a,b in edges}]
    if len(sources)!=1:return None
    path=[sources[0]]
    while len(path)<len(labels):
        nxt=[b for a,b in edges if a==path[-1] and b not in path]
        if len(nxt)!=1:return None
        path.append(nxt[0])
    return {'path':path,'edges':edges}
