import sqlite3
from datetime import date, datetime
from pathlib import Path
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Cuaderno de Cargo · OTIN INEI", layout="wide")

st.markdown(
    """
    <style>
    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2.5rem;
        padding-left: clamp(0.75rem, 2.5vw, 2.5rem);
        padding-right: clamp(0.75rem, 2.5vw, 2.5rem);
        max-width: 100%;
    }
    .fila-detalle {
        overflow-wrap: anywhere;
        word-break: break-word;
        line-height: 1.45;
    }
    div[data-testid="stButton"] > button {
        white-space: normal;
        min-height: 2.4rem;
    }
    @media (max-width: 768px) {
        h1 {
            font-size: 1.45rem !important;
        }
        h3 {
            font-size: 1.15rem !important;
        }
        [data-testid="stHorizontalBlock"] {
            flex-wrap: wrap !important;
            gap: 0.5rem !important;
        }
        [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
            flex: 1 1 100% !important;
            width: 100% !important;
            min-width: 100% !important;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "cuaderno_cargo.db"

PERSONAS_BASE = [
    "Sr. Victor Cabello",
    "Jose Giron",
    "Fernando Encarnacion",
    "Sr. Juan Peralta",
    "Carlos Hernandez",
    "Mario Pinto",
    "Miguel Ramirez",
    "Jesus Ayala Rodriguez",
    "Sr. Santiago Garcia",
    "Srta. Bertha Arcondo",
    "Jorge Merma",
    "Mariano Lima",
    "Juan Trejo",
    "R. Rodriguez",
    "Marcos Rivas",
    "Marcos Araujo Jauregui",
    "Alexander Ortiz Magallanes",
    "Harold Orosco Vera",
    "Jose Lujan Huachuaco",
    "Ever Solorzano",
    "Steven Barrantes",
    "Joseph Rios Salinas",
    "Ivon Reyna",
    "Juan Flores Andia",
]

MATERIALES_REFERENCIA = [
    "ADAPTADOR M.2 NVME / SSD",
    "PONCHADORA PARA JACK RJ45 CAT 6 (IMPACT PUNCH DOWN TOOL)",
    "GENERADOR DE TONOS (FLUKE NETWORKS)",
    "DESARMADOR PLANO",
    "MULTIMETRO-MULTITESTER TRUPER DE CODIGO PATRIMONIAL: 93586",
    "JUEGO DE DESARMADORES (STREBITO) - TABLET",
    "ADAPTADOR WIRELESS PARA PROYECTOR OPTOMA",
    "PASTA TERMICA PARA PC (MIYAKO - EN CAJITA)",
    "PASTA TERMICA PARA PC (HALNZIYE - EN JERINGA)",
    "DISCO DURO 1TB BARRACUDA - SEAGATE",
    "WINCHA DE METAL 10M. - TRUPER",
    "ALCOHOL ISOPROPILICO (FERREQUIM)",
    "ALCOHOL EN GEL 1L - FACIL",
    "BORRADORES - VICTOR",
    "CANDADOS 40mm. - TRAVEX",
    "CINCEL 30 cm PARA ROTOMARTILLO - KAMASA (3 PUNTAS Y 2 PLANOS)",
    "CRIMPER - PROFIELD RJ45 // (MALA MARCA)",
    "EXTENSION DE CABLE USB - GREENTECH",
    "HISOPOS 200 PUNTAS 100 PALITOS - SANTOLEE",
    "JACK RJ45 CAT 6 (COMMSCOPE) // (MODELO AMP)",
    "JACK RJ45 CAT 6 (DIXON)",
    "JUEGO DE BROCAS Y CINCELES - TRUPER // (PARA PARED)",
    "JUEGO DE BROCAS Y SIERRAS BIMETALICAS 14 PIEZAS - TRUPER // (BROCA CIRCULAR PARA TALADRO)",
    "JUEGO DE PUNTAS x100 PIEZAS - TRUPER // (PARA DESARMADOR ELECTRICO)",
    "LUPA DE AUMENTO - BESCO",
    "PASTA PARA SOLDAR",
    "63 PASTA REFRIGERANTE - YNPJ / 25 TRAUTECH (JERINGA)",
    "PULSERA ANTIESTATICA - TAKEMA",
    "SILICONA 16,2 OZ - SYMONIZ",
    "TESTER DE CABLE DE RED - DATACOM",
    "TIRALINEAS Y GIS DE REPUESTO - TRUPER",
    "MOUSE PAD",
    "DESARMADOR ESTRELLA 1/4 IN X 6 IN (TRUPER)",
    "EXTENSION DE CABLE USB 2.0 DE 15 M // (NETCOM)",
    "PILA AAA x2 - ENERGIZER",
    "PILA CR2032 LITHIUM 3V - SONY",
    "SSD X 1 TB WG GREEN",
    "CD-RW",
    "CIZALLA TRUPER // 24\"",
    "SILICONAS FRISS",
    "GUANTES LATEX L CAJA x 100 - GOLDEN GLOVE",
    "CINTA ADHESIVA DOBLE CONTACTO 24 MM X 2.5 M // 12 UYUSTOOOLS Y 03 MOUNTING TAPE",
    "MEMORIA RAM DDR4 16GB - KINGSTONE",
    "MEMORIA RAM HYPERX DDR4 16GB - KINGSTONE",
    "BROCHAS DE 1\"",
    "BROCHAS DE 2\"",
    "WINCHA DE METAL 50M. - TRUPER",
    "ADAPTADOR EXTERNO 2.5",
    "EXTENSION DE CORRIENTE",
    "CINTA PARA DUCTO TRUPER",
    "TUBO CORRUGADO DE 1/2",
    "GRABADOR BLU-RAY - LG",
    "HDMI 2.1 30 METROS // LANCOM",
    "CABLE EXTENSION USB 3,0 15 METROS // NETCOM",
    "TESTER RJ45",
    "LINTERNA FRONTAL / OPALUX",
    "CRIMPING TOOL",
    "PONCHADORA PUNCH DOWN / WESTOR",
    "PONCHADORA COMMSCOPE / MODELO AMP",
    "AMPIRIMETRO / UNI-T",
    "CONECTOR PARA AUDIO XLR (MACHO)",
    "CONECTOR PARA AUDIO XLR (HEMBRA)",
    "CONECTOR PARA AUDIO XLR (MACHO) / NEUTRIX",
    "CONECTORES DE AUDIO AC3FDZ",
    "ADAPTADOR DE DISCO 3,5",
    "TESTEADOR DE SONIDO PARA CABLE DE RED (ROJO)",
    "CABLE HDMI 1.8 METROS / TRAUTECH",
    "HISOPO APLICADOR PUNTA ALGODON (CAJA X 95- ALFYMEDIX)",
    "LIMPIA CONTACTOS 24 3BSI / 13 VISTONY / 4 CRC",
    "PILAS AA RECARGABLE / OPALUX",
    "CARGADOR DE BATERIAS RECARGABLES PILAS Y BATERIAS",
    "TIJERA HOJALATERA KAMASA / PELAPOLLO",
    "DESOLDERING PUMP",
    "SOPORTE CON LUPA PARA CIRCUITOS / WESTOR",
    "PELADOR DE CABLE DE RED / TOOLS",
    "FACEPLATE / DIXON",
    "PILAS AAA / DURACELL",
    "ADAPTADOR USB-C 9 IN 1/ UGREEN",
    "USB-C 512 GB / SANDISK",
    "TESTEADOR DE SONIDO PARA CABLE DE RED (AZUL)",
    "TENAZAS",
    "PELADOR DE CABLE DE RED",
    "CINTILLO",
    "ALICATE UNIVERSAL DE 8\"",
    "ALICATE DE PINZA DE 5\"",
    "CAJA DE CONECTORES RJ45 X 100",
    "PROTECTORES DE CONEXION DE RJ45 X 100",
    "PASTA FLUX / FERREQUIM",
    "JUEGO DE DESARMADORES DE PRECISION X 6 PIEZAS / PRETUL",
    "ASPIRADOR REBOLT PROFESSIONAL 600 WATTS (IDOCK)",
]


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def _columnas_prestamos(conn: sqlite3.Connection) -> set[str]:
    return {r["name"] for r in conn.execute("PRAGMA table_info(prestamos)").fetchall()}


def init_db() -> None:
    with get_conn() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS prestamos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tipo_item TEXT NOT NULL,
                codigo_item TEXT NOT NULL DEFAULT '',
                descripcion_item TEXT NOT NULL,
                cantidad INTEGER NOT NULL DEFAULT 1,
                quien_lo_pidio TEXT NOT NULL DEFAULT '',
                quien_esta_prestando TEXT NOT NULL DEFAULT '',
                sede TEXT NOT NULL DEFAULT 'SEDE CENTRAL',
                area_lleva TEXT NOT NULL DEFAULT '',
                fecha_prestamo TEXT NOT NULL DEFAULT '',
                estado TEXT NOT NULL DEFAULT 'PRESTADO',
                fecha_devolucion TEXT NOT NULL DEFAULT ''
            )
            """
        )
        cols = _columnas_prestamos(conn)
        for col_name in [
            "quien_lo_pidio",
            "quien_esta_prestando",
            "area_lleva",
            "fecha_prestamo",
            "fecha_devolucion",
        ]:
            if col_name not in cols:
                conn.execute(f"ALTER TABLE prestamos ADD COLUMN {col_name} TEXT NOT NULL DEFAULT ''")

        cols = _columnas_prestamos(conn)
        if "quien_pide" in cols and "quien_lo_pidio" in cols:
            conn.execute(
                """
                UPDATE prestamos
                SET quien_lo_pidio = COALESCE(NULLIF(quien_lo_pidio, ''), quien_pide, '')
                WHERE quien_lo_pidio = '' OR quien_lo_pidio IS NULL
                """
            )
        if "quien_lo_hizo" in cols and "quien_esta_prestando" in cols:
            conn.execute(
                """
                UPDATE prestamos
                SET quien_esta_prestando = COALESCE(NULLIF(quien_esta_prestando, ''), quien_lo_hizo, '')
                WHERE quien_esta_prestando = '' OR quien_esta_prestando IS NULL
                """
            )
        if "fecha" in cols and "fecha_prestamo" in cols:
            conn.execute(
                """
                UPDATE prestamos
                SET fecha_prestamo = COALESCE(NULLIF(fecha_prestamo, ''), fecha, '')
                WHERE fecha_prestamo = '' OR fecha_prestamo IS NULL
                """
            )


def listar_personas_conocidas() -> list[str]:
    vistas: set[str] = set()
    resultado: list[str] = []
    for p in PERSONAS_BASE:
        limpio = p.strip()
        if limpio and limpio.lower() not in vistas:
            vistas.add(limpio.lower())
            resultado.append(limpio)
    with get_conn() as conn:
        cols = _columnas_prestamos(conn)
        campos = [c for c in ["quien_lo_pidio", "quien_esta_prestando", "quien_pide", "quien_lo_hizo"] if c in cols]
        if campos:
            rows = conn.execute(f"SELECT DISTINCT {', '.join(campos)} FROM prestamos").fetchall()
            for r in rows:
                for camp in campos:
                    limpio = (r[camp] or "").strip()
                    if limpio and limpio.lower() not in vistas:
                        vistas.add(limpio.lower())
                        resultado.append(limpio)
    return resultado


def buscar_prestados_por_codigo(codigo: str) -> list[dict]:
    cod = codigo.strip().upper()
    if not cod:
        return []
    with get_conn() as conn:
        rows = conn.execute(
            """
            SELECT * FROM prestamos
            WHERE tipo_item = 'EQUIPO DE CÓMPUTO'
              AND UPPER(TRIM(codigo_item)) = ?
              AND estado = 'PRESTADO'
            ORDER BY id DESC
            """,
            (cod,),
        ).fetchall()
    return [dict(r) for r in rows]


def guardar_prestamo(payload: dict) -> None:
    with get_conn() as conn:
        cols = _columnas_prestamos(conn)
        datos = {
            "tipo_item": payload["tipo_item"],
            "codigo_item": payload["codigo_item"],
            "descripcion_item": payload["descripcion_item"],
            "cantidad": int(payload["cantidad"]),
            "quien_lo_pidio": payload["quien_lo_pidio"],
            "quien_esta_prestando": payload["quien_esta_prestando"],
            "sede": payload["sede"],
            "area_lleva": payload["area_lleva"],
            "fecha_prestamo": payload["fecha_prestamo"],
            "estado": "PRESTADO",
            "fecha_devolucion": "",
        }
        if "quien_pide" in cols:
            datos["quien_pide"] = payload["quien_lo_pidio"]
        if "quien_lo_hizo" in cols:
            datos["quien_lo_hizo"] = payload["quien_esta_prestando"]
        if "fecha" in cols:
            datos["fecha"] = payload["fecha_prestamo"]
        if "observacion" in cols:
            datos["observacion"] = payload["area_lleva"]

        llaves = [k for k in datos.keys() if k in cols]
        placeholders = ", ".join(["?"] * len(llaves))
        valores = [datos[k] for k in llaves]
        conn.execute(
            f"INSERT INTO prestamos ({', '.join(llaves)}) VALUES ({placeholders})",
            valores,
        )


def marcar_devuelto(prestamo_id: int) -> None:
    with get_conn() as conn:
        conn.execute(
            """
            UPDATE prestamos
            SET estado = 'DEVUELTO', fecha_devolucion = ?
            WHERE id = ?
            """,
            (datetime.now().strftime("%d/%m/%Y %H:%M"), int(prestamo_id)),
        )


def marcar_varios_devueltos(prestamo_ids: list[int]) -> None:
    if not prestamo_ids:
        return
    fecha_now = datetime.now().strftime("%d/%m/%Y %H:%M")
    placeholders = ", ".join(["?"] * len(prestamo_ids))
    with get_conn() as conn:
        conn.execute(
            f"""
            UPDATE prestamos
            SET estado = 'DEVUELTO', fecha_devolucion = ?
            WHERE id IN ({placeholders})
            """,
            [fecha_now, *[int(i) for i in prestamo_ids]],
        )


def eliminar_prestamo(prestamo_id: int) -> None:
    with get_conn() as conn:
        conn.execute("DELETE FROM prestamos WHERE id = ?", (int(prestamo_id),))


def listar_prestamos(filtro_tipo: str = "TODOS", filtro_estado: str = "TODOS") -> list[dict]:
    query = "SELECT * FROM prestamos WHERE 1=1"
    params: list = []
    if filtro_tipo != "TODOS":
        query += " AND tipo_item = ?"
        params.append(filtro_tipo)
    if filtro_estado != "TODOS":
        query += " AND estado = ?"
        params.append(filtro_estado)
    query += " ORDER BY CASE WHEN estado = 'PRESTADO' THEN 0 ELSE 1 END ASC, id DESC"
    with get_conn() as conn:
        rows = conn.execute(query, params).fetchall()
    result = []
    for r in rows:
        d = dict(r)
        if not d.get("quien_lo_pidio") and d.get("quien_pide"):
            d["quien_lo_pidio"] = d["quien_pide"]
        if not d.get("quien_esta_prestando") and d.get("quien_lo_hizo"):
            d["quien_esta_prestando"] = d["quien_lo_hizo"]
        if not d.get("fecha_prestamo") and d.get("fecha"):
            d["fecha_prestamo"] = d["fecha"]
        d.setdefault("area_lleva", "")
        d.setdefault("fecha_devolucion", "")
        result.append(d)
    return result


def _al_elegir_material_ref() -> None:
    elegido = st.session_state.get("ref_mat_box")
    if elegido:
        st.session_state["desc_material_draft"] = elegido
        st.session_state["desc_nonce"] = int(st.session_state.get("desc_nonce", 0)) + 1
        st.session_state["ref_mat_box"] = None
        st.session_state["mostrar_buscador_mat"] = False


def _resetear_campos_formulario() -> None:
    st.session_state.confirm_duplicado = False
    st.session_state.borrador_prestamo = None
    st.session_state.desc_material_draft = ""
    st.session_state.desc_nonce = int(st.session_state.get("desc_nonce", 0)) + 1
    st.session_state.form_nonce = int(st.session_state.get("form_nonce", 0)) + 1
    st.session_state.mostrar_buscador_mat = True


@st.dialog("📝 Registrar Préstamo en Cuaderno de Cargo")
def modal_registrar_prestamo() -> None:
    if "confirm_duplicado" not in st.session_state:
        st.session_state.confirm_duplicado = False
    if "borrador_prestamo" not in st.session_state:
        st.session_state.borrador_prestamo = None
    if "desc_material_draft" not in st.session_state:
        st.session_state.desc_material_draft = ""
    if "desc_nonce" not in st.session_state:
        st.session_state.desc_nonce = 0
    if "form_nonce" not in st.session_state:
        st.session_state.form_nonce = 0
    if "mostrar_buscador_mat" not in st.session_state:
        st.session_state.mostrar_buscador_mat = True

    personas = listar_personas_conocidas()
    f_nonce = st.session_state.form_nonce

    tipo_item = st.radio(
        "📦 Tipo de registro",
        ["MATERIAL", "EQUIPO DE CÓMPUTO"],
        horizontal=True,
    )

    es_equipo = tipo_item == "EQUIPO DE CÓMPUTO"
    codigo_val = ""

    if es_equipo:
        codigo_val = st.text_input(
            "🔢 Código patrimonial *",
            placeholder="Ej. 93932, 113046...",
        )
        desc_val = st.text_input(
            "🏷️ Descripción del equipo *",
            placeholder="Ej. CPU Lenovo, Monitor HP, Laptop, Impresora...",
        )
    else:
        if st.session_state.mostrar_buscador_mat:
            st.selectbox(
                "🔎 Buscar material de referencia (pasa automático a descripción)",
                MATERIALES_REFERENCIA,
                index=None,
                placeholder="Escribe o elige un material...",
                key="ref_mat_box",
                on_change=_al_elegir_material_ref,
            )
        else:
            if st.button("🔎 Elegir otro material de la lista", key="btn_reabrir_mat"):
                st.session_state.mostrar_buscador_mat = True
                st.rerun()

        desc_key = f"desc_material_input_{st.session_state.desc_nonce}"
        desc_val = st.text_input(
            "🏷️ Descripción del material *",
            value=st.session_state.desc_material_draft,
            key=desc_key,
            placeholder="Digita o edita libremente la descripción del material...",
        )

    c1, c2 = st.columns(2)
    cantidad_val = c1.number_input("📦 Cantidad *", min_value=1, value=1, step=1)

    with c2:
        momento_sel = st.radio(
            "⏱️ Momento del préstamo",
            ["En el momento (con hora)", "Fecha pasada (sin exigir hora)"],
            horizontal=True,
            key=f"tipo_fecha_sel_{f_nonce}",
        )
        fecha_elegida = st.date_input(
            "📅 Fecha (DD/MM/AAAA) *",
            value=date.today(),
            format="DD/MM/YYYY",
            key=f"fecha_cal_input_{f_nonce}",
        )
        hora_elegida = None
        if momento_sel == "En el momento (con hora)":
            hora_elegida = st.time_input(
                "🕒 Hora *",
                value=datetime.now().time().replace(second=0, microsecond=0),
                key=f"hora_momento_input_{f_nonce}",
            )

    c3, c4 = st.columns(2)
    quien_pidio_val = c3.selectbox(
        "🙋 Quién lo pidió *",
        options=personas,
        index=None,
        placeholder="Escribe o elige quién lo pidió...",
        accept_new_options=True,
    )
    quien_presta_val = c4.selectbox(
        "🧑‍💼 Quién está prestando *",
        options=personas,
        index=None,
        placeholder="Escribe o elige quién presta...",
        accept_new_options=True,
    )

    c5, c6 = st.columns(2)
    sede_opcion = c5.selectbox(
        "🏢 Sede *",
        ["SEDE CENTRAL", "OTRA SEDE"],
    )
    sede_otra = ""
    if sede_opcion == "OTRA SEDE":
        sede_otra = c5.text_input(
            "✍️ Especifica la otra sede *",
            placeholder="Ej. Sede Ribeyro, Sede Arica, Alfonso Ugarte...",
        )

    area_val = c6.text_input(
        "🏛️ Área que lo lleva (opcional)",
        placeholder="Ej. Soporte, Informática, Censos... (opcional)",
    )

    if st.button("💾 Guardar Préstamo", type="primary", width="stretch"):
        sede_final = sede_otra.strip() if sede_opcion == "OTRA SEDE" else "SEDE CENTRAL"
        codigo_limpio = codigo_val.strip() if es_equipo else ""
        pidio_limpio = str(quien_pidio_val or "").strip()
        presta_limpio = str(quien_presta_val or "").strip()

        if es_equipo and not codigo_limpio:
            st.error("Si el registro es EQUIPO DE CÓMPUTO, debes ingresar el código patrimonial (*).")
            return

        if (
            not desc_val.strip()
            or not fecha_elegida
            or not pidio_limpio
            or not presta_limpio
            or not sede_final
        ):
            st.error("Completa los campos obligatorios (*): descripción, fecha, quién lo pidió, quién está prestando y sede.")
            return

        if momento_sel == "En el momento (con hora)":
            if hora_elegida is None:
                st.error("Si eliges 'En el momento', debes indicar la hora.")
                return
            fecha_texto = f"{fecha_elegida.strftime('%d/%m/%Y')} {hora_elegida.strftime('%H:%M')}"
        else:
            fecha_texto = fecha_elegida.strftime("%d/%m/%Y")

        payload = {
            "tipo_item": tipo_item,
            "codigo_item": codigo_limpio,
            "descripcion_item": desc_val.strip(),
            "cantidad": int(cantidad_val),
            "quien_lo_pidio": pidio_limpio,
            "quien_esta_prestando": presta_limpio,
            "sede": sede_final,
            "area_lleva": area_val.strip(),
            "fecha_prestamo": fecha_texto,
        }

        duplicados = buscar_prestados_por_codigo(codigo_limpio) if es_equipo else []
        if duplicados:
            st.session_state.confirm_duplicado = True
            st.session_state.borrador_prestamo = payload
        else:
            guardar_prestamo(payload)
            _resetear_campos_formulario()
            st.success("Préstamo registrado.")
            st.rerun()

    if st.session_state.confirm_duplicado and st.session_state.borrador_prestamo:
        dup = buscar_prestados_por_codigo(st.session_state.borrador_prestamo["codigo_item"])
        st.warning(
            f"⚠️ Ya existe un equipo **PRESTADO** con el código patrimonial **`{st.session_state.borrador_prestamo['codigo_item']}`** "
            f"(puede haber ocurrido que lo regresaron y no registraron su devolución)."
        )
        for d in dup:
            st.write(
                f"- Registro **#{d['id']}**: **{d['descripcion_item']}** | Pedido por: **{d['quien_lo_pidio']}** | "
                f"Prestado por: **{d['quien_esta_prestando']}** | Fecha: *{d['fecha_prestamo']}*"
            )

        col_si, col_no = st.columns(2)
        if col_si.button("✅ Sí, registrar de todas formas", type="primary", width="stretch"):
            guardar_prestamo(st.session_state.borrador_prestamo)
            _resetear_campos_formulario()
            st.success("Préstamo registrado tras confirmación.")
            st.rerun()
        if col_no.button("❌ No, cancelar", width="stretch"):
            st.session_state.confirm_duplicado = False
            st.session_state.borrador_prestamo = None
            st.rerun()


init_db()

if "dev_nonce" not in st.session_state:
    st.session_state.dev_nonce = 0

col_t, col_btn = st.columns([6.5, 2.5])
col_t.title("📓 Cuaderno de Cargo · Materiales y Equipos")
if col_btn.button("📝 Crear Préstamo", type="primary", width="stretch"):
    _resetear_campos_formulario()
    modal_registrar_prestamo()

f1, f2 = st.columns(2)
filtro_tipo = f1.selectbox("📦 Filtrar por tipo:", ["TODOS", "MATERIAL", "EQUIPO DE CÓMPUTO"])
filtro_estado = f2.selectbox("🚦 Filtrar por estado:", ["TODOS", "PRESTADO", "DEVUELTO"])

prestamos = listar_prestamos(filtro_tipo, filtro_estado)

st.subheader("📋 Registro de Préstamos y Devoluciones")
if not prestamos:
    st.info("No hay registros aún. Pulsa **📝 Crear Préstamo** para digitar un nuevo préstamo.")
else:
    df = pd.DataFrame(prestamos)[
        [
            "id",
            "tipo_item",
            "codigo_item",
            "descripcion_item",
            "cantidad",
            "quien_lo_pidio",
            "quien_esta_prestando",
            "sede",
            "area_lleva",
            "fecha_prestamo",
            "estado",
            "fecha_devolucion",
        ]
    ]

    def pintar_fila(row: pd.Series) -> list[str]:
        if row["estado"] == "PRESTADO":
            return ["background-color: #7f1d1d; color: #ffffff;"] * len(row)
        return ["background-color: #14532d; color: #4ade80; font-weight: 600;"] * len(row)

    st.dataframe(df.style.apply(pintar_fila, axis=1), width="stretch", hide_index=True)

    st.markdown("### Acciones rápidas por registro")
    seleccionados_devolver: list[int] = []
    d_nonce = st.session_state.dev_nonce

    for p in prestamos:
        es_prestado = p["estado"] == "PRESTADO"
        color_estado = "#ef4444" if es_prestado else "#22c55e"
        etiqueta_estado = "PRESTADO" if es_prestado else f"DEVUELTO ({p['fecha_devolucion'] or 'OK'})"
        area_texto = f" | Área: **{p['area_lleva']}**" if p["area_lleva"] else ""
        cod_texto = f" · Cód. Pat.: `{p['codigo_item']}`" if p["tipo_item"] == "EQUIPO DE CÓMPUTO" and p["codigo_item"] else ""

        c_chk, c_det, c_acc, c_del = st.columns([0.7, 5.8, 1.9, 1.6])

        if es_prestado:
            marcado = c_chk.checkbox(
                "Seleccionar para devolver",
                key=f"sel_dev_{p['id']}_{d_nonce}",
                label_visibility="collapsed",
            )
            if marcado:
                seleccionados_devolver.append(int(p["id"]))
        else:
            c_chk.markdown("")

        c_det.markdown(
            f"<div class='fila-detalle'>"
            f"<span style='color:{color_estado}; font-weight:700;'>● {etiqueta_estado}</span> · "
            f"**#{p['id']}**{cod_texto} · "
            f"<span style='color:{color_estado}; font-weight:700;'>{p['descripcion_item']}</span> (x{p['cantidad']}) · "
            f"Pidió: <span style='color:{color_estado}; font-weight:700;'>{p['quien_lo_pidio']}</span> · "
            f"Prestó: <span style='color:{color_estado}; font-weight:700;'>{p['quien_esta_prestando']}</span> · "
            f"Sede: **{p['sede']}**{area_texto} · *{p['fecha_prestamo']}*"
            f"</div>",
            unsafe_allow_html=True,
        )

        if es_prestado:
            if c_acc.button("↩️ Marcar Devuelto", key=f"dev_{p['id']}", width="stretch"):
                marcar_devuelto(int(p["id"]))
                st.session_state.dev_nonce = int(st.session_state.get("dev_nonce", 0)) + 1
                st.rerun()
        else:
            c_acc.markdown("<span style='color:#22c55e; font-weight:700;'>✅ Devuelto</span>", unsafe_allow_html=True)

        if c_del.button("🗑️ Eliminar", key=f"del_{p['id']}", width="stretch"):
            eliminar_prestamo(int(p["id"]))
            st.rerun()

    if seleccionados_devolver:
        if st.button(
            f"↩️ Marcar seleccionados como devueltos ({len(seleccionados_devolver)})",
            type="primary",
        ):
            marcar_varios_devueltos(seleccionados_devolver)
            st.session_state.dev_nonce = int(st.session_state.get("dev_nonce", 0)) + 1
            st.rerun()
