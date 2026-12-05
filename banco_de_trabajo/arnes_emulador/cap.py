import sys,pickle,os; sys.path.insert(0,'/home/claude/scripts'); import a8mon,a8render
prog,script,outdir=sys.argv[1:4]
if len(sys.argv)>4 and sys.argv[4]=='poke': a8mon.POKEIN=True
cmds,tags,res,t=a8mon.run(prog,script,outdir)
names=sorted({tg[1] for tg in tags if tg and tg[0]=='antic0'})
pickle.dump((cmds,tags,res,t),open(os.path.join(outdir,'last.pk'),'wb'))
for n in names:
    img,mem,lines,dl=a8render.from_run(cmds,tags,res,n)
    img.crop((64,0,448,240)).resize((768,480)).save(os.path.join(outdir,n+'.png'))
print('ok',names)
