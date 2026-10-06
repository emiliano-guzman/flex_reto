"""Reproducción del EDA desde los originales. La referencia solo se usa en comparar().

Las reglas heredadas reproducen decisiones observadas, no certifican su validez
para predicción. Ningún valor de Datos_Limpios alimenta generar().
"""
from __future__ import annotations

from collections import Counter
from datetime import date, datetime, time
import hashlib
import json
from pathlib import Path
import platform
import re
import warnings
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import numpy as np
import openpyxl
import pandas as pd
from openpyxl.utils.escape import unescape

HERE = Path(__file__).resolve().parent
NOMBRES = ("Resumen Downtime Current.xlsx", "Clasificacion de Tickets 2021.xlsm")
NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def texto(value, cero_nulo=True):
    """Vacíos y errores de Excel son ausentes; el cero solo es nulo en texto."""
    if value is None or pd.isna(value):
        return None
    if isinstance(value, (bool, np.bool_)):
        return str(bool(value))
    if isinstance(value, (int, float, np.number)):
        if cero_nulo and value == 0:
            return None
        return str(int(value)) if float(value).is_integer() else str(value)
    value = unescape(str(value).strip())
    if value in {"", "#N/A", "#REF!", "#VALUE!", "#DIV/0!", "N/A"}:
        return None
    if cero_nulo and value == "0":
        return None
    return value


def leer_hoja(path, sheet, ncols, cabeceras):
    """Limita columnas: una hoja original declara 16,375 por formato residual."""
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message="Unknown extension is not supported.*")
        wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
        try:
            ws = wb[sheet]
            rows = ws.iter_rows(max_col=ncols, values_only=True)
            header = next(rows)
            for pos, expected in cabeceras.items():
                if header[pos-1] != expected:
                    raise ValueError(f"Esquema inesperado en {sheet}, columna {pos}: {header[pos-1]!r}")
            records = []
            for row_number, row in enumerate(rows, 2):
                if any(v is not None for v in row):
                    records.append([*row, row_number])
            # Nombres posicionales evitan colisiones y encabezados desplazados.
            return pd.DataFrame(records, columns=[f"c{i}" for i in range(1, ncols+1)]+["_fila"])
        finally:
            wb.close()


def leer_cache_historica(path):
    """Lee la caché histórica por su esquema, sin ejecutar macros ni Excel.

    Recupera los valores sharedItems y los índices <x>. Resuelve el archivo de
    registros mediante relaciones OOXML, no por una posición de hoja visible.
    """
    import posixpath
    with ZipFile(path) as z:
        candidates = []
        for name in z.namelist():
            if re.fullmatch(r"xl/pivotCache/pivotCacheDefinition\d+\.xml", name):
                definition = ET.fromstring(z.read(name))
                fields = definition.find("m:cacheFields", NS)
                names = [f.get("name") for f in fields]
                if {"Number", "Problem Category", "Participant 2", "EQ Type"}.issubset(names):
                    candidates.append((name, definition, fields, names))
        if len(candidates) != 1:
            raise ValueError(f"Se esperaba una caché histórica; encontradas: {len(candidates)}")
        name, definition, fields, names = candidates[0]
        relpath = posixpath.join(posixpath.dirname(name), "_rels", posixpath.basename(name)+".rels")
        relations = ET.fromstring(z.read(relpath))
        relid = definition.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id")
        targets = [r.get("Target") for r in relations if r.get("Id") == relid]
        if len(targets) != 1:
            raise ValueError("Relación de registros de caché ausente o ambigua")
        target = targets[0]
        recordpath = target.lstrip("/") if target.startswith("/") else posixpath.normpath(posixpath.join(posixpath.dirname(name), target))

        def value(el):
            kind = el.tag.rsplit("}", 1)[-1]
            v = el.get("v")
            if kind in {"m", "e"}:
                return None
            if kind == "n":
                return float(v)
            if kind == "b":
                return v == "1"
            return v

        shared = []
        for field in fields:
            items = field.find("m:sharedItems", NS)
            shared.append([value(el) for el in items] if items is not None else [])
        records = ET.fromstring(z.read(recordpath))
        rows = []
        for i, record in enumerate(records, 1):
            if len(record) != len(names):
                raise ValueError(f"Registro de caché {i} con ancho inesperado")
            row = [shared[j][int(el.get("v"))] if el.tag.endswith("}x") else value(el) for j, el in enumerate(record)]
            rows.append(row+[i])
        return pd.DataFrame(rows, columns=names+["_fila"]), name, recordpath


def cargar_fuentes(originales):
    originales = Path(originales).resolve()
    paths = [originales/n for n in NOMBRES]
    for path in paths:
        if not path.is_file():
            raise FileNotFoundError(f"Falta el original local: {path}")
    raw = {
        "tickets": leer_hoja(paths[1], "Data", 44, {1:"Number", 6:"Opened", 20:"Equipment ID", 26:"EQ Type"}),
        "paros": leer_hoja(paths[0], "2024", 28, {1:"Equipo", 2:"Opened", 3:"Update", 5:"Ticket", 21:"2nd class 29"}),
        "historico_2023": leer_hoja(paths[1], "2020-2021", 40, {1:"Number", 6:"Opened", 25:"im"}),
    }
    raw["historico_cache"], definition, records = leer_cache_historica(paths[1])
    manifest = {"fuentes": [{"archivo":p.name,"sha256":sha256(p),"bytes":p.stat().st_size} for p in paths],
                "cache_definicion":definition,"cache_registros":records,
                "filas_fuente":{k:len(v) for k,v in raw.items()}}
    return raw, manifest


class Reglas:
    def __init__(self, carpeta=HERE):
        carpeta = Path(carpeta)
        self.config = json.loads((carpeta/"reglas.json").read_text())
        self.schemas = json.loads((carpeta/"esquemas.json").read_text())
        cat = pd.read_csv(carpeta/"equivalencias.csv", keep_default_na=False)
        if cat.duplicated(["tabla","campo","original"]).any():
            raise ValueError("Catálogo con claves duplicadas")
        self.aliases = {(r.tabla,r.campo,r.original):r.normalizado or None for r in cat.itertuples()}

    def normalizar(self, series, tabla, campo):
        return series.map(texto).map(lambda v:self.aliases.get((tabla,campo,v),v))

    def correctivo(self, series):
        no = set(self.config["clases_no_correctivas"])
        return series.map(lambda v:None if pd.isna(v) else ("Not corrective" if v in no else "Corrective"))


def calendario(df, columna):
    ts = df[columna]
    df["Year"] = ts.dt.year
    df["Month"] = ts.dt.month
    df["Year-Month"] = ts.dt.strftime("%Y-%m")
    iso = ts.dt.isocalendar()
    df["ISO week"] = iso.year.astype(str)+"-W"+iso.week.astype(str).str.zfill(2)
    df["Weekday"] = ts.dt.weekday.map(dict(enumerate(["Mon","Tue","Wed","Thu","Fri","Sat","Sun"])))
    df["Hour"] = ts.dt.hour
    return df


def asset(df):
    return df["Equipment type"].fillna("Unknown")+" - "+df["Cell"].fillna("Unknown")


def fechas(series):
    # No interpretar números como nanosegundos ni palabras como fechas.
    return pd.to_datetime(series.map(lambda v:v if isinstance(v,(datetime,date,pd.Timestamp)) or (isinstance(v,str) and re.match(r"\d{4}-\d{2}-\d{2}",v)) else None), errors="coerce", format="mixed")


def horas_historicas(value):
    if pd.isna(value) or value == "":
        return np.nan
    if isinstance(value, time):
        return round(value.hour+value.minute/60+value.second/3600,4)
    if isinstance(value,str) and re.fullmatch(r"\d+:\d{2}:\d{2}",value):
        hh,mm,ss = map(int,value.split(":"))
        return round(hh+mm/60+ss/3600,4)
    # No convertir silenciosamente un formato no reconocido.
    return np.nan


def tickets_recientes(raw, reglas):
    r = raw.copy()
    valid = r.c1.map(texto).str.fullmatch(r"REQ-\d+",na=False)
    excluded = r.loc[~valid,["_fila","c1"]].rename(columns={"c1":"Ticket"})
    r = r[valid].copy()
    # Mayoría: primera aparición de cada ticket. Dos excepciones explícitas.
    selected = r.drop_duplicates("c1",keep="first").copy()
    for ticket in reglas.config["seleccion_ticket_ultima_fila"]:
        group = r[r.c1==ticket]
        if len(group)>1:
            selected.loc[selected.c1==ticket,:] = group.iloc[-1].values
    selected["c18"]=selected.c18.where(selected.c18.map(texto).notna(),selected.c19)
    mapping={"Ticket":1,"State":2,"Assignment status":8,"Equipment ID":20,
             "Equipment name (as recorded)":3,"Cell":18,"Equipment type":26,
             "Machine status at request":15,"Functional area":11,"Major code":12,
             "Minor code":13,"Subsystem":27,"Device / part":28,"Failure class":29,
             "Description":9,"Work done (close notes)":17,"Requested by":10,"Currency":24}
    result=pd.DataFrame({col:reglas.normalizar(selected[f"c{n}"],"tickets",col) for col,n in mapping.items()})
    result["Opened"]=fechas(selected.c6)
    result["Last updated"]=fechas(selected.c5)
    result["Hours opened to last update"]=((result["Last updated"]-result.Opened).dt.total_seconds()/3600).round(3)
    result["Repair time (h)"]=pd.to_numeric(selected.c7,errors="coerce")
    result["Cost (as recorded)"]=pd.to_numeric(selected.c23,errors="coerce")
    result["Asset"]=asset(result)
    result["Corrective?"]=reglas.correctivo(result["Failure class"])
    result["_fila"]=selected._fila
    result=calendario(result,"Opened").sort_values("Opened",ascending=False,kind="stable").reset_index(drop=True)
    chosen=set(selected._fila)
    duplicates=r[r.c1.duplicated(False)][["_fila","c1","c13"]].rename(columns={"c1":"Ticket","c13":"Minor code fuente"})
    duplicates["conservada"]=duplicates._fila.isin(chosen)
    return result, excluded, duplicates


def paros(raw, tickets, reglas):
    r=raw.copy()
    r["_ticket"]=r.c5.map(texto).where(r.c5.map(texto).str.fullmatch(r"REQ-\d+",na=False))
    # Compatibilidad EDA: preferir REQ, después menor ID lexicográfico.
    # No es una regla validada de identidad de evento. Se guardan todas las
    # filas de claves repetidas para poder revertir esta decisión.
    r["_valid"]=r._ticket.notna()
    selected=r.sort_values(["_valid","c5"],ascending=[False,True],kind="stable").drop_duplicates(["c1","c2","c3"])
    chosen=set(selected._fila)
    duplicates=r[r.duplicated(["c1","c2","c3"],False)][["_fila","c1","c2","c3","c5","c13"]].copy()
    duplicates.columns=["_fila","Cell","Stop start","Stop end","Ticket fuente","Equipment type fuente"]
    duplicates["conservada"]=duplicates._fila.isin(chosen)
    mapping={"Cell":1,"Equipment type":13,"Reason (as recorded)":4,"Minor code":7,
             "Subsystem":14,"Device / part":18,"Failure class":21,"Brand":27,"Model":28,
             "Description":8,"Work done (close notes)":9}
    result=pd.DataFrame({col:reglas.normalizar(selected[f"c{n}"],"paros",col) for col,n in mapping.items()})
    result["Ticket"]=selected._ticket
    result["Has ticket?"]=np.where(result.Ticket.notna(),"Yes","No")
    result["No-ticket note"]=selected.c5.map(texto).map(lambda v:re.sub(r"^Sin Ticket\s*-?\s*","",v,flags=re.I) or None if v and not re.fullmatch(r"REQ-\d+",v) else None)
    result["Equipment type source"]=np.where(result["Equipment type"].notna(),"Recorded",None)
    lookup=tickets.set_index("Ticket")
    linked=result.Ticket.map(lookup["Equipment type"])
    use=result["Equipment type"].isna() & linked.notna()
    result.loc[use,"Equipment type"]=linked[use]
    result.loc[use,"Equipment type source"]="From linked ticket"
    inferred=result["No-ticket note"].map(reglas.config["inferencias_tipo_por_nota"])
    use=result["Equipment type"].isna() & inferred.notna()
    result.loc[use,"Equipment type"]=inferred[use]
    result.loc[use,"Equipment type source"]="Inferred from no-ticket note"
    result["Asset"]=asset(result)
    result["Equipment ID"]=result.Ticket.map(lookup["Equipment ID"])
    result["Stop start"]=fechas(selected.c2)
    result["Stop end"]=fechas(selected.c3)
    result["Downtime (h)"]=((result["Stop end"]-result["Stop start"]).dt.total_seconds()/3600).round(4)
    result["Stop category"]=result["Reason (as recorded)"].map(reglas.config["categorias_paro"])
    if result["Stop category"].isna().any():
        raise ValueError("Razón de paro nueva: actualizar categorías explícitamente")
    result["Corrective?"]=reglas.correctivo(result["Failure class"])
    external=result["Failure class"].eq("Building supply Failure") | result["No-ticket note"].fillna("").str.contains("suministros de edificio",case=False)
    result["External supply stop?"]=np.where(external,"Yes","No")
    result["_fila"]=selected._fila
    # IDs ordinales de compatibilidad; no son claves estables ante nuevos datos.
    result=result.sort_values(["Stop start","_fila"],kind="stable").reset_index(drop=True)
    result["Stop ID"]=[f"STOP-{i:05d}" for i in range(1,len(result)+1)]
    previous=result.groupby("Asset")["Stop end"].shift()
    gap=(result["Stop start"]-previous).dt.total_seconds()/3600
    result["Hours since previous stop ended (same asset)"]=gap.where(gap>=0).round(3)
    result=calendario(result,"Stop start").sort_values("Stop start",ascending=False,kind="stable").reset_index(drop=True)
    return result, duplicates


def historico(raw, reglas):
    frames=[]
    for context in ["historico_2023","historico_cache"]:
        r=raw[context].copy()
        if context=="historico_2023":
            r["c17"]=r.c17.where(r.c17.map(texto).notna(),r.c18)
            mapping={"Ticket":"c1","State":"c2","Equipment name (as recorded)":"c3","Cell":"c17",
                     "Equipment type":"c25","Problem category":"c11","Class":"c12","Problem type":"c14",
                     "Subsystem":"c26","Device / part":"c27","In production?":"c23","Description":"c9",
                     "Work done (close notes)":"c16","Assigned to":"c4","Requested by":"c10"}
            opened,updated,repair="c6","c5","c7"
            source="MTNC Jan-Feb 2023 (tab 2020-2021)"
        else:
            r["Location"]=r.Location.where(r.Location.map(texto).notna(),r["Equipment Location"])
            mapping={"Ticket":"Number","State":"State","Equipment name (as recorded)":"Equipment Name","Cell":"Location",
                     "Equipment type":"EQ Type","Problem category":"Problem Category","Class":"Class","Problem type":"Problem Type",
                     "Subsystem":" Sub Sistema","Device / part":"Dispositivo","In production?":"In Production","Description":"Description",
                     "Work done (close notes)":"Work Description (Close Details)","Assigned to":"Assigned to","Requested by":"Requested for"}
            opened,updated,repair="Opened","Updated","Repair Time"
            source="MTNC 2020-2021 (recovered from pivot cache)"
        r=r[r[mapping["Ticket"]].map(texto).notna()].copy()
        result=pd.DataFrame({col:reglas.normalizar(r[src],context,col) for col,src in mapping.items()})
        result["In production?"]=result["In production?"].where(result["In production?"].isin(["Yes","No"]))
        result["Source"]=source
        result["Opened"]=fechas(r[opened]); result["Last updated"]=fechas(r[updated])
        result["Repair time (h)"]=r[repair].map(horas_historicas)
        result["Asset"]=asset(result)
        result["_fila"]=r._fila
        result["_origen"]=context
        frames.append(calendario(result,"Opened"))
    return pd.concat(frames,ignore_index=True).sort_values("Opened",ascending=False,kind="stable").reset_index(drop=True)


def moda(series):
    values=series.dropna()
    return Counter(values).most_common(1)[0][0] if len(values) else None


def resumenes(t,s,h,reglas):
    rows=[]
    for name in sorted(set(t.Asset)|set(s.Asset)):
        tt=t[t.Asset==name];ss=s[s.Asset==name];hh=h[h.Asset==name]
        combined=pd.concat([tt,ss],ignore_index=True)
        row={"Asset":name,"Equipment type":moda(combined["Equipment type"]),"Cell":moda(combined.Cell),
             "Equipment ID (most used)":moda(tt["Equipment ID"]),"Brand":moda(ss.Brand),"Model":moda(ss.Model),
             "Tickets 2025-26":len(tt),"Down tickets 2025-26":int(tt["Machine status at request"].eq("Down").sum()),
             "Downtime stops":len(ss),"Downtime hours":ss["Downtime (h)"].sum(),
             "Corrective-failure hours":ss.loc[ss["Stop category"].eq("Corrective failure"),"Downtime (h)"].sum(),
             "Changeover-failure hours":ss.loc[ss["Stop category"].eq("Failure during changeover"),"Downtime (h)"].sum(),
             "Avg hours per stop":ss["Downtime (h)"].mean() if len(ss) else 0,
             "First ticket 2025-26":tt.Opened.min(),"Last ticket 2025-26":tt.Opened.max(),"Tickets 2020-2023":len(hh)}
        rows.append(row)
    assets=pd.DataFrame(rows).sort_values(["Downtime hours","Asset"],ascending=[False,True],kind="stable").reset_index(drop=True)
    rows=[]
    for month in sorted(set(t["Year-Month"])|set(s["Year-Month"])):
        tt=t[t["Year-Month"]==month];ss=s[s["Year-Month"]==month]
        rows.append({"Year-Month":month,"Tickets":len(tt),"Down tickets":int(tt["Machine status at request"].eq("Down").sum()),
                     "Tickets missing subsystem":int(tt.Subsystem.isna().sum()),"% missing subsystem":tt.Subsystem.isna().mean(),
                     "Downtime stops":len(ss),"Downtime hours":ss["Downtime (h)"].sum(),
                     "Corrective-failure hours":ss.loc[ss["Stop category"].eq("Corrective failure"),"Downtime (h)"].sum(),
                     "Changeover-failure hours":ss.loc[ss["Stop category"].eq("Failure during changeover"),"Downtime (h)"].sum(),
                     "External-supply hours":ss.loc[ss["External supply stop?"].eq("Yes"),"Downtime (h)"].sum(),
                     "Stops without ticket":int(ss.Ticket.isna().sum())})
    monthly=pd.DataFrame(rows)
    total={col:monthly[col].sum() for col in monthly if col not in {"Year-Month","% missing subsystem"}}
    total.update({"Year-Month":"Total","% missing subsystem":t.Subsystem.isna().mean()})
    monthly=pd.concat([monthly,pd.DataFrame([total])],ignore_index=True)
    return assets[reglas.schemas["Assets"]],monthly[reglas.schemas["Monthly_Summary"]]


def generar(raw, reglas=None):
    reglas=reglas or Reglas()
    t,excluded,dupt=tickets_recientes(raw["tickets"],reglas)
    s,dups=paros(raw["paros"],t,reglas)
    h=historico(raw,reglas)
    return consolidar(t,s,h,excluded,dupt,dups,reglas)


def consolidar(t,s,h,excluded,dupt,dups,reglas):
    """Agrega enlaces, intervalos y resúmenes a las tablas ya normalizadas."""
    t=t.copy();s=s.copy();h=h.copy()
    linked=s.groupby("Ticket")["Downtime (h)"].agg(["size","sum"])
    t["Downtime stops (linked)"]=t.Ticket.map(linked["size"]).fillna(0).astype(int)
    t["Downtime hours (linked)"]=t.Ticket.map(linked["sum"]).fillna(0).round(4)
    valid=t[t.State!="Cancelled"].sort_values("Opened",kind="stable")
    gap=valid.groupby("Asset").Opened.diff().dt.total_seconds()/86400
    t["Days since previous ticket (same asset)"]=gap.round(3).reindex(t.index)
    assets,monthly=resumenes(t,s,h,reglas)
    lineage=[]
    for name,df in [("Tickets_2025_2026",t),("Downtime_2025_2026",s),("Tickets_2020_2023",h)]:
        key="Stop ID" if name.startswith("Downtime") else "Ticket"
        for _,row in df.iterrows():
            origin=row.get("_origen","paros" if key=="Stop ID" else "tickets")
            lineage.append({"tabla":name,"id":row[key],"origen":origin,"fila_o_registro":int(row._fila)})
    tables={"Tickets_2025_2026":t[reglas.schemas["Tickets_2025_2026"]],
            "Downtime_2025_2026":s[reglas.schemas["Downtime_2025_2026"]],
            "Tickets_2020_2023":h[reglas.schemas["Tickets_2020_2023"]],"Assets":assets,"Monthly_Summary":monthly}
    audit={"tickets_excluidos":excluded,"tickets_repetidos":dupt,"paros_repetidos":dups,"trazabilidad":pd.DataFrame(lineage)}
    return tables,audit


def validar(tables):
    """Controles aritméticos y de integridad; independientes de Datos_Limpios."""
    t=tables["Tickets_2025_2026"];s=tables["Downtime_2025_2026"];h=tables["Tickets_2020_2023"]
    a=tables["Assets"];m=tables["Monthly_Summary"]
    checks=[]
    def check(nombre,ok):
        checks.append({"control":nombre,"cumple":bool(ok)})
    for name,df,key in [("tickets recientes",t,"Ticket"),("paros",s,"Stop ID"),("histórico",h,"Ticket"),("activos",a,"Asset")]:
        check(f"Clave única y no nula: {name}",df[key].notna().all() and not df[key].duplicated().any())
    for name,df,key in [("tickets",t,"Opened"),("paros",s,"Stop start"),("histórico",h,"Opened")]:
        check(f"Fechas válidas: {name}",df[key].notna().all())
        check(f"Calendario consistente: {name}",(df["Year-Month"]==df[key].dt.strftime("%Y-%m")).all())
    hours=(s["Stop end"]-s["Stop start"]).dt.total_seconds()/3600
    check("Duración positiva y extremos válidos",s["Stop end"].notna().all() and hours.gt(0).all())
    check("Duración reconstruida desde fechas",np.allclose(s["Downtime (h)"],hours,atol=.0000501,rtol=0))
    grouped=s.groupby("Ticket")["Downtime (h)"].agg(["size","sum"])
    check("Número de paros por ticket",(t["Downtime stops (linked)"]==t.Ticket.map(grouped["size"]).fillna(0)).all())
    check("Horas de paro por ticket",np.allclose(t["Downtime hours (linked)"],t.Ticket.map(grouped["sum"]).fillna(0),atol=1e-8,rtol=0))
    check("Catálogo cubre tickets y paros",set(a.Asset)==set(t.Asset)|set(s.Asset))
    check("Resumen por activo conserva horas",np.isclose(a["Downtime hours"].sum(),s["Downtime (h)"].sum(),atol=1e-8,rtol=0))
    check("Resumen por activo conserva tickets",a["Tickets 2025-26"].sum()==len(t))
    months=m[m["Year-Month"]!="Total"]
    check("Resumen mensual conserva horas",np.isclose(months["Downtime hours"].sum(),s["Downtime (h)"].sum(),atol=1e-8,rtol=0))
    check("Resumen mensual conserva paros",months["Downtime stops"].sum()==len(s))
    for name,df in tables.items():
        errors=df.select_dtypes(include="object").isin(["#REF!","#VALUE!","#DIV/0!","#N/A"]).any().any()
        check(f"Sin errores Excel literales: {name}",not errors)
    checks=pd.DataFrame(checks)
    if not checks.cumple.all():
        raise AssertionError(checks[~checks.cumple].to_string(index=False))
    return checks


def incidencias(tables):
    """Señala limitaciones. No cambia filas ni genera etiquetas predictivas."""
    t=tables["Tickets_2025_2026"];s=tables["Downtime_2025_2026"]
    rows=[]
    def add(tipo,tabla,ids,detalle):
        rows.extend({"tipo":tipo,"tabla":tabla,"id":v,"detalle":detalle} for v in ids)
    add("paro_sin_ticket","Downtime_2025_2026",s.loc[s.Ticket.isna(),"Stop ID"],"No implica que no haya falla")
    add("ticket_no_encontrado","Downtime_2025_2026",s.loc[s.Ticket.notna()&~s.Ticket.isin(t.Ticket),"Stop ID"],"Revisar cobertura de fuentes")
    joined=s.merge(t[["Ticket","Asset","Opened","State"]],on="Ticket",suffixes=("_paro","_ticket"))
    add("asset_no_coincide","Downtime_2025_2026",joined.loc[joined.Asset_paro!=joined.Asset_ticket,"Stop ID"],"Validar vínculo entre equipos/celdas")
    add("paro_anterior_al_ticket","Downtime_2025_2026",joined.loc[joined["Stop start"]<joined.Opened,"Stop ID"],"Los datos del ticket podrían no estar disponibles al inicio del paro")
    add("ticket_cancelado_con_paro","Downtime_2025_2026",joined.loc[joined.State.eq("Cancelled"),"Stop ID"],"Definir tratamiento con Flex")
    group=t.groupby("Asset")["Equipment ID"].nunique()
    add("asset_con_varios_ids","Assets",group[group>1].index,"Asset no garantiza una máquina física")
    group=t.groupby("Equipment ID").Asset.nunique()
    add("id_en_varios_assets","Tickets_2025_2026",group[group>1].index,"Posibles cambios de ubicación o inconsistencias")
    chrono=s.sort_values("Stop start",kind="stable")
    prev=chrono.groupby("Asset")["Stop end"].shift()
    add("solapamiento","Downtime_2025_2026",chrono.loc[chrono["Stop start"]<prev,"Stop ID"],"Intervalo heredado sustituido por nulo; no equivale al primer evento")
    mask=s["Stop category"].eq("Corrective failure")&s["Corrective?"].eq("Not corrective")
    add("categoria_no_coincide_con_clase","Downtime_2025_2026",s.loc[mask,"Stop ID"],"No usar categoría como etiqueta de falla sin validar")
    return pd.DataFrame(rows,columns=["tipo","tabla","id","detalle"])


def huella_tablas(tables):
    """Huella lógica: evita diferencias del ZIP XLSX por hora de guardado."""
    hashes={}
    for name,df in tables.items():
        payload=df.to_json(orient="split",date_format="iso",date_unit="ms",force_ascii=False,double_precision=15)
        hashes[name]=hashlib.sha256(payload.encode()).hexdigest()
    return hashes


def exportar(tables,path):
    """Exportación portable Python solicitada para ejecutar desde el notebook.

    Resúmenes materializados: evita fórmulas sin caché al abrir con pandas.
    Texto libre se escribe como texto, nunca como fórmula ni enlace automático.
    """
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    temp=path.with_name(path.stem+".tmp.xlsx")
    try:
        with pd.ExcelWriter(temp,engine="xlsxwriter",datetime_format="yyyy-mm-dd hh:mm:ss.000",date_format="yyyy-mm-dd",
                            engine_kwargs={"options":{"strings_to_formulas":False,"strings_to_urls":False}}) as writer:
            book=writer.book
            header=book.add_format({"bold":True,"font_color":"#FFFFFF","bg_color":"#24476A","text_wrap":True,"valign":"vcenter"})
            textfmt=book.add_format({"valign":"top"})
            number=book.add_format({"num_format":"0.0000","valign":"top"})
            pct=book.add_format({"num_format":"0.0%","valign":"top"})
            for name,df in tables.items():
                df.to_excel(writer,sheet_name=name,index=False)
                ws=writer.sheets[name]
                ws.freeze_panes(1,1);ws.autofilter(0,0,len(df),len(df.columns)-1)
                ws.set_row(0,48)
                for j,col in enumerate(df.columns):
                    ws.write(0,j,col,header)
                    if col in {"Description","Work done (close notes)"}:width=65
                    elif "date" in col.lower() or col in {"Opened","Stop start","Stop end"} or col.startswith(("First ticket","Last ticket")):width=25
                    elif col in {"Asset","Source","Failure class","Minor code","Major code","Subsystem","Device / part","Reason (as recorded)"}:width=35
                    else:width=23
                    fmt=pct if col.startswith("%") else number if col in {"Downtime (h)","Repair time (h)","Downtime hours","Downtime hours (linked)","Hours opened to last update","Days since previous ticket (same asset)","Hours since previous stop ended (same asset)","Avg hours per stop","Corrective-failure hours","Changeover-failure hours","External-supply hours"} else textfmt
                    ws.set_column(j,j,width,fmt)
                if name=="Monthly_Summary":
                    ws.set_row(len(df),20,book.add_format({"bold":True,"bg_color":"#E9EFF5"}))
        temp.replace(path)
    finally:
        if temp.exists():temp.unlink()
    return path


def guardar_reportes(folder,tables,audit,manifest,checks,comparison=None,differences=None):
    folder=Path(folder);folder.mkdir(parents=True,exist_ok=True)
    for name,df in audit.items():df.to_csv(folder/f"{name}.csv",index=False)
    issues=incidencias(tables);issues.to_csv(folder/"incidencias.csv",index=False)
    checks.to_csv(folder/"controles.csv",index=False)
    if comparison is not None:comparison.to_csv(folder/"comparacion.csv",index=False)
    if differences is not None:differences.to_csv(folder/"diferencias.csv",index=False)
    result=dict(manifest)
    result.update({"version_reglas":Reglas().config["version"],
                   "versiones":{"python":platform.python_version(),"pandas":pd.__version__,"numpy":np.__version__,"openpyxl":openpyxl.__version__},
                   "codigo_y_reglas":{p.name:sha256(p) for p in [HERE/"preprocesamiento.py",HERE/"reglas.json",HERE/"esquemas.json",HERE/"equivalencias.csv"]},
                   "huellas_logicas":huella_tablas(tables),"filas_salida":{n:len(df) for n,df in tables.items()},
                   "controles_correctos":int(checks.cumple.sum()),"controles_totales":len(checks),
                   "incidencias_por_tipo":issues.tipo.value_counts().to_dict(),
                   "comparacion":comparison.to_dict("records") if comparison is not None else None,
                   "listo_para_modelado":False,
                   "pendiente":"Validar variables, identidad de máquina y etiqueta/horizonte; construir conjunto temporal sin fuga de información."})
    (folder/"manifiesto.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
    return result


def verificar_exportacion(tables,path):
    """Reabre el Excel y verifica todas las columnas, también los resúmenes."""
    wb=openpyxl.load_workbook(path,read_only=True,data_only=True)
    results=[]
    try:
        if wb.sheetnames!=list(tables):
            raise AssertionError("Hojas inesperadas en el archivo exportado")
        for name,expected in tables.items():
            rows=list(wb[name].values)
            actual=pd.DataFrame(rows[1:],columns=rows[0])
            # Excel almacena fechas sin zona horaria y con resolución de ms.
            wanted=expected.reset_index(drop=True).copy()
            for col in wanted.select_dtypes(include="datetime"):
                wanted[col]=wanted[col].dt.round("ms")
                actual[col]=pd.to_datetime(actual[col])
            # None y NaN representan la misma celda vacía al leer Excel.
            actual=actual.where(actual.notna(),np.nan)
            wanted=wanted.where(wanted.notna(),np.nan)
            pd.testing.assert_frame_equal(actual,wanted,check_dtype=False,
                                          check_exact=False,atol=1e-8,rtol=1e-12)
            results.append({"hoja":name,"filas":len(actual),"columnas":len(actual.columns),"relectura":"Correcta"})
    finally:
        wb.close()
    return pd.DataFrame(results)


def comparar(tables, referencia):
    """Auditoría posterior. No devuelve datos para generar ni repara discrepancias.

    Tolerancias: 1 ms en fecha/hora, 1e-8 en números. Nulos equivalentes.
    Assets: solo atributos A:F; las métricas de referencia son fórmulas sin cache.
    Monthly_Summary: esquema/meses; se verifican agregados independientemente.
    """
    results=[]; differences=[]
    wb=openpyxl.load_workbook(referencia,read_only=True,data_only=True)
    try:
        for name,actual in tables.items():
            rows=list(wb[name].values)
            ref=pd.DataFrame(rows[1:],columns=rows[0]).dropna(how="all")
            key={"Tickets_2025_2026":"Ticket","Downtime_2025_2026":"Stop ID","Tickets_2020_2023":"Ticket","Assets":"Asset","Monthly_Summary":"Year-Month"}[name]
            if name=="Monthly_Summary":
                ref=ref[ref[key].astype(str).str.fullmatch(r"\d{4}-\d{2}|Total")]
                cols=[key]
            else:
                cols=list(ref.columns[:6]) if name=="Assets" else list(ref.columns)
            if actual[key].duplicated().any() or ref[key].duplicated().any():
                raise ValueError(f"Clave de comparación duplicada: {name}/{key}")
            a=actual.set_index(key);b=ref.set_index(key)
            missing=b.index.difference(a.index);extra=a.index.difference(b.index)
            for label,keys in [("falta_en_salida",missing),("solo_en_salida",extra)]:
                for id_ in keys: differences.append({"tabla":name,"id":id_,"campo":key,"generado":None,"referencia":None,"tipo":label})
            common=b.index.intersection(a.index)
            for col in cols:
                if col==key:continue
                for id_,x,y in zip(common,a.loc[common,col],b.loc[common,col]):
                    if pd.isna(x) and pd.isna(y):equal=True
                    elif pd.isna(x) or pd.isna(y):equal=False
                    elif isinstance(x,(datetime,date,pd.Timestamp)) and isinstance(y,(datetime,date,pd.Timestamp)):
                        equal=abs((pd.Timestamp(x)-pd.Timestamp(y)).total_seconds())<=.001
                    elif isinstance(x,(int,float,np.number)) and isinstance(y,(int,float,np.number)):
                        equal=abs(x-y)<=1e-8
                    else:equal=str(x)==str(y)
                    if not equal:differences.append({"tabla":name,"id":id_,"campo":col,"generado":x,"referencia":y,"tipo":"valor"})
            count=sum(v["tabla"]==name for v in differences)
            results.append({"tabla":name,"filas_generadas":len(actual),"filas_referencia":len(ref),"columnas_comparadas":len(cols),"diferencias":count})
    finally:
        wb.close()
    return pd.DataFrame(results),pd.DataFrame(differences,columns=["tabla","id","campo","generado","referencia","tipo"])
