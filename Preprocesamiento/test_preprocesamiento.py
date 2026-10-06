"""Pruebas de reproducción desde fuentes locales. No requieren escribir archivos."""
import os
from pathlib import Path
import sys
import unittest

import numpy as np
import pandas as pd

sys.path.insert(0,str(Path(__file__).resolve().parent))
from preprocesamiento import (cargar_fuentes, generar, comparar, validar,
                             incidencias, horas_historicas, texto)

ROOT=Path(__file__).resolve().parents[1]


class TransformacionesBasicas(unittest.TestCase):
    def test_duracion_mayor_a_un_dia(self):
        self.assertEqual(horas_historicas("25:30:00"),25.5)
        self.assertEqual(horas_historicas("00:00:00"),0.0)
        self.assertTrue(np.isnan(horas_historicas("")))
        self.assertTrue(np.isnan(horas_historicas("pendiente")))

    def test_errores_no_se_vuelven_ceros(self):
        self.assertIsNone(texto("#N/A"))
        self.assertIsNone(texto("#REF!"))
        self.assertEqual(texto(0,cero_nulo=False),"0")
        self.assertEqual(texto("nota_x000a_"),"nota\n")


class Integracion(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        originales=Path(os.environ.get("FLEX_ORIGINALES",ROOT/"Originales"))
        cls.raw,cls.manifest=cargar_fuentes(originales)
        cls.tables,cls.audit=generar(cls.raw)

    def test_integridad_y_agregados(self):
        self.assertTrue(validar(self.tables).cumple.all())

    def test_reproduccion_con_referencia(self):
        path=ROOT/"Datos"/"Datos_Limpios.xlsx"
        if not path.exists():self.skipTest("Sin referencia manual: no se verifica equivalencia")
        summary,diff=comparar(self.tables,path)
        self.assertEqual(len(diff),0,diff.head(10).to_string(index=False))
        self.assertTrue(summary.filas_generadas.eq(summary.filas_referencia).all())

    def test_trazabilidad_cubre_todas_las_filas_de_eventos(self):
        trace=self.audit["trazabilidad"]
        for name in ["Tickets_2025_2026","Downtime_2025_2026","Tickets_2020_2023"]:
            subset=trace[trace.tabla==name]
            self.assertEqual(len(subset),len(self.tables[name]))
            self.assertFalse(subset.id.duplicated().any())
            self.assertTrue(subset.fila_o_registro.ge(1).all())

    def test_se_preservan_los_conflictos_de_deduplicacion(self):
        raw=self.raw["paros"]
        expected=raw[raw.duplicated(["c1","c2","c3"],False)]
        audited=self.audit["paros_repetidos"]
        self.assertEqual(set(expected._fila),set(audited._fila))
        for _,group in audited.groupby(["Cell","Stop start","Stop end"]):
            self.assertEqual(int(group.conservada.sum()),1)

    def test_cada_ticket_conservado_procede_de_fuente(self):
        t=self.tables["Tickets_2025_2026"]
        self.assertTrue(t.Ticket.isin(self.raw["tickets"].c1).all())
        h=self.tables["Tickets_2020_2023"]
        ids=set(self.raw["historico_cache"].Number.dropna())|set(self.raw["historico_2023"].c1.dropna())
        self.assertTrue(h.Ticket.isin(ids).all())


if __name__=="__main__":
    unittest.main()
