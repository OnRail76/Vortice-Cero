#!/usr/bin/env python3
"""Une los bloques que genera ld65 (salida.Bnn) en un .xex con el mismo orden de bloques."""
import sys
cfg,base,out=sys.argv[1:4]
segs=[tuple(int(x,16) for x in l.split()) for l in open(cfg+'.segs') if l.strip()]
d=bytearray(b'\xff\xff')
for i,(s,e) in enumerate(segs):
    b=open(f"{base}.B{i:02d}",'rb').read()
    assert len(b)==e-s+1,(i,len(b))
    d+=bytes([s&255,s>>8,e&255,e>>8])+b
open(out,'wb').write(d)
