"""Convierte los CSV del Planificador en los datos del dashboard.
Uso: python -X utf8 -I scripts/procesar.py <carpeta_csv> <raiz_repo>
Salidas: data/datos.csv, data/sinvolumen.csv y data/info.csv"""
import csv,glob,io,json,os,re,sys,datetime,unicodedata as U
SRC,ROOT=sys.argv[1:3]
MESN={m:i+1 for i,m in enumerate('Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split())}
def nn(s): return ''.join(c for c in U.normalize('NFD',s.lower().strip()) if U.category(c)!='Mn')
raw={};meses=None
files=sorted(glob.glob(os.path.join(SRC,'*.csv')),key=os.path.basename)
for f in files:
    t=open(f,encoding='utf-16').read().splitlines()
    r=list(csv.reader(io.StringIO('\n'.join(t[2:])),delimiter='\t')); h=r[0]
    cols=[(i,c) for i,c in enumerate(h) if c.startswith('Searches: ')]
    ms=['%s-%02d'%(c.split()[2],MESN[c.split()[1]]) for _,c in cols]
    if meses and ms!=meses: sys.exit('Rangos de meses distintos entre archivos: '+f)
    meses=ms; ia=h.index('Avg. monthly searches'); ic=h.index('Competition')
    for x in r[1:]:
        raw[nn(x[0])]=dict(kw=x[0],avg=int(x[ia]) if x[ia].strip() else None,comp=x[ic],serie=[int(x[i]) if x[i].strip() else None for i,_ in cols])
if not raw: sys.exit('No hay CSV en '+SRC)
K=json.load(open(os.path.join(ROOT,'config/keywords.json'),encoding='utf-8'))
# Ideas del Planificador que se aceptan por grupo. En los artistas solo entra la intención de ir al concierto.
IR=re.compile(r'\b(conciertos?|boletas?|entradas?|gira|tour|tu ?boleta|tuboleta|preventa|colombia|bogota|medellin|cali|barranquilla|bucaramanga|pereira|manizales|cucuta|ibague|pasto|popayan|movistar arena|vive claro|medplus|202\d)\b')
P={'Páramo Presenta':(r'paramo ?presenta|grupo paramo\b|^paramo (eventos|conciertos)',0),
'Breakfast Live':(r'breakfast ?live\b(?!.*(paris|america))|\btbl live',0),'Diomar García':(r'diomar garcia',0),'Move Concerts':(r'move ?concerts',0),
'CMN':(r'\bcmn ?(events?|colombia|eventos)|cardenas marketing|henry cardenas',0),'Bizarro Live':(r'bizarro ?live',0),'Sírvalo Pues':(r'sirvalo pues',0),
'Flora Music':(r'flora music',0),'Ricardo Leyva':(r'ricardo le[iy]va (producciones|conciertos?)',0),'Ocesa Colombia':(r'ocesa (colombia|bogota)',0),'Stage Eventos':(r'stage eventos',0),
'Festival Estéreo Picnic':(r'e?stereo ?picnic|\bfep\b',0),'Festival Cordillera':(r'(fest(ival)?|concierto)\b.*cordillera|cordilleras? ?(fest|concierto)',0),
'EDC Colombia':(r'\bedc\b.*(colombia|medellin|bogota)|electric daisy.*(colombia|medellin)',0),'Baum Festival':(r'\bbaum',0),
'Bunbury':(r'\bbunbury',1),'Fuerza Regida':(r'fuerza regida',1),'Arcángel':(r'\barcangel\b',1),'Silvana Estrada':(r'silvana estrada',1),'Calvin Harris':(r'calvin harris',1),
'Babymonster':(r'baby ?monster',1),'Beéle':(r'\bbeele\b',1),'Andrés Cepeda':(r'andres ?cepeda',1)}
NO=re.compile(r'trabaj|empleo|(tres|3) cordilleras|flamenco|quito|ecuador|mexico|peru|chile|argentina|espana|madrid|dominicana|venezuela|estados unidos|\bletra|acordes|\bsan(ta)?\b|parroquia|iglesia|rafael|gabriel|miguel|michael|uriel|colegio|clinica|harry styles')
TOPE=25; MINIMO=50
grupos={}
for k in K: grupos.setdefault((k['capitulo'],k['grupo']),dict(sug=bool(k.get('sugerido')),kws=[]))['kws'].append((k['keyword'],k['tipo']))
STOP={'de','en','para','la','el','los','las','y','con','por','a'}
def bolsa(s): return frozenset(re.sub(r's$','',w) for w in nn(s).split() if w not in STOP)
def dedup(L):
    out=[]
    for x in L:
        for o in out:
            if x['serie']==o['serie'] and x['tipo']==o['tipo'] and ((x['avg'] or 0)>=50 or bolsa(x['kw'])==bolsa(o['kw'])): o['var'].append(x['kw']); break
        else: out.append(dict(x,var=[]))
    return out
rows=[];nodata=[]
for (cap,g),v in grupos.items():
    base=[]
    for k,tipo in v['kws']:
        x=raw.get(nn(k))
        if x and x['avg']: base.append(dict(x,kw=k,o='lista',tipo=tipo))
        else: nodata.append((cap,g,k))
    base.sort(key=lambda x:(-x['avg'],len(x['kw'])))
    if g in P:
        rx,amb=P[g]; ya={nn(b['kw']) for b in base}; te='concierto' if cap=='giras' else ''
        ide=[dict(x,o='planificador',tipo=te) for n,x in raw.items() if (x['avg'] or 0)>=MINIMO and n not in ya and re.search(rx,n) and (not amb or IR.search(n)) and not NO.search(n)]
        ide.sort(key=lambda x:(-x['avg'],len(x['kw']),x['kw'])); base+=ide
    d=dedup(base)
    for x in [x for x in d if x['o']=='lista']+[x for x in d if x['o']!='lista'][:TOPE]:
        rows.append(dict(capitulo=cap,grupo=g,keyword=x['kw'],variantes=x['var'],origen=x['o'],sugerido=v['sug'],tipo=x['tipo'],promedio=x['avg'],competencia=x['comp'],serie=x['serie']))
# Lista congelada: despues de la primera corrida se siguen siempre las mismas keywords.
# Para volver a elegirlas, borrar config/seguimiento.json.
FIJA=os.path.join(ROOT,'config/seguimiento.json'); CAMPOS=['capitulo','grupo','keyword','variantes','origen','sugerido','tipo']
prev={};pd=os.path.join(ROOT,'data/datos.csv')
if os.path.exists(pd):
    for d in csv.DictReader(open(pd,encoding='utf-8')): prev[(d['capitulo'],d['grupo'],d['keyword'])]={c:int(v) for c,v in d.items() if re.match(r'\d{4}-\d\d$',c) and v}
perdidas=[]
if os.path.exists(FIJA):
    rows=[]
    for f in json.load(open(FIJA,encoding='utf-8')):
        x=raw.get(nn(f['keyword']))
        if not x or x['avg'] is None: perdidas.append(f['keyword']); x=dict(avg=None,comp='',serie=[None]*len(meses))
        rows.append(dict(f,promedio=x['avg'],competencia=x['comp'],serie=x['serie']))
else: json.dump([{c:r[c] for c in CAMPOS} for r in rows],open(FIJA,'w',encoding='utf-8',newline='\n'),ensure_ascii=False,indent=0)
viejos=sorted({m for v in prev.values() for m in v if m<meses[0]}); nuevos=meses; meses=viejos+meses
for r in rows:
    h=prev.get((r['capitulo'],r['grupo'],r['keyword']),{}); s=dict(zip(nuevos,r['serie']))
    r['serie']=[s[m] if s.get(m) is not None else h.get(m) for m in meses]
    u=[v for v in r['serie'][-12:] if v is not None]; r['promedio']=round(sum(u)/len(u)) if u else 0
os.makedirs(os.path.join(ROOT,'data'),exist_ok=True)
corte=max(re.findall(r'(\d{4}-\d\d-\d\d) at',' '.join(map(os.path.basename,files))) or [str(datetime.date.today())])
H=['capitulo','grupo','keyword','variantes','origen','sugerido','tipo','promedio','competencia']+meses
T=[H]+[[r['capitulo'],r['grupo'],r['keyword'],' | '.join(r['variantes']),r['origen'],'si' if r['sugerido'] else '',r['tipo'],r['promedio'],r['competencia']]+r['serie'] for r in rows]
N=[['capitulo','grupo','keyword']]+[list(x) for x in nodata]
I=[['clave','valor'],['actualizado',corte],['primer_mes',meses[0]],['ultimo_mes',meses[-1]],['fuente','Google Ads · Planificador de palabras clave'],['pais','Colombia'],['idioma','Español'],['red','Google'],['keywords_con_datos',len(rows)],['keywords_sin_volumen',len(nodata)],['ideas_revisadas',len(raw)]]
for n,t in {'datos':T,'sinvolumen':N,'info':I}.items():
    with open(os.path.join(ROOT,'data',n+'.csv'),'w',encoding='utf-8',newline='') as f: csv.writer(f,lineterminator='\n').writerows(t)
print(len(files),'csv ·',len(raw),'ideas ·',len(rows),'filas ·',len(nodata),'sin volumen ·',meses[0],'a',meses[-1],'· corte',corte)
if perdidas: print('AVISO:',len(perdidas),'keywords no aparecieron en esta descarga; conservan su historico:',', '.join(perdidas[:30]))
