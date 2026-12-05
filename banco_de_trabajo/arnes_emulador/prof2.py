"""Línea del barrido en la que el bucle principal llega a la espera (trabajo terminado), cuadro a cuadro."""
import sys,subprocess,os,re
EMU='/home/claude/tony_tools/squashfs-root/usr/bin/atari800'
prog,addr,start,n=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])

cmds=[];last=None
for f in range(start):
    cmds+=['BLINE 7','CONT','BLINE 8','CONT']
    j=15;t=1
    if 150<=f<154 or 160<=f<164: j=13
    if 175<=f<180 or 230<=f<236: t=0
    if f>=300:
        t=0 if f%16<8 else 1
    if (j,t)!=last and f>=40: cmds.append(f'C 0600 {j:02X} {t:02X}'); last=(j,t)
cmds+=['BLINE 2000']
for i in range(n): cmds+=[f'BPC {addr}','CONT','BPC 0000','BLINE 10','CONT','BLINE 2000']
cmds+=['QUIT']
env=dict(os.environ,SDL_VIDEODRIVER='dummy',SDL_AUDIODRIVER='dummy')
o=subprocess.run([EMU,'-xl','-xl-rev','altirra','-nobasic','-nosound','-ntsc','-monitor','-run',prog],input='\n'.join(cmds)+'\n',capture_output=True,text=True,env=env).stdout
ys=[int(y) for y in re.findall(r'\(breakpoint at [0-9A-F]+\)\n\s*(\d+)\s',o)]
print('líneas al acabar:',ys)
print('máx',max(ys),'(el cuadro tiene 262; >=248 = se pasa de la VBI)')
