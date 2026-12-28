import re,json
def syl(s):
    s=s.lower().replace('victory','víc to ri').replace('premium','pre miu m');s=re.sub('qu|gu(?=[eiéí])','q',s)
    return len(re.findall(r'(?:[aeoáéó](?:[iuy](?![́]))|[iuü][aeoáéó](?:[iuy])?|[aeiouáéíóúü])',s))
old=[("Llega el nuevo detergente líquido Victory Premium",2.84),("Cuatro formas de cuidar tu estilo",2.0),("Control de olores",1.24),("Protección del color",1.2),("Poder antibacterial",1.22),("Triple acción enzimática",1.48),("Victory Premium",.98),("tu estilo en otro nivel",1.6)]
r=[syl(a)/b for a,b in old];rate=sum(syl(a) for a,_ in old)/sum(b for _,b in old);print('syl/s',[round(x,1) for x in r],round(rate,2))
S=[(1,[("Llega el nuevo detergente líquido Victory Premium.",.25)]),(2,[("Cuatro formas de cuidar tu estilo.",.45)]),
(3,[("Control de olores:",.25),("combate los malos olores,",.2),("para que la frescura te acompañe más tiempo.",.6)]),
(4,[("Protección del color.",.35),("Una fórmula que ayuda a mantener la intensidad original de tus prendas.",.6)]),
(5,[("Poder antibacterial.",.35),("Ayuda a reducir las bacterias en las prendas,",.2),("para una limpieza más profunda.",.6)]),
(6,[("Triple acción enzimática.",.35),("Tres frentes de acción contra las manchas de tu día a día.",.6)]),(7,[("Victory Premium...",.35),("tu estilo, en otro nivel.",0)])]
t=.4;R=5.4;out=[]
for n,ps in S:
    for p,g in ps:
        d=syl(p)/R;out.append((n,p,round(t,2),round(t+d,2)));t+=d+g
print(*out,sep='\n');print('voz fin',t,'total',t+1.5);json.dump(dict(rows=out,total=t+1.5),open('sb/t.json','w'))
