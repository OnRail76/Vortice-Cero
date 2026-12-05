"""Reconstruye un cuadro a partir de memoria + registros GTIA/ANTIC por línea (a8mon)."""
import sys, re
sys.path.insert(0,'/home/claude/scripts')
from PIL import Image
PAL=open('/home/claude/wb/banco_de_trabajo_atari8bits/graficos/pal.bin','rb').read()
def rgb(c): c&=0xFE; return tuple(PAL[c*3:c*3+3])
def regs(txt): return {k:int(v,16) for k,v in re.findall(r'([A-Z]+[0-9]?)=\s*([0-9A-F]{2,4})',txt)}
MODEH={2:8,3:10,4:8,5:16,6:8,7:16,8:8,9:4,10:4,11:2,12:1,13:2,14:1,15:1}
MODEB={2:40,3:40,4:40,5:40,6:20,7:20,8:10,9:10,10:20,11:20,12:20,13:40,14:40,15:40}
def walk_dl(mem,start,vsc_by_line):
    """Devuelve por línea (8..247): (modo, dir. de datos, fila dentro del modo, hscrol?, info) o None."""
    out={}; pc=start; y=8; lms=0; guard=0
    while y<248 and guard<400:
        guard+=1
        ins=mem[pc]; pc=(pc&0xFC00)|((pc+1)&0x3FF)
        m=ins&15
        if m==0:
            n=((ins>>4)&7)+1
            for k in range(n):
                out[y]=('blank',0,0,0,ins); y+=1
            continue
        if m==1:
            a=mem[pc]|mem[pc+1]<<8
            if ins&0x40:  # JVB
                for k in range(y,248): out[k]=('blank',0,0,0,ins)
                break
            pc=a; out[y]=('blank',0,0,0,ins); y+=1; continue
        if ins&0x40:
            lms=mem[pc]|mem[pc+1]<<8; pc+=2
        h=MODEH[m]
        for r in range(h):
            if y>=248: break
            out[y]=(m,lms,r,ins&0x10,ins); y+=1
        lms=(lms&0xF000)|((lms+MODEB[m]*(2 if False else 1))&0xFFF)  # avanza una fila (ancho normal)
    return out
def render(mem,lines,dlstart,scale=2,pmem=None):
    pmem=pmem or mem
    W=460
    img=Image.new('RGB',(W,240))
    px=img.load()
    dl=walk_dl(mem,dlstart,None)
    for y in range(8,248):
        g=lines[y]['g']; a=lines[y]['a']
        dma=a.get('DMACTL',0); chb=a.get('CHBASE',0)<<8; cha=a.get('CHACTL',0)
        bk=g['COLBK']; pf=[g['COLPF0'],g['COLPF1'],g['COLPF2'],g['COLPF3']]
        width=dma&3
        row=[('bk',bk)]*W
        e=dl.get(y)
        # ancho de campo en color clocks
        x0,x1={0:(0,0),1:(64,192),2:(48,208),3:(32,224)}[width]
        if e and e[0]!='blank' and width:
            m,addr,r,hs,ins=e
            nb=MODEB[m]*(x1-x0)//160
            if width==3: nb=MODEB[m]*192//160
            # bytes empiezan en x0
            for cc in range(x0,x1):
                rel=cc-x0
                col=None
                if m in (2,3,4,5):
                    ci=rel//4; ch=mem[(addr+ci)&0xFFFF]
                    rr=r if m!=5 else r//2
                    if m==3: rr=r%8
                    if cha&4: rr=7-rr
                    base=chb&0xFC00
                    b=mem[(base+(ch&0x7F)*8+rr)&0xFFFF]
                    if m in(2,3):
                        sub=(rel%4)*2
                        bits=[(b>>(7-sub))&1,(b>>(6-sub))&1]
                        inv=(ch&0x80) and (cha&2)
                        cols=[]
                        for bt in bits:
                            if inv: bt^=1
                            cols.append(((pf[1]&0x0F)|(pf[2]&0xF0)) if bt else pf[2])
                        # fondo fuera del campo = COLBK; dentro, PF2
                        for k2,cv in enumerate(cols): row[cc*2+k2-0 if cc*2+k2<W else W-1]=('pf2' if cv==pf[2] else 'pf1',cv)
                        continue
                    sub=rel%4; v=(b>>(6-2*sub))&3
                    if v==0: col=('bk',bk)
                    elif v==1: col=('pf0',pf[0])
                    elif v==2: col=('pf1',pf[1])
                    else: col=('pf3',pf[3]) if ch&0x80 else ('pf2',pf[2])
                elif m in (6,7):
                    ci=rel//8; ch=mem[(addr+ci)&0xFFFF]
                    rr=r if m==6 else r//2
                    if cha&4: rr=7-rr
                    b=mem[((chb&0xFE00)+(ch&0x3F)*8+rr)&0xFFFF]
                    bit=(b>>(7-(rel%8)))&1
                    col=('pf%d'%(ch>>6),pf[ch>>6]) if bit else ('bk',bk)
                else:
                    bpp={8:2,9:1,10:2,11:1,12:1,13:2,14:2,15:1}[m]
                    ppb={8:16,9:8,10:8,11:4,12:4,13:2,14:2,15:1}  # color clocks por... (aprox)
                    nbytes=MODEB[m]
                    ccpb=160//nbytes   # color clocks por byte
                    ci=rel//ccpb; b=mem[(addr+ci)&0xFFFF]
                    pix=8//bpp; ccpp=ccpb/pix
                    k=int((rel%ccpb)/ccpp)
                    if m==15:
                        # hires: 2 píxeles por color clock
                        for k2 in range(2):
                            bt=(b>>(7-((rel%4)*2+k2)))&1
                            row[cc*2+k2]=('pf2',(pf[1]&0x0F)|(pf[2]&0xF0)) if bt else ('pf2',pf[2])
                        continue
                    if bpp==1:
                        v=(b>>(7-k))&1; col=('pf0',pf[0]) if v else ('bk',bk)
                    else:
                        v=(b>>(6-2*k))&3
                        col=[('bk',bk),('pf0',pf[0]),('pf1',pf[1]),('pf2',pf[2])][v]
                if col: row[cc*2]=col; row[cc*2+1]=col
        # PMG
        prior=g['PRIOR']
        if dma&0x0C and g.get('GRACTL',0)&3 or dma&0x0C:
            pmb=a.get('PMBASE',0)<<8; single=dma&0x10
            for p in range(4):
                if not (dma&8): break
                if single: d=pmem[((pmb&0xF800)+0x400+p*0x100+y)&0xFFFF]
                else: d=pmem[((pmb&0xFC00)+0x200+p*0x80+y//2)&0xFFFF]
                if not d: continue
                hp=g['HPOSP%d'%p]; sz={0:1,1:2,2:1,3:4}[g['SIZEP%d'%p]&3]
                for bit in range(8):
                    if d&(0x80>>bit):
                        for s in range(sz):
                            cc=hp+bit*sz+s
                            for k2 in range(2):
                                X=cc*2+k2-0
                                if 0<=X<W:
                                    cur=row[X]; c=g['COLPM%d'%p]
                                    if cur[0].startswith('p') and cur[0][1]=='m':
                                        # ya hay jugador: modo OR multicolor
                                        o=int(cur[0][2])
                                        if prior&0x20 and (o^p)==1: row[X]=('pm%d'%min(o,p),cur[1]|c)
                                        continue
                                    if cur[0]=='bk' or prior&1 or not(prior&4):
                                        if cur[0] in('pf0','pf1','pf2','pf3') and prior&4: continue
                                        row[X]=('pm%d'%p,c)
            if dma&4:
                if single: d=pmem[((pmb&0xF800)+0x300+y)&0xFFFF]
                else: d=pmem[((pmb&0xFC00)+0x180+y//2)&0xFFFF]
                for mi in range(4):
                    bits=(d>>(mi*2))&3
                    if not bits: continue
                    hp=g['HPOSM%d'%mi]; sz={0:1,1:2,2:1,3:4}[(g['SIZEM']>>(mi*2))&3]
                    c=pf[3] if prior&0x10 else g['COLPM%d'%mi]
                    for bit in range(2):
                        if bits&(2>>bit):
                            for s in range(sz):
                                cc=hp+bit*sz+s
                                for k2 in range(2):
                                    X=cc*2+k2
                                    if 0<=X<W: row[X]=('m',c)
        for x in range(W): px[x,y-8]=rgb(row[x][1])
    return img
def from_run(cmds,tags,res,name):
    lines={}; memf=None; ant0=None
    for c,tg,r in zip(cmds,tags,res):
        if not tg or tg[1]!=name: continue
        if tg[0]=='antic0': memf=tg[2]; ant0=regs(r)
        elif tg[0]=='gtia': lines.setdefault(tg[2],{})['g']=regs(r)
        elif tg[0]=='antic': lines.setdefault(tg[2],{})['a']=regs(r)
    mem=bytearray(open(memf,'rb').read()+bytes(0x4000))
    import os
    if os.path.exists(memf+'.e0'): mem[0xE000:0xE400]=open(memf+'.e0','rb').read()
    dlstart=mem[0x230]|mem[0x231]<<8
    # si el juego escribe DLIST sin sombra, usar el DLIST de la línea 8 -1
    if not (ant0 and (ant0['DLISTL']|ant0['DLISTH']<<8)-dlstart in range(0,8)):
        dlstart=((ant0['DLISTL']|ant0['DLISTH']<<8)-1)&0xFFFF
    pm=None
    b=memf.replace('.bin','b.bin')
    if os.path.exists(b): pm=bytearray(open(b,'rb').read()+bytes(0x4000))
    return render(mem,lines,dlstart,pmem=pm),mem,lines,dlstart
