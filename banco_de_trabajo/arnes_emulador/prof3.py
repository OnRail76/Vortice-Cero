import sys,subprocess,os,re
EMU='/home/claude/tony_tools/squashfs-root/usr/bin/atari800'
prog=sys.argv[1]; start=int(sys.argv[2]); pts=[int(x,16) for x in sys.argv[3].split(',')]; loops=int(sys.argv[4])
cmds=[];last=None
for f in range(start):
    cmds+=['BLINE 7','CONT','BLINE 8','CONT']
    j=15;t=1
    if 150<=f<154 or 160<=f<164: j=13
    if 175<=f<180 or 230<=f<236: t=0
    if f>=300: t=0 if f%10<5 else 1
    if (j,t)!=last and f>=40: cmds.append(f'C 0600 {j:02X} {t:02X}'); last=(j,t)
cmds+=['BLINE 2000']
for l in range(loops):
    for p in pts: cmds+=[f'BPC {p:04X}','CONT']
cmds+=['QUIT']
env=dict(os.environ,SDL_VIDEODRIVER='dummy',SDL_AUDIODRIVER='dummy')
o=subprocess.run([EMU,'-xl','-xl-rev','altirra','-nobasic','-nosound','-ntsc','-monitor','-run',prog],input='\n'.join(cmds)+'\n',capture_output=True,text=True,env=env,timeout=500).stdout
hits=re.findall(r'\(breakpoint at ([0-9A-F]+)\)\n\s*(\d+)\s+(\d+)',o)
prev=None; tot={}
for a,y,x in hits:
    y=int(y)
    d=None if prev is None else (y-prev)%262
    if d is not None: tot.setdefault(a,[]).append(d)
    prev=y
for a in tot: print(a,'líneas desde el punto anterior: media %.1f máx %d'%(sum(tot[a])/len(tot[a]),max(tot[a])))
