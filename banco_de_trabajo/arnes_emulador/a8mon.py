"""Arnés sobre el monitor de Atari800 7.2.1 (AppImage de Tony).
Guion: in F0 F1 joy trig start | shot F nombre | mem F addr len fichero | end F
joy: 1 arriba 2 abajo 4 izq 8 der (se suman). Cuadros contados desde el arranque del emulador."""
import subprocess, os, sys, re, tempfile
EMU='/home/claude/tony_tools/squashfs-root/usr/bin/atari800'
POKEIN=False
MEMLATE=False
POKEFROM=40
def parse_script(path):
    ev=[];shots=[];mems=[];end=0
    for ln in open(path):
        p=ln.split('#')[0].split()
        if not p: continue
        if p[0]=='in': ev.append((int(p[1]),int(p[2]),int(p[3]),int(p[4]),int(p[5]) if len(p)>5 else 0))
        elif p[0]=='shot': shots.append((int(p[1]),p[2]))
        elif p[0]=='mem': mems.append((int(p[1]),int(p[2],16),int(p[3]),p[4]))
        elif p[0]=='end': end=int(p[1])
        elif p[0]=='poke': mems.append((int(p[1]),int(p[2],16),-1,' '.join(p[3:])))
    return ev,shots,mems,end
def run(prog,script,outdir='.',extra=()):
    ev,shots,mems,end=parse_script(script)
    import gzip
    pbname=tempfile.mktemp(suffix='.inp.gz'); pb=gzip.open(pbname,'wt')
    pb.write("Atari800 event recording, version: 1\n107705\n")
    for f in range(end+50):
        joy=0;tr=0;st=0
        for a,b,j,t,s in ev:
            if a<=f<b: joy|=j;tr|=t;st|=s
        port=0xF0|(~joy&0xF)
        pb.write(f"-1 0 {6 if st else 7} {port} 255 {0 if tr else 1} 1 1 1 \n00000000 \n")
    pb.close()
    cmds=[];tags=[]
    def c(s,tag=None): cmds.append(s); tags.append(tag)
    todo={}
    for f,n in shots: todo.setdefault(f,[]).append(('shot',n))
    for f,a,l,n in mems: todo.setdefault(f,[]).append(('mem',a,l,n))
    tmpd=tempfile.mkdtemp()
    frame=-1
    # avanzar: alternar BLINE 9 / BLINE 8 => cada par = un cuadro (frame se cuenta en la línea 8)
    last=None
    for f in range(0,end+1):
        c('BLINE 7'); c('CONT'); c('BLINE 8'); c('CONT')
        if POKEIN:
            joy=0;tr=0
            for a,b,j,t,s_ in ev:
                if a<=f<b: joy|=j;tr|=t
            cur=(0xF&~joy,0 if tr else 1)
            if cur!=last and f>=POKEFROM: c(f'C 0600 {cur[0]:02X} {cur[1]:02X}'); last=cur
        if f in todo:
            for t in todo[f]:
                if t[0]=='mem' and t[2]<0:
                    c(f'C {t[1]:04X} {t[3]}')
                elif t[0]=='mem':
                    if MEMLATE: c('BLINE 200'); c('CONT')
                    fn=os.path.join(outdir,t[3]); c(f'WRITE {t[1]:04X} {t[1]+t[2]-1:04X} {fn}')
                else:
                    memf=os.path.join(tmpd,f'm{f}.bin'); c(f'WRITE 0000 BFFF {memf}'); c(f'WRITE E000 E3FF {memf}.e0')
                    c('ANTIC',('antic0',t[1],memf))
                    for y in range(8,248):
                        c(f'BLINE {y}'); c('CONT'); c('GTIA',('gtia',t[1],y)); c('ANTIC',('antic',t[1],y))
                    memf2=os.path.join(tmpd,f'm{f}b.bin'); c(f'WRITE 0000 BFFF {memf2}')
                    c('BLINE 250'); c('CONT')
    c('QUIT')
    env=dict(os.environ,SDL_VIDEODRIVER='dummy',SDL_AUDIODRIVER='dummy')
    args=[EMU,'-xl','-xl-rev','altirra','-nobasic','-nosound','-ntsc','-playback',pbname,'-playbacknoexit','-monitor',*extra,'-run',prog]
    p=subprocess.run(args,input='\n'.join(cmds)+'\n',capture_output=True,text=True,env=env,timeout=3600)
    out=p.stdout
    parts=out.split('\n> ')
    # la primera parte es el arranque; cada comando produce una parte
    res=parts[1:]
    return cmds,tags,res,tmpd
def regs(txt):
    return {k:int(v,16) for k,v in re.findall(r'([A-Z]+[0-9]?)=\s*([0-9A-F]{2,4})',txt)}
