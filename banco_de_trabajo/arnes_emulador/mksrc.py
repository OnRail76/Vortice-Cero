"""Genera fuente ca65 reensamblable desde el XEX (mismas direcciones)."""
import sys; sys.path.insert(0,'/home/claude/scripts')
from dis6502 import *
HW={}
for ln in open('/home/claude/wb/banco_de_trabajo_atari8bits/plantilla/hw.inc'):
    p=ln.split(';')[0].split('=')
    if len(p)==2: HW[int(p[1].strip()[1:],16)]=p[0].strip()
HW.update({0xD01E:'HITCLR',0xD00D:'GRAFP0',0xD00E:'GRAFP1',0xD00F:'GRAFP2',0xD010:'TRIG0',0xD011:'GRAFM',0xD20E:'IRQEN',0xD40E:'NMIEN',0xD40F:'NMIRES',0xD404:'HSCROL',0xD02C:'P0PF_'})
# lecturas de colisión en las mismas direcciones que escritura: usar nombres de escritura (vale igual)
def build(xex,out,cfg,entries):
    mem,segs=load_xex(xex)
    code,starts,jt=trace(mem,entries)
    loaded=set(mem)
    refs=set()
    for pc in starts:
        t,n,m,v,b=fmt(mem,pc,{})
        if m in('abs','abx','aby','ind') and v in loaded: refs.add(v)
        if m=='rel': refs.add((pc+2+((v^0x80)-0x80))&0xffff)
    labels={}
    inner={}
    for a in refs:
        if a in code and a not in starts:
            s=max(x for x in starts if x<a); inner[a]=(s,a-s)
        else: labels[a]=('L_' if a in starts else 'D_')+f'{a:04X}'
    for s,k in inner.values(): labels.setdefault(s,'L_'+f'{s:04X}')
    for e in entries: labels[e]='L_'+f'{e:04X}'
    def L(a):
        if a in inner: s,k=inner[a]; return f"{labels[s]}+{k}"
        if a in labels: return labels[a]
        if a in HW: return HW[a]
        return f"${a:04X}"
    o=['; Vórtice Cero - fuente recuperada del XEX 14 (desensamblado)','; Se reensambla byte a byte idéntico al original.','']
    for a,nme in sorted(HW.items()): o.append(f"{nme:9s}= ${a:04X}")
    o.append('')
    cf=['MEMORY {']; sg=['SEGMENTS {']
    for i,(s,e) in enumerate(segs):
        seg=f"B{i:02d}"
        cf.append(f'  M{i:02d}: start=${s:04X}, size=${e-s+1:04X}, file="%O.{seg}";')
        sg.append(f'  {seg}: load=M{i:02d}, type=rw;')
        o.append(f'\n.segment "{seg}"   ; ${s:04X}-${e:04X}')
        a=s
        while a<=e:
            if a in labels: o.append(f"{labels[a]}:")
            if a in starts:
                t,n,m,v,b=fmt(mem,a,{})
                mn=t.split()[0]
                if m=='rel': op=L((a+2+((v^0x80)-0x80))&0xffff)
                elif m=='imm': op=f"#${v:02X}"
                elif m in('zp','zpx','zpy','izx','izy'):
                    z=f"${v:02X}"; op={'zp':z,'zpx':z+',x','zpy':z+',y','izx':f'({z},x)','izy':f'({z}),y'}[m]
                elif m in('abs','abx','aby','ind'):
                    x=L(v)
                    if v<0x100: x='a:'+x
                    op={'abs':x,'abx':x+',x','aby':x+',y','ind':f'({x})'}[m]
                elif m=='acc': op='a'
                else: op=''
                o.append(f"        {mn} {op}".rstrip()+f"{'':4s}; {a:04X}")
                a+=n
            else:
                bs=[]
                while a<=e and a not in starts and len(bs)<16 and (not bs or a not in labels):
                    bs.append(mem[a]); a+=1
                o.append("        .byte "+",".join(f"${x:02X}" for x in bs))
    cf.append('}'); sg.append('}')
    open(out,'w').write('\n'.join(o)+'\n')
    open(cfg,'w').write('\n'.join(cf+sg)+'\n')
    return segs
if __name__=='__main__':
    segs=build(sys.argv[1],sys.argv[2],sys.argv[3],[0x2000,0x2C45])
    open(sys.argv[3]+'.segs','w').write('\n'.join(f"{s:04X} {e:04X}" for s,e in segs))
