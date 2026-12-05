import sys,subprocess,os,re,gzip,tempfile
EMU='/home/claude/tony_tools/squashfs-root/usr/bin/atari800'
prog=sys.argv[1]; start=int(sys.argv[2]); pts=[int(x,16) for x in sys.argv[3].split(',')]; loops=int(sys.argv[4])
inp=sys.argv[5] if len(sys.argv)>5 else None
pb=tempfile.mktemp(suffix='.gz'); f=gzip.open(pb,'wt'); f.write("Atari800 event recording, version: 1\n107705\n")
for fr in range(start+600):
    tr=0 if (330<=fr<336) else 1
    if fr>400 and fr%8<2: tr=0
    port=0xF0|(~(4 if (fr//60)%2 else 8)&0xF) if fr>400 else 255
    f.write(f"-1 0 7 {port} 255 {tr} 1 1 1 \n00000000 \n")
f.close()
cmds=[]
for fr in range(start): cmds+=['BLINE 7','CONT','BLINE 8','CONT']
cmds+=['BLINE 2000']
for l in range(loops):
    for p in pts: cmds+=[f'BPC {p:04X}','CONT']
cmds+=['QUIT']
env=dict(os.environ,SDL_VIDEODRIVER='dummy',SDL_AUDIODRIVER='dummy')
o=subprocess.run([EMU,'-xl','-xl-rev','altirra','-nobasic','-nosound','-ntsc','-playback',pb,'-playbacknoexit','-monitor','-run',prog],input='\n'.join(cmds)+'\n',capture_output=True,text=True,env=env).stdout
hits=re.findall(r'\(breakpoint at ([0-9A-F]+)\)\n\s*(\d+)\s+(\d+)',o)
prev=None
for a,y,x in hits:
    y=int(y)
    print(a,y,x, '' if prev is None else f'+{(y-prev)%262}')
    prev=y
