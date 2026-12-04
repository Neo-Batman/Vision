"""Vision-BLC/1.2 – dimensionsloses Modell, Python 3.10+, Standardbibliothek."""
import argparse,json,math,sqlite3,csv,io,uuid
from datetime import datetime, timezone
from decimal import Decimal,localcontext
from itertools import product
D=lambda x:Decimal(str(x))
MODES=('ursprung','progressiv','retrograd','beides','mehr')
H=('Herkunft','Beschaffenheit','Wahrheitsgehalt','Zusammenhang','Relevanz','Wirkung')
F=('Rückverfolgung','Verarbeitung','Überprüfung','Verknüpfung','Priorisierung','Einflussnahme')
S=[s.split('|') for s in ('Lokalisierung|Identifizierung|Herkunftszuordnung|Quellenvergleich|Rückverfolgung|Ursprungsdokumentation','Klassifizierung|Zerlegung|Extraktion|Umwandlung|Zusammenfügung|Rekonstruktion','Vergleich|Unsicherheitsbestimmung|Widerlegung|Korrektur|Wiederholungsprüfung|Bestätigung','Verbindung|Abhängigkeitsbestimmung|Wechselwirkungsanalyse|Trennung|Mustererkennung|Zusammenhangsableitung','Filterung|Gewichtung|Sortierung|Herabstufung|Aussonderung|Hochstufung','Beobachtung|Simulation|Auslösung|Verstärkung|Abschwächung|Unterbindung')]
W=('Erkenntnis','Gültigkeit','Bedeutung','Anwendbarkeit','Verantwortbarkeit','Schlussfolgerung')
T=[s.split('|') for s in ('Feststellung|Unterscheidung|Einordnung|Interpretation|Abstraktion|Erkenntnisbildung','Nachweisbarkeit|Nachvollziehbarkeit|Widerspruchsfreiheit|Überprüfbarkeit|Unsicherheit|Geltungsbereich','Kontext|Beziehungsgehalt|Informationsgewinn|Tragweite|Bedeutsamkeit|Gesamtbedeutung','Zielbezug|Voraussetzungen|Machbarkeit|Übertragbarkeit|Wirksamkeit|Umsetzbarkeit','Rechtmäßigkeit|Verträglichkeit|Risikobewertung|Verhältnismäßigkeit|Folgenabschätzung|Vertretbarkeit','Zusammenfassung|Abwägung|Synthese|Urteilsbildung|Entscheidung|Rückkopplung')]
SWK=dict(zip(((i,j) for i in range(6) for j in range(i+1,6)),('Identifikation','Authentifizierung','Ursachenermittlung','Quellenbewertung','Rückkopplung','Validierung','Strukturerkennung','Selektion','Transformation','Konsistenzprüfung','Evidenzbewertung','Wirksamkeitsprüfung','Kontextualisierung','Wechselwirkungsanalyse','Handlungspriorisierung')))
HINWEIS='Muss ich erst bauen. Kontextanalyse. Stay tuned.'

NACHRUESTEN="Funktion nachrüsten."
FUNKTIONSZEILEN=[['Ursprungsermittlung', 'Quellenzuordnung', 'Herkunftssicherung'], ['Merkmalsbestimmung', 'Strukturuntersuchung', 'Typisierung'], ['Wahrheitsprüfung', 'Evidenzbewertung', 'Fehlererkennung'], ['Beziehungsermittlung', 'Abhängigkeitsanalyse', 'Vernetzung'], ['Bedeutungsgewichtung', 'Prioritätsbestimmung', 'Auswahl'], ['Wirkungsbestimmung', 'Folgenabschätzung', 'Einflussbewertung'], ['Position bestimmen', 'Entfernung berechnen', 'Suchbereich eingrenzen'], ['Identität feststellen', 'Merkmale abgleichen', 'Wiedererkennung ermöglichen'], ['Quelle zuordnen', 'Quellen gruppieren', 'Herkunft unterscheiden'], ['Quellen abgleichen', 'Abweichungen erkennen', 'Quellenqualität bewerten'], ['Informationsweg rekonstruieren', 'Zwischenstationen erkennen', 'Ursprung eingrenzen'], ['Herkunft dokumentieren', 'Informationsweg archivieren', 'Nachweis ermöglichen'], ['Kategorie zuordnen', 'Merkmale gruppieren', 'Typen unterscheiden'], ['Bestandteile trennen', 'Teilstrukturen erkennen', 'Komplexität reduzieren'], ['Bestandteile entnehmen', 'Merkmale isolieren', 'Informationen verdichten'], ['Darstellungsform verändern', 'Formate anpassen', 'Strukturen übertragen'], ['Bestandteile vereinen', 'Strukturen ergänzen', 'Schnittstellen verbinden'], ['Ursprüngliche Struktur wiederherstellen', 'Fehlstellen ermitteln', 'Rekonstruktionsvarianten prüfen'], ['Übereinstimmungen prüfen', 'Unterschiede erkennen', 'Referenzwerte bestimmen'], ['Unsicherheit quantifizieren', 'Wissenslücken erkennen', 'Vertrauensgrad bestimmen'], ['Aussagen durch Gegenbelege entkräften', 'Gegenbeispiele suchen', 'Widersprüche erkennen'], ['Nachgewiesene Fehler beheben', 'Änderungen dokumentieren', 'Folgewirkungen prüfen'], ['Prüfvorgang wiederholen', 'Ergebnisse vergleichen', 'Reproduzierbarkeit untersuchen'], ['Aussagen durch Belege stützen', 'Evidenz zusammenführen', 'Gültigkeitsgrenzen bestimmen'], ['Beziehung herstellen', 'Schnittstellen bestimmen', 'Vernetzung ermöglichen'], ['Abhängigkeiten ermitteln', 'Einflussrichtungen erkennen', 'Bedingungen bestimmen'], ['Gegenseitige Einflüsse untersuchen', 'Verstärkungen erkennen', 'Abschwächungen erkennen'], ['Beziehungen auflösen', 'Mechanismen isolieren', 'Abhängigkeiten reduzieren'], ['Wiederkehrende Strukturen erkennen', 'Abweichungen feststellen', 'Muster gruppieren'], ['Beziehungen begründet ableiten', 'Hypothesen bilden', 'Schlussketten prüfen'], ['Informationen nach Kriterien auswählen', 'Störinformationen reduzieren', 'Suchraum begrenzen'], ['Einflusswerte zuordnen', 'Bewertungsfaktoren normalisieren', 'Gewichte vergleichen'], ['Reihenfolge herstellen', 'Gruppen bilden', 'Rangfolgen vergleichen'], ['Priorität reduzieren', 'Intensität verringern', 'Ausführung zurückstellen'], ['Informationen aus der aktiven Verarbeitung entfernen', 'Separat archivieren', 'Wiedereingliederung ermöglichen'], ['Priorität erhöhen', 'Intensität steigern', 'Ausführung bevorzugen'], ['Zustandsveränderungen erfassen', 'Verlauf dokumentieren', 'Abweichungen erkennen'], ['Mögliche Abläufe modellieren', 'Szenarien vergleichen', 'Folgen abschätzen'], ['Prozess initiieren', 'Startbedingungen prüfen', 'Folgemechanismen aktivieren'], ['Wirkung erhöhen', 'Intensität anpassen', 'Wirkungsgrenzen überwachen'], ['Wirkung reduzieren', 'Intensität begrenzen', 'Überlastung vermeiden'], ['Prozess stoppen', 'Wiederaufnahme sperren', 'Abschaltung überprüfen'], ['Wissen begründet erschließen', 'Verständnis erweitern', 'Prinzipien ableiten'], ['Erkenntnisgrundlage prüfen', 'Geltungsgrenzen bestimmen', 'Unsicherheit berücksichtigen'], ['Stellenwert bestimmen', 'Kontext berücksichtigen', 'Tragweite einschätzen'], ['Nutzungsmöglichkeiten bestimmen', 'Umsetzung vorbereiten', 'Übertragbarkeit prüfen'], ['Vertretbarkeit beurteilen', 'Risiken abwägen', 'Folgen berücksichtigen'], ['Begründetes Ergebnis ableiten', 'Entscheidung vorbereiten', 'Erkenntniskreislauf fortsetzen'], ['Sachverhalt erfassen', 'Merkmale dokumentieren', 'Ausgangszustand bestimmen'], ['Unterschiede bestimmen', 'Gemeinsamkeiten erkennen', 'Abgrenzungen schaffen'], ['Sachverhalt zuordnen', 'Kontext bestimmen', 'Hierarchie erkennen'], ['Inhalt deuten', 'Deutungsvarianten vergleichen', 'Mehrdeutigkeit erkennen'], ['Wesentliche Merkmale herausarbeiten', 'Einzelheiten reduzieren', 'Prinzipien verallgemeinern'], ['Neues Verständnis entwickeln', 'Wissen zusammenführen', 'Hypothesen ableiten'], ['Belegmöglichkeiten bestimmen', 'Belege sammeln', 'Belegqualität prüfen'], ['Erkenntnisweg offenlegen', 'Schritte dokumentieren', 'Schlussketten rekonstruieren'], ['Logische Konsistenz prüfen', 'Konflikte lokalisieren', 'Prämissen überprüfen'], ['Prüfbedingungen bestimmen', 'Prüfverfahren auswählen', 'Wiederholbarkeit ermöglichen'], ['Erkenntnisgrenzen erfassen', 'Fehlerspielraum bestimmen', 'Vertrauensgrad angeben'], ['Anwendungsgrenzen bestimmen', 'Ausnahmen erfassen', 'Bedingungen definieren'], ['Informationsumfeld bestimmen', 'Rahmenbedingungen erfassen', 'Situationsbezug herstellen'], ['Inhaltliche Beziehungen bestimmen', 'Abhängigkeiten erkennen', 'Verbindungen bewerten'], ['Wissenszuwachs bestimmen', 'Redundanz erkennen', 'Wissenslücken reduzieren'], ['Reichweite der Bedeutung einschätzen', 'Betroffene Bereiche erkennen', 'Langzeitrelevanz beurteilen'], ['Stellenwert gewichten', 'Priorität bestimmen', 'Zielrelevanz prüfen'], ['Einzelbedeutungen zusammenführen', 'Systembezug herstellen', 'Gesamtverständnis entwickeln'], ['Erkenntnis einem Ziel zuordnen', 'Zielkonflikte erkennen', 'Zielerreichung vorbereiten'], ['Notwendige Bedingungen bestimmen', 'Ressourcen erfassen', 'Fehlende Bedingungen erkennen'], ['Praktische Realisierbarkeit prüfen', 'Hindernisse bestimmen', 'Alternativen untersuchen'], ['Nutzung in anderen Bereichen prüfen', 'Gemeinsamkeiten erkennen', 'Anpassungsbedarf bestimmen'], ['Zielbezogene Wirkung beurteilen', 'Ergebnisse messen', 'Wirkungsabweichungen erkennen'], ['Konkreten Umsetzungsweg bestimmen', 'Handlungsschritte planen', 'Ressourcen zuordnen'], ['Rechtskonformität prüfen', 'Rechtliche Grenzen erkennen', 'Rechtsgrundlagen zuordnen'], ['Vereinbarkeit beurteilen', 'Konfliktpotenziale erkennen', 'Betroffene berücksichtigen'], ['Risiken einschätzen', 'Eintrittswahrscheinlichkeit bestimmen', 'Schadensausmaß abschätzen'], ['Mittel und Zweck abwägen', 'Mildere Alternativen prüfen', 'Angemessenheit beurteilen'], ['Mögliche Konsequenzen untersuchen', 'Langzeitfolgen berücksichtigen', 'Nebenwirkungen erkennen'], ['Gesamtverantwortbarkeit beurteilen', 'Zielkonflikte abwägen', 'Begründung dokumentieren'], ['Ergebnisse verdichten', 'Kernaussagen extrahieren', 'Redundanzen reduzieren'], ['Argumente gegeneinander gewichten', 'Alternativen vergleichen', 'Zielkonflikte berücksichtigen'], ['Teilerkenntnisse zusammenführen', 'Gemeinsame Prinzipien erkennen', 'Gesamtmodell bilden'], ['Begründetes Urteil entwickeln', 'Belege berücksichtigen', 'Urteilsgrenzen bestimmen'], ['Handlungsoption auswählen', 'Auswahl begründen', 'Ausführung vorbereiten'], ['Ergebnisse in den Erkenntniskreislauf zurückführen', 'Neue Fragen erzeugen', 'Verbesserungsbedarf erkennen']]
EXTRA=[['Ursprung rekonstruieren', 'Informationswege erfassen', 'Herkunft absichern'], ['Information bearbeiten', 'Daten aufbereiten', 'Strukturen verändern'], ['Aussagen prüfen', 'Fehler feststellen', 'Gültigkeit absichern'], ['Beziehungen herstellen', 'Muster erschließen', 'Abhängigkeiten erfassen'], ['Rangfolge bestimmen', 'Ressourcen zuordnen', 'Auswahl optimieren'], ['Wirkung beeinflussen', 'Prozesse regulieren', 'Veränderungen auslösen'], ['Objekt eindeutig zuordnen', 'Merkmale abgleichen', 'Herkunft bestimmen'], ['Echtheit prüfen', 'Herkunftsnachweis prüfen', 'Manipulationen erkennen'], ['Mögliche Ursachen untersuchen', 'Ursache-Wirkungs-Beziehungen prüfen', 'Alternativursachen vergleichen'], ['Quellenqualität beurteilen', 'Glaubwürdigkeit einschätzen', 'Quellen priorisieren'], ['Ergebnisse zurückführen', 'Abweichungen erfassen', 'Prozessanpassung vorbereiten'], ['Eignung und Gültigkeit prüfen', 'Anforderungen abgleichen', 'Fehler erkennen'], ['Strukturelle Muster erkennen', 'Bestandteile zuordnen', 'Beziehungen erschließen'], ['Geeignete Informationen auswählen', 'Auswahlkriterien anwenden', 'Ungeeignete Elemente ausgrenzen'], ['Zustandsänderung durchführen', 'Eigenschaften übertragen', 'Veränderung kontrollieren'], ['Vereinbarkeit von Aussagen prüfen', 'Widersprüche erkennen', 'Beziehungen überprüfen'], ['Beweiskraft beurteilen', 'Belege gewichten', 'Unsicherheit bestimmen'], ['Erzielte Wirkung prüfen', 'Soll-Ist-Vergleich durchführen', 'Abweichungsursachen untersuchen'], ['Informationen in Zusammenhänge einordnen', 'Bedeutung erschließen', 'Relevanz bestimmen'], ['Gegenseitige Einflüsse untersuchen', 'Verstärkungen erkennen', 'Konflikte erkennen'], ['Handlungsreihenfolge bestimmen', 'Dringlichkeit bewerten', 'Ressourcenbedarf berücksichtigen']]

def anschluesse(texte):
    return [dict(id=f'F{i+1}',bezeichnung=t,optional=i>0,ausfuehrbar=False,hinweis=NACHRUESTEN) for i,t in enumerate(texte)]

def katalog(node):
    level=node['ebene']
    if not level: return []
    path=[int(x)-1 for x in node['id'][1:].split('.')]
    index={1:lambda:path[0],2:lambda:6+6*path[0]+path[1],3:lambda:42+path[2],4:lambda:48+6*path[2]+path[3]}[level]()
    fs=anschluesse(FUNKTIONSZEILEN[index])
    # Only model-coordinate operations, not real-world information analysis.
    if node['id']=='K1.1':
        for f in fs[:2]:
            f.update(ausfuehrbar=True,hinweis=None,geltungsbereich='Nur normierte Modellkoordinaten')
    return fs

def ausfuehren(data, auswahl):
    lookup={n['id']:n for n in data['kategorienpunkte']}
    records=[]; run=str(uuid.uuid4())
    for key, ids in auswahl.items():
        n=lookup[key]
        if not isinstance(ids,list) or len(set(ids))!=len(ids): raise ValueError('Funktionsauswahl muss eine Liste eindeutiger IDs sein')
        fs={f['id']:f for f in n['funktionen']}
        for fid in ids:
            f=fs[fid]; result=None
            if f['ausfuehrbar']:
                x,y=n['position']; result=list(n['position']) if fid=='F1' else (x*x+y*y).sqrt()
            records.append(dict(lauf=run,zeit=datetime.now(timezone.utc).isoformat(),ursprung=data['grundbaustein'],kategorie=key,ebene=n['ebene'],wortpunkt=n['bezeichnung'],funktion=fid,bezeichnung=f['bezeichnung'],status='ausgefuehrt' if f['ausfuehrbar'] else 'nicht_ausfuehrbar',hinweis=f['hinweis'],ergebnis=result,vorkommen=n['vorkommen'],prioritaet=n['prioritaet'],intensitaet=n['ausfuehrungsintensitaet'],echo_delta=n['echo_delta'],unsicherheit=None))
    return records

class EDA:
    def __init__(self,path='vision_blc_ergebnisse.db'):
        self.db=sqlite3.connect(path)
        self.db.execute('CREATE TABLE IF NOT EXISTS ergebnisse (id INTEGER PRIMARY KEY, lauf TEXT, kategorie TEXT, ebene INTEGER, funktion TEXT, status TEXT, daten TEXT NOT NULL)')
    def speichern(self,records):
        with self.db:
            self.db.executemany('INSERT INTO ergebnisse(lauf,kategorie,ebene,funktion,status,daten) VALUES (?,?,?,?,?,?)',[(r['lauf'],r['kategorie'],r['ebene'],r['funktion'],r['status'],serialize(r)) for r in records])
    def ausgabe(self,filter=None,felder=None,format='JSON'):
        clauses=[]; args=[]
        for k,values in (filter or {}).items():
            if k not in ('lauf','kategorie','ebene','funktion','status'): raise ValueError('Unbekannter Filter')
            if not isinstance(values,list): raise ValueError('Filterwerte als Liste angeben')
            clauses.append(k+' IN ('+','.join('?' for _ in values)+')' if values else '0'); args.extend(values)
        sql='SELECT daten FROM ergebnisse'+(' WHERE '+' AND '.join(clauses) if clauses else '')+' ORDER BY id'
        rows=[json.loads(r[0]) for r in self.db.execute(sql,args)]
        summary=dict(anzahl=len(rows),ausgefuehrt=sum(r['status']=='ausgefuehrt' for r in rows),nicht_ausfuehrbar=sum(r['status']=='nicht_ausfuehrbar' for r in rows),konsensneubildung=False)
        if felder is not None: rows=[{k:r[k] for k in felder if k in r} for r in rows]
        if format=='JSON': return serialize(dict(zusammenfassung=summary,ergebnisse=rows))
        if format=='Text': return str(summary)+'\n'+'\n'.join(str(r) for r in rows)
        if format=='CSV':
            out=io.StringIO(); keys=felder if felder is not None else list(dict.fromkeys(k for r in rows for k in r)); w=csv.DictWriter(out,fieldnames=keys); w.writeheader(); w.writerows(rows); return out.getvalue()
        raise ValueError('Unbekanntes Ausgabeformat')
    def close(self): self.db.close()

def generate(grundbaustein, *, wert='100', volumen='1', masse='1', bewegung='1', radius='1', bewertung='positiv', modus='beides', up='10', down='10', anzahl=6, genauigkeit=12, zeit='0', kategorien=None, echo_werte=None, vorkommen=None):
    if modus not in MODES or bewertung not in ('positiv','negativ'): raise ValueError('Unbekannter Modus oder Bewertung')
    if not 1<=genauigkeit<=1000 or not 0<=anzahl<=10000: raise ValueError('Genauigkeit oder Echoanzahl')
    with localcontext() as ctx:
        ctx.prec=genauigkeit+12
        g,V,m,v,r,U,L,t=map(D,(wert,volumen,masse,bewegung,radius,up,down,zeit))
        if not all(x.is_finite() for x in (g,V,m,v,r,U,L,t)) or min(V,m,v,U,L)<0 or r<=0: raise ValueError('Ungültige Parameter')
        e=V+m; Y=e*(2*v)**4; phase=float((Y*t)%D(str(2*math.pi)))
        factor=D('1.333') if bewertung=='positiv' else D('.75')
        q=D(3).sqrt()*r/2
        dirs=[(D(0),-r),(q,-r/2),(q,r/2),(D(0),r),(-q,r/2),(-q,-r/2)]
        nodes=[('0',0,D(0),D(0),[])]
        for i,(x,y) in enumerate(dirs): nodes.append((f'B{i+1}',1,x,y,['0']))
        for i,(x,y) in enumerate(dirs): nodes.append((f'B{i+1}.1',2,2*x,2*y,[f'B{i+1}']))
        for i,(x,y) in enumerate(dirs):
            j=(i+1)%6; xx,yy=dirs[j]; nodes.append((f'A{i+1}',3,x+xx,y+yy,[f'B{i+1}.1',f'B{j+1}.1']))
        def echoes(name,w,x,y,rr):
            out=[]
            for sign in ('+','-'):
                if modus not in ('beides','progressiv' if sign=='+' else 'retrograd'): continue
                custom=(echo_werte or {}).get(name,{}).get(sign)
                percentages=list(map(D,custom)) if custom is not None else [(U if sign=='+' else L)*n for n in range(1,anzahl+1)]
                if any(not p.is_finite() or p<0 for p in percentages): raise ValueError('Ungültige Echo-Prozente')
                current=rr
                for n,p in enumerate(percentages,1):
                    progressive=sign=='+'; gap=rr*(D('.333') if progressive else D('.25'))*(D('.667') if progressive else D('.75'))**(n-1)
                    intensity=D('.667')**n if progressive else max(D(0),1-D('.25')*n)
                    current+=gap if progressive else -gap; active=current>0 and intensity>0; a=phase+(0 if progressive else math.pi); dot=rr*D('.001')
                    out.append(dict(id=f'{name}:{sign}{n}',richtung=sign,stufe=n,prozent=p,informationswert=w*(1+(p/100 if progressive else -p/100)),abstand=gap,radius=max(D(0),current),intensitaet_relativ=intensity,aktiv=active,linie='durchgehend' if progressive else 'punktiert',punktierung=None if progressive else dict(punkt=dot,luecke=dot,versatz=dot*(n%2)),position=[x+current*D(math.cos(a)),y+current*D(math.sin(a))] if active else None))
                    if not active: break
            return out
        result=[]
        for name,level,x,y,parents in nodes:
            w=g*factor**level
            result.append(dict(id=name,ebene=level,eltern=parents,definition=(kategorien or {}).get(name),position=[x,y],radius=r,wertigkeit=w,echos=echoes(name,w,x,y,r),umlaufpositionen=[{'rolle':s,'position':[x+r*D(math.cos(phase+a)),y+r*D(math.sin(phase+a))]} for s,a in [('+',0),('-',math.pi)]]))
        logical={}; counts=vorkommen or {}
        def add(path):
            level=len(path); name='K0' if not path else 'K'+'.'.join(str(i+1) for i in path); parent=None if not path else ('K0' if level==1 else 'K'+'.'.join(str(i+1) for i in path[:-1]))
            rr=r if level<=1 else r/D(3)**(level-1)
            if not path: x=y=D(0); label=grundbaustein
            else:
                px,py=logical[parent]['position']; dx,dy=dirs[path[-1]]; x=px+dx*rr/r; y=py+dy*rr/r
                label=[lambda:H[path[0]],lambda:S[path[0]][path[1]],lambda:W[path[2]],lambda:T[path[2]][path[3]]][level-1]()
            count=counts.get(name,0)
            if isinstance(count,bool) or not isinstance(count,int) or count<0: raise ValueError('Vorkommen muss nichtnegative Ganzzahl sein')
            w=g*factor**level; es=echoes(name,w,x,y,rr)
            delta=sum((z['prozent']/100*z['intensitaet_relativ']*(1 if z['richtung']=='+' else -1) for z in es if z['aktiv']),D(0))
            intensity=max(D(0),1+delta); priority=D(count)*intensity
            logical[name]=dict(id=name,ebene=level,eltern=[parent] if parent else [],bezeichnung=label,hauptfunktion=F[path[0]] if path else None,position=[x,y],radius=rr,wertigkeit=w,vorkommen=count,echo_delta=delta,ausfuehrungsintensitaet=intensity,prioritaet=priority,echos=es,endbewertung=None,definition=(kategorien or {}).get(name),kontextanalyse_aktiv=False)
        add(())
        for level in range(1,5):
            for path in product(range(6),repeat=level): add(path)
        for n in logical.values():
            n['funktionen']=katalog(n)
            n['ergebnisausgang']=dict(aktiv=True,mehrfachauswahl=True,ziel='EDA')
            n['endbewertung_hinweis']=NACHRUESTEN
        if set(counts)-set(logical): raise ValueError('Unbekannte Vorkommens-ID')
        return dict(codec='Vision-BLC/1.2',grundbaustein=grundbaustein,modus=modus,hinweis='Noch nicht angedacht.' if modus=='mehr' else None,bewertung=bewertung,energie=e,Y=Y,volumen=V,masse=m,eigenbewegung=v,zeit=t,phase=phase,genauigkeit=genauigkeit,koordinaten=result,kategorienpunkte=list(logical.values()),kontextanalyse=dict(aktiv=False,hinweis=HINWEIS,funktionshinweis=NACHRUESTEN),funktionshauptwoerter={k:anschluesse(v) for k,v in zip(F,EXTRA[:6])},symbiosekatalog={k:anschluesse(v) for k,v in zip(SWK.values(),EXTRA[6:])},offene_funktionen={k:NACHRUESTEN for k in ('Erkenntnis-Codec','Automatische Weisheitsendbewertung','Globale Kreuzpunktbelegung','Mehrfachüberlagerung','Automatische symbiotische Wortbildung','Semantische Ergebniszusammenführung','Externer Folgecodec')},modellhinweis='Normierte Werte; keine physikalische Strahlungs- oder Energiesimulation.',gewichtungshinweis='Vorläufig: Priorität = Vorkommen × max(0, 1 + gewichtete Echoänderung). Keine Wahrheitsbewertung.',geometriehinweis='Logische Sechsergruppen mit Radius 1/3 je Unterebene; keine endgültige globale Kreuzpunktbelegung.')

def kreuzpunkte(a,b):
    """Aktive Echo-Schnittpunkte zweier Kategorienpunkte; keine automatische Konsensneubildung."""
    x,y=map(float,a['position']); X,Y=map(float,b['position']); dx,dy=X-x,Y-y; d=math.hypot(dx,dy)
    if not d: return []
    out=[]
    for u in a['echos']:
        for v in b['echos']:
            if not(u['aktiv'] and v['aktiv']): continue
            r,s=float(u['radius']),float(v['radius'])
            if d>r+s or d<abs(r-s): continue
            h0=(r*r-s*s+d*d)/(2*d); h=math.sqrt(max(0,r*r-h0*h0)); px=x+h0*dx/d; py=y+h0*dy/d
            word=None
            if a['ebene']==b['ebene']==1 and a['id']!=b['id']: word=SWK.get(tuple(sorted((int(a['id'][1:])-1,int(b['id'][1:])-1))))
            for sign in ([1] if h==0 else [1,-1]):
                out.append(dict(position=[px-sign*h*dy/d,py+sign*h*dx/d],echos=[u['id'],v['id']],mechanismen=[a['id'],b['id']],hauptwort=word,status='Funktionsvorschlag' if word else 'Sachliche Funktionsprüfung offen',intensitaet=min(u['intensitaet_relativ'],v['intensitaet_relativ']),konsensneubildung=False, funktionen=anschluesse(EXTRA[6+list(SWK.values()).index(word)]) if word else [], hinweis=NACHRUESTEN))
    return out

def serialize(data,precision=12):
    return json.dumps(data,ensure_ascii=False,indent=2,default=lambda x:format(x,f'.{precision}f') if isinstance(x,Decimal) else str(x))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--grundbaustein',default='Test'); p.add_argument('--modus',choices=MODES,default='beides'); p.add_argument('--bewertung',choices=['positiv','negativ'],default='positiv')
    for key,default in [('wert','100'),('volumen','1'),('masse','1'),('bewegung','1'),('radius','1'),('up','10'),('down','10'),('zeit','0')]: p.add_argument('--'+key,default=default)
    p.add_argument('--anzahl',type=int,default=6); p.add_argument('--genauigkeit',type=int,default=12); p.add_argument('--konfiguration'); p.add_argument('--ausgabe',default='vision_blc_ausgabe.json'); p.add_argument('--kreuzpunkte',nargs=2,metavar=('A','B'))
    p.add_argument('--funktionsauswahl',help='JSON-Datei: Kategorien-ID -> Liste F1/F2/F3'); p.add_argument('--datenbank',default='vision_blc_ergebnisse.db'); p.add_argument('--eda-ausgabe',help='Pfad für selektive Ausgabe'); p.add_argument('--eda-filter',help='JSON-Datei mit filter, felder, format')
    args=vars(p.parse_args()); selection=args.pop('funktionsauswahl'); dbpath=args.pop('datenbank'); edapath=args.pop('eda_ausgabe'); edafilter=args.pop('eda_filter'); path=args.pop('ausgabe'); config=args.pop('konfiguration'); pair=args.pop('kreuzpunkte')
    if config:
        with open(config,encoding='utf-8') as f: args.update(json.load(f))
    data=generate(**args)
    if pair:
        lookup={n['id']:n for n in data['kategorienpunkte']}; data['kreuzpunkte']=kreuzpunkte(*(lookup[k] for k in pair))
    if selection or edapath:
        db=EDA(dbpath)
        try:
            if selection:
                with open(selection,encoding='utf-8') as f: records=ausfuehren(data,json.load(f))
                db.speichern(records); data['ausfuehrungsergebnisse']=records
            if edapath:
                opts={}
                if edafilter:
                    with open(edafilter,encoding='utf-8') as f: opts=json.load(f)
                with open(edapath,'w',encoding='utf-8') as f: f.write(db.ausgabe(**opts))
        finally: db.close()
    with open(path,'w',encoding='utf-8') as f:f.write(serialize(data,args['genauigkeit']))
    print(path)
