# VISION - Open Source Project
# Copyright 2026 Neo
# SPDX-License-Identifier: Apache-2.0
#
# Licensed under the Apache License, Version 2.0.
# https://www.apache.org/licenses/LICENSE-2

"""D1 input, D2 content, D3 association, D4 exclusive approved output."""
from copy import deepcopy
from math import dist, sqrt
from itertools import combinations
from vision_kern_analyse_v1_4 import SUBZERO, ZERO, add, path
from vision_zero_synergie_v1_2 import bewerten

class VisionKernAnalyse:
    version='1.6'
    def analysieren(self, ursprung, eingang, inhalt, zusammengehoerigkeit, art='Thema'):
        nodes=[]
        for i,(name,value) in enumerate(zip(('Eingangsinformation','Inhalt von D1','Zusammengehörigkeit D1 und D2','Ergebnis'),(eingang,inhalt,zusammengehoerigkeit,None))):
            z=SUBZERO[i]; v=tuple((1/sqrt(2) if j in (i,(i+1)%4) else 0) for j in range(4)); p=add(z,v)
            nodes.append(dict(id=f'D{i+1}',funktion=name,information=deepcopy(value),sub_null=z,koordinate=p,abstand_r=dist(z,p),verbund='101',bewegungen={m:path(p,z,m) for m in ('sendung','abholung','wechselwirkung')},erkenntnisausgang=i==3))
        nodes[1]['bezug']=['D1']; nodes[2]['bezug']=['D1','D2']; nodes[3]['bezug']=['D1','D2','D3']
        return dict(hauptursprung=dict(bezeichnung=ursprung,art=art,koordinate=ZERO),dimensionen=nodes,beziehungen=[dict(von=a['id'],zu=b['id'],direkt_r=dist(a['koordinate'],b['koordinate'])) for a,b in combinations(nodes,2)],radius_r=1,raster_grad=45,exponentiell=False,agenda=['Wann exponentiell, wann nicht?'])

class VisionZeroSynergie:
    def __init__(self,zero_start=None,zero_click=None,ausgabe_bruecke=None):
        if (zero_start is None)!=(zero_click is None): raise ValueError('Beide Zero-Anschlüsse oder keiner')
        self.zero_start=zero_start; self.zero_click=zero_click; self.vision=VisionKernAnalyse(); self.set_ausgabe_bruecke(ausgabe_bruecke)
    def set_ausgabe_bruecke(self,callback=None):
        if callback is not None and not callable(callback): raise TypeError('Callback erforderlich')
        self.ausgabe=callback
    def starten(self,ursprung,eingang,inhalt,zusammengehoerigkeit,bewertung=None,quelle='',begruendung='',verifiziert=False,muster='A',art='Thema',mindestquote=80):
        start=self.zero_start() if self.zero_start else None
        if start is not None and list(start['nullpunkt'])!=[0,0,0]: raise ValueError('Zero-Nullpunkt')
        a=self.vision.analysieren(ursprung,eingang,inhalt,zusammengehoerigkeit,art)
        scores=bewertung or {}; row=dict(muster=muster,inhalt=str(zusammengehoerigkeit or ''),quelle=quelle,begruendung=begruendung,verifiziert=verifiziert is True and all(isinstance(x,str) and x.strip() for x in (eingang,inhalt,zusammengehoerigkeit)),bewertung={k:scores.get(d) for k,d in zip(('beziehung','inhalt','kontext','weisheit'),('D1','D2','D3','D4'))})
        event=dict(typ='virtueller_mausklick',quelle='Vision Kern Analyse',analyse=a,informationen=[row]); returned=self.zero_click(deepcopy(event)) if self.zero_click else None
        valid=returned is None or (list(returned['nullpunkt'])==[0,0,0] and returned.get('informationen')==[row])
        result=bewerten({'informationen':[row] if valid else []},max(80,mindestquote))
        d4=a['dimensionen'][3]; d4['sub_null_ergebnis']={'status':'freigegeben' if result['Erkenntnis'] else 'gesperrt','Erkenntnis':result['Erkenntnis']}
        if result['Erkenntnis'] and self.ausgabe: self.ausgabe(deepcopy(d4['sub_null_ergebnis']))
        return dict(analyse=a,zero_start=start,zero_rueckgabe=returned,zurueckgehalten=result['zurueckgehalten'] if valid else [{'grund':'Zero-Rückgabe verändert'}])