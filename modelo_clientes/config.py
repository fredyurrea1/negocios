# config.py
from pathlib import Path

# ── Rutas principales ──────────────────────────────────────────────────────
BASE_PATH    = Path(r"C:\Users\CE03225\proyectos\modelo_clientes\BASE2.xlsx")
SHEET_NAME   = 0          # ← usa la PRIMERA hoja sin importar el nombre
SCORING_DATE = "2026-03-31"

DATA_DIR       = Path("data/processed")
OUTPUT_DIR     = Path("outputs")
METRICS_DIR    = OUTPUT_DIR / "model_metrics"
CALLCENTER_DIR = OUTPUT_DIR / "callcenter"

for path in [DATA_DIR, METRICS_DIR, CALLCENTER_DIR]:
    path.mkdir(parents=True, exist_ok=True)

# ── Nuevo enfoque: cliente que YA tiene póliza ────────────────────────────
ESTADOS_EXITO = {
    "emitido",
    "emitido con intermediario",
}

ESTADOS_PERDIDO = {
    "cierre perdido",
    "perdido",
    "no comprado",
    "no interesado",
    "perdido por competencia",
}

ESTADOS_EXCLUIR = {
    "lead",
    "posible cliente",
    "inspeccion",
    "inspección",
    "documentos",
    "pre emision",
    "pre emisión",
    "en modificacion",
    "en modificación",
}

# ── Variables de fuga ─────────────────────────────────────────────────────
VARS_FUGA = {
    "numero_de_poliza",
    "numero_poliza",
    "date_entered_emitido_autos_nuevos",
    "date_exited_emitido_autos_nuevos",
    "cumulative_time_in_emitido_autos_nuevos_hh_mm_ss",
    "latest_time_in_emitido_autos_nuevos_hh_mm_ss",
    "fecha_emision",
    "fecha_de_recaudo",
    "estado_recaudado",
    "valor_final_emitido",
    "poliza",
    "recibo_emitido",
}
