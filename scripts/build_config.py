"""Genera config/keywords.json y config/lotes.json (máx. 10 keywords por consulta).
Uso: python -X utf8 -I scripts/build_config.py .
Capítulos: marca (Páramo), competencia, giras (festivales y artistas) y mercado (demanda de conciertos)."""
import json,os,sys
ROOT=sys.argv[1]
K=[];L=[]
def add(cap,grupo,kws,sug=False,tipo=''):
    for k in kws: K.append(dict(keyword=k,capitulo=cap,grupo=grupo,sugerido=sug,tipo=tipo))
    return kws
def lotes(kws):
    for i in range(0,len(kws),10): L.append(kws[i:i+10])
# 1. Páramo. "paramo" solo no se usa: es el ecosistema.
lotes(add('marca','Páramo Presenta',['paramo presenta','grupo paramo','paramo conciertos','paramo eventos','paramo presenta conciertos','paramo presenta eventos','paramo presenta boletas','paramo presenta colombia','paramo festivales','promotora paramo']))
# 2. Competencia. Nombres ambiguos (cmn, bizarro, breakfast club, flora) van siempre con contexto.
C={'Breakfast Live':['breakfast live','breakfast live colombia','breakfast live conciertos','breakfastlive','breakfast live eventos','breakfast club colombia','breakfast club medellin','breakfast club eventos','tbl live','tbl live colombia'],
'Diomar García':['diomar garcia','diomar garcia eventos','diomar garcia conciertos','diomar eventos','diomar garcia empresario'],
'Move Concerts':['move concerts','move concerts colombia','move concerts bogota','moveconcerts','move conciertos'],
'CMN':['cmn events','cmn colombia','cmn eventos','cmn conciertos','cardenas marketing network','henry cardenas','cmn events colombia'],
'Bizarro Live':['bizarro live','bizarro live entertainment','bizarro colombia','bizarro conciertos','bizarro entertainment','bizarro eventos'],
'Sírvalo Pues':['sirvalo pues','sirvalo pues eventos','eventos sirvalo pues','sirvalo pues conciertos','sirvalo pues bogota','sirvalo pues medellin'],
'Flora Music':['flora music','flora music colombia','flora music conciertos'],
# El nombre solo se excluye: en nov-dic 2025 pasó de unas 1.000 a 74.000 búsquedas y deformaba el share de todos.
'Ricardo Leyva':['ricardo leyva producciones','ricardo leyva conciertos','ricardo leiva conciertos']}
E={'Ocesa Colombia':['ocesa colombia','ocesa bogota','ocesa conciertos colombia'],'Live Nation Colombia':['live nation colombia'],
'Fénix Entertainment':['fenix entertainment','fenix entertainment colombia'],'Loud and Live':['loud and live','loud and live colombia'],
'Stage Eventos':['stage eventos','stage eventos y producciones'],'Planeta Rica Producciones':['planeta rica producciones'],'MSB Fest':['msb fest']}
t=[]
for g,k in C.items(): t+=add('competencia',g,k)
for g,k in E.items(): t+=add('competencia',g,k,True)
lotes(t)
# 3. Festivales y giras: un lote por nombre. tipo 'nombre' = solo el artista; 'concierto' = intención de ir.
F={'Festival Estéreo Picnic':['estereo picnic','festival estereo picnic','estereo picnic 2027','estereo picnic 2026','estereo picnic boletas','estereo picnic bogota','cartel estereo picnic','estereo picnic precios','lineup estereo picnic','fep 2027'],
'Festival Cordillera':['festival cordillera','festival cordillera 2026','festival cordillera 2027','cordillera festival','festival cordillera boletas','festival cordillera bogota','cartel festival cordillera','festival cordillera 2025','festival cordillera precios'],
'EDC Colombia':['edc colombia','edc colombia 2026','edc medellin','edc bogota','edc colombia boletas','edc colombia lineup','electric daisy carnival colombia','edc colombia 2027','electric daisy carnival medellin','edc 2026 colombia']}
for g,k in F.items(): lotes(add('giras',g,k,tipo='concierto'))
lotes(add('giras','Baum Festival',['baum festival','baum festival 2026','baum festival 2027','baum festival bogota','baum festival boletas'],True,'concierto'))
for g,n in {'Bunbury':'bunbury','Fuerza Regida':'fuerza regida','Arcángel':'arcangel','Silvana Estrada':'silvana estrada','Calvin Harris':'calvin harris','Babymonster':'babymonster','Beéle':'beele','Andrés Cepeda':'andres cepeda'}.items():
    # "arcangel" a secas es el santo y "bunbury" casi no se busca sin "enrique".
    nom={'arcangel':[],'bunbury':['enrique bunbury']}.get(n,[n])
    lotes(add('giras',g,nom,tipo='nombre')+add('giras',g,[n+x for x in(' concierto',' colombia',' bogota',' medellin',' boletas',' 2026',' 2027',' tour',' entradas')],tipo='concierto'))
# 4. Demanda de conciertos en general.
T={'Agenda por ciudad':['conciertos bogota','conciertos medellin','conciertos cali','conciertos barranquilla','conciertos bucaramanga','conciertos colombia','conciertos pereira','conciertos cartagena','conciertos en bogota hoy','conciertos este fin de semana'],
'Agenda por año':['conciertos 2026','conciertos 2027','proximos conciertos','conciertos bogota 2026','conciertos bogota 2027','conciertos medellin 2026','conciertos medellin 2027','conciertos colombia 2026','conciertos colombia 2027','conciertos diciembre'],
'Boletería':['tuboleta','ticketmaster colombia','taquilla live','boletas conciertos','entradas conciertos','la tiquetera','preventa conciertos','reventa boletas','boletas conciertos bogota','tu boleta conciertos'],
'Escenarios':['movistar arena bogota','coliseo medplus','vive claro','conciertos campin','chamorro city hall','conciertos movistar arena','conciertos simon bolivar','concierto atanasio girardot','royal center bogota','conciertos vive claro'],
'Festivales':['festivales de musica','festivales colombia','festivales bogota','festivales de musica electronica','rock al parque','festivales medellin','la solar medellin','ritvales','festivales 2027','festivales 2026'],
'Géneros':['concierto reggaeton','concierto de rock','concierto vallenato','concierto de salsa','concierto kpop','concierto musica electronica','concierto musica popular','concierto corridos tumbados','concierto metal','concierto kpop bogota']}
for g,k in T.items(): lotes(add('mercado',g,k))
dup=[k for k in {x['keyword'] for x in K} if sum(x['keyword']==k for x in K)>1]
assert not dup,dup
assert all(len(l)<=10 for l in L)
for n,o in(('keywords',K),('lotes',L)): json.dump(o,open(os.path.join(ROOT,'config',n+'.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
print(len(K),'keywords ·',len(L),'lotes')
