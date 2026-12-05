import sys
OPS={}
def d(op,m,ix): OPS[op]=(m,ix)
tab="""00 BRK imp;01 ORA izx;05 ORA zp;06 ASL zp;08 PHP imp;09 ORA imm;0A ASL acc;0D ORA abs;0E ASL abs;10 BPL rel;11 ORA izy;15 ORA zpx;16 ASL zpx;18 CLC imp;19 ORA aby;1D ORA abx;1E ASL abx;20 JSR abs;21 AND izx;24 BIT zp;25 AND zp;26 ROL zp;28 PLP imp;29 AND imm;2A ROL acc;2C BIT abs;2D AND abs;2E ROL abs;30 BMI rel;31 AND izy;35 AND zpx;36 ROL zpx;38 SEC imp;39 AND aby;3D AND abx;3E ROL abx;40 RTI imp;41 EOR izx;45 EOR zp;46 LSR zp;48 PHA imp;49 EOR imm;4A LSR acc;4C JMP abs;4D EOR abs;4E LSR abs;50 BVC rel;51 EOR izy;55 EOR zpx;56 LSR zpx;58 CLI imp;59 EOR aby;5D EOR abx;5E LSR abx;60 RTS imp;61 ADC izx;65 ADC zp;66 ROR zp;68 PLA imp;69 ADC imm;6A ROR acc;6C JMP ind;6D ADC abs;6E ROR abs;70 BVS rel;71 ADC izy;75 ADC zpx;76 ROR zpx;78 SEI imp;79 ADC aby;7D ADC abx;7E ROR abx;81 STA izx;84 STY zp;85 STA zp;86 STX zp;88 DEY imp;8A TXA imp;8C STY abs;8D STA abs;8E STX abs;90 BCC rel;91 STA izy;94 STY zpx;95 STA zpx;96 STX zpy;98 TYA imp;99 STA aby;9A TXS imp;9D STA abx;A0 LDY imm;A1 LDA izx;A2 LDX imm;A4 LDY zp;A5 LDA zp;A6 LDX zp;A8 TAY imp;A9 LDA imm;AA TAX imp;AC LDY abs;AD LDA abs;AE LDX abs;B0 BCS rel;B1 LDA izy;B4 LDY zpx;B5 LDA zpx;B6 LDX zpy;B8 CLV imp;B9 LDA aby;BA TSX imp;BC LDY abx;BD LDA abx;BE LDX aby;C0 CPY imm;C1 CMP izx;C4 CPY zp;C5 CMP zp;C6 DEC zp;C8 INY imp;C9 CMP imm;CA DEX imp;CC CPY abs;CD CMP abs;CE DEC abs;D0 BNE rel;D1 CMP izy;D5 CMP zpx;D6 DEC zpx;D8 CLD imp;D9 CMP aby;DD CMP abx;DE DEC abx;E0 CPX imm;E1 SBC izx;E4 CPX zp;E5 SBC zp;E6 INC zp;E8 INX imp;E9 SBC imm;EA NOP imp;EC CPX abs;ED SBC abs;EE INC abs;F0 BEQ rel;F1 SBC izy;F5 SBC zpx;F6 INC zpx;F8 SED imp;F9 SBC aby;FD SBC abx;FE INC abx"""
for t in tab.split(';'):
    o,mn,m=t.split(); OPS[int(o,16)]=(mn,m)
LEN={'imp':1,'acc':1,'imm':2,'zp':2,'zpx':2,'zpy':2,'izx':2,'izy':2,'rel':2,'abs':3,'abx':3,'aby':3,'ind':3}
def load_xex(fn):
    d=open(fn,'rb').read(); mem={}; segs=[]; i=0
    while i<len(d):
        if d[i:i+2]==b'\xff\xff': i+=2
        s=d[i]|d[i+1]<<8; e=d[i+2]|d[i+3]<<8; i+=4
        for k in range(e-s+1): mem[s+k]=d[i+k]
        segs.append((s,e)); i+=e-s+1
    return mem,segs
def fmt(mem,pc,labels):
    op=mem.get(pc)
    if op not in OPS: return None
    mn,m=OPS[op]; n=LEN[m]
    b=[mem.get(pc+k,0) for k in range(n)]
    v=b[1] if n==2 else (b[1]|b[2]<<8 if n==3 else None)
    L=lambda a: labels.get(a, f"${a:04X}")
    Z=lambda a: labels.get(a, f"${a:02X}")
    if m=='rel': t=(pc+2+((v^0x80)-0x80))&0xffff; s=L(t)
    elif m=='imm': s=f"#${v:02X}"
    elif m=='zp': s=Z(v)
    elif m=='zpx': s=Z(v)+",x"
    elif m=='zpy': s=Z(v)+",y"
    elif m=='izx': s=f"({Z(v)},x)"
    elif m=='izy': s=f"({Z(v)}),y"
    elif m=='abs': s=L(v)
    elif m=='abx': s=L(v)+",x"
    elif m=='aby': s=L(v)+",y"
    elif m=='ind': s=f"({L(v)})"
    elif m=='acc': s="a"
    else: s=""
    return mn.lower()+(" "+s if s else ""), n, m, v, b
def trace(mem,entries):
    code=set(); starts=set(); todo=list(entries); jt=[]
    while todo:
        pc=todo.pop()
        while pc in mem and pc not in code:
            r=fmt(mem,pc,{})
            if not r: break
            t,n,m,v,b=r
            for k in range(n): code.add(pc+k)
            starts.add(pc)
            mn=OPS[mem[pc]][0]
            if m=='rel': todo.append((pc+2+((v^0x80)-0x80))&0xffff)
            if mn=='JSR' or (mn=='JMP' and m=='abs'): todo.append(v)
            if mn=='JMP' and m=='ind': jt.append((pc,v))
            if mn in('RTS','RTI','BRK') or mn=='JMP': break
            pc+=n
    return code,starts,jt
