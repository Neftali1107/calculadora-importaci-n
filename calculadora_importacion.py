"""
Calculadora de Costos de Importación - Guatemala y El Salvador
Mismos inputs para ambos países; los porcentajes y estructura cambian según el país.
"""

import streamlit as st

# Configuración de la página
st.set_page_config(
    page_title="Calculadora de Importación - GT / SV",
    page_icon="🌎",
    layout="centered"
)

# ============================================================
# CONFIGURACIÓN POR PAÍS
# ============================================================
PAISES = {
    "🇬🇹 Guatemala": {
        "impuesto_nombre": "ITBMS/IVA",
        "pct_arancel": 15.61,         # Arancel
        "pct_manejo_agente": 4.33,    # Manejo + agente aduanal combinado
        "pct_flete": 2.60,            # Flete como % del valor de carga
        "pct_varios": 0.0,
        "pct_seguro_flete": 0.0,
        "pct_iva": 12.0,
        "incluye_seguro_en_base": False,  # Base IVA = Carga + Arancel solamente
    },
    "🇸🇻 El Salvador": {
        "impuesto_nombre": "IVA",
        "pct_arancel": 15.6,
        "pct_manejo_agente": 2.0,     # Manejo (1.1%) + agente (0.9%) combinado
        "pct_flete": 0.0,             # No aplica % de flete sobre carga
        "pct_varios": 0.1,
        "pct_seguro_flete": 22.0,     # Seguro como % del flete terrestre
        "pct_iva": 13.0,
        "incluye_seguro_en_base": True,   # Base IVA = Carga + Arancel + Seguro
    },
}

# ============================================================
# TÍTULO Y SELECTOR DE PAÍS
# ============================================================
st.title("🌎 Calculadora de Costos de Importación")
st.caption("Simulador de costeo y flujo de caja para despachos")

pais_seleccionado = st.selectbox(
    "🌐 Selecciona el país de importación",
    options=list(PAISES.keys()),
    index=0,
)

config = PAISES[pais_seleccionado]

st.divider()

# ============================================================
# SECCIÓN 1: INPUTS PRINCIPALES (iguales para ambos países)
# ============================================================
st.subheader("📦 Datos de la Importación")

col1, col2, col3 = st.columns(3)

with col1:
    valor_carga = st.number_input(
        "Valor de la carga (USD)",
        min_value=0.0,
        value=32365.06,
        step=100.0,
        format="%.2f",
    )

with col2:
    num_piezas = st.number_input(
        "Número de piezas",
        min_value=1,
        value=2535,
        step=1,
    )

with col3:
    flete_terrestre = st.number_input(
        "Flete terrestre (USD)",
        min_value=0.0,
        value=500.0,
        step=50.0,
        format="%.2f",
    )

# ============================================================
# SECCIÓN 2: PORCENTAJES MODIFICABLES
# ============================================================
with st.expander("⚙️ Ajustar porcentajes (opcional)"):
    st.caption(f"Valores predefinidos para **{pais_seleccionado}**. Modifícalos si tu caso difiere.")

    col_a, col_b = st.columns(2)

    with col_a:
        pct_arancel = st.number_input(
            "Arancel (%)",
            min_value=0.0, max_value=100.0,
            value=config["pct_arancel"], step=0.01, format="%.2f"
        )
        pct_manejo_agente = st.number_input(
            "Manejo y almacenaje + Agente aduanal (%)",
            min_value=0.0, max_value=100.0,
            value=config["pct_manejo_agente"], step=0.01, format="%.2f"
        )
        pct_flete = st.number_input(
            "Flete (% del valor de carga)",
            min_value=0.0, max_value=100.0,
            value=config["pct_flete"], step=0.01, format="%.2f",
            help="Solo aplica para Guatemala. En El Salvador déjalo en 0%."
        )

    with col_b:
        pct_varios = st.number_input(
            "Varios (%)",
            min_value=0.0, max_value=100.0,
            value=config["pct_varios"], step=0.1, format="%.2f"
        )
        pct_seguro = st.number_input(
            "Seguro estimado (% del flete terrestre)",
            min_value=0.0, max_value=100.0,
            value=config["pct_seguro_flete"], step=1.0, format="%.2f",
            help="Solo aplica para El Salvador. En Guatemala déjalo en 0%."
        )
        pct_iva = st.number_input(
            f"{config['impuesto_nombre']} (%)",
            min_value=0.0, max_value=100.0,
            value=config["pct_iva"], step=0.1, format="%.2f"
        )

st.divider()

# ============================================================
# BOTÓN DE CÁLCULO
# ============================================================
calcular = st.button("🧮 Calcular", type="primary", use_container_width=True)

# ============================================================
# SECCIÓN 3: CÁLCULOS Y RESULTADOS
# ============================================================
if calcular:
    # --- Cálculos ---
    arancel = valor_carga * (pct_arancel / 100)
    manejo_agente = valor_carga * (pct_manejo_agente / 100)
    flete_pct = valor_carga * (pct_flete / 100)
    varios = valor_carga * (pct_varios / 100)
    seguro = flete_terrestre * (pct_seguro / 100)

    # Total de gastos = todos los rubros + flete terrestre
    total_gastos = arancel + manejo_agente + flete_pct + varios + flete_terrestre

    # Base imponible IVA (varía por país)
    if config["incluye_seguro_en_base"]:
        base_iva = valor_carga + arancel + seguro
    else:
        base_iva = valor_carga + arancel

    iva = base_iva * (pct_iva / 100)

    # Totales finales
    costo_total = valor_carga + total_gastos
    costo_por_pieza = costo_total / num_piezas if num_piezas > 0 else 0
    flujo_caja = total_gastos + iva
    pct_sobre_carga = (total_gastos / valor_carga * 100) if valor_carga > 0 else 0
    pct_flujo = (flujo_caja / valor_carga * 100) if valor_carga > 0 else 0

    # --- Mostrar resultados ---
    st.subheader(f"📊 Resultados — {pais_seleccionado}")

    def fmt_usd(valor):
        return f"${valor:,.2f}"

    def tarjeta_metrica(label, valor):
        st.markdown(
            f"""
            <div style="padding: 8px 0;">
                <div style="font-size: 0.85rem; color: #555; margin-bottom: 4px;">{label}</div>
                <div style="font-size: 1.75rem; font-weight: 600; color: #111;">{valor}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Métricas principales
    col_r1, col_r2, col_r3 = st.columns(3)
    with col_r1:
        tarjeta_metrica("Total gastos", fmt_usd(total_gastos))
    with col_r2:
        tarjeta_metrica("Costo total", fmt_usd(costo_total))
    with col_r3:
        tarjeta_metrica("Costo por pieza", fmt_usd(costo_por_pieza))

    col_r4, col_r5, col_r6 = st.columns(3)
    with col_r4:
        tarjeta_metrica(f"{config['impuesto_nombre']} estimado", fmt_usd(iva))
    with col_r5:
        tarjeta_metrica("Flujo de caja requerido", fmt_usd(flujo_caja))
    with col_r6:
        tarjeta_metrica("% sobre valor carga", f"{pct_sobre_carga:.2f}%")

    st.divider()

    # Desglose detallado tipo hoja de Excel
    with st.expander("🔍 Ver desglose detallado", expanded=True):
        st.markdown(f"**Desglose para {pais_seleccionado}:**")

        # Construir lista de items con valores y % sobre valor carga
        items = []

        items.append(("Arancel", arancel))
        items.append(("Manejo y almacenaje + Agente aduanal", manejo_agente))

        if pct_flete > 0:
            items.append(("Flete", flete_pct))

        if pct_varios > 0:
            items.append(("Varios", varios))

        items.append(("Flete terrestre", flete_terrestre))

        # Construir tabla
        conceptos = []
        montos = []
        porcentajes = []

        for label, monto in items:
            conceptos.append(label)
            montos.append(fmt_usd(monto))
            if valor_carga > 0:
                porcentajes.append(f"{(monto / valor_carga * 100):.2f}%")
            else:
                porcentajes.append("—")

        # Filas de totales
        conceptos.append("**Total Gastos**")
        montos.append(f"**{fmt_usd(total_gastos)}**")
        porcentajes.append(f"**{pct_sobre_carga:.2f}%**")

        conceptos.append("**Total Carga + Gastos**")
        montos.append(f"**{fmt_usd(costo_total)}**")
        porcentajes.append("—")

        conceptos.append("**Costo / pieza**")
        montos.append(f"**{fmt_usd(costo_por_pieza)}**")
        porcentajes.append("—")

        st.table({
            "Concepto": conceptos,
            "Valor": montos,
            "% sobre valor carga": porcentajes,
        })

        # Tabla base IVA
        st.markdown(f"**Base para cálculo {config['impuesto_nombre']}:**")

        base_conceptos = ["Valor de la carga", "Arancel"]
        base_montos = [fmt_usd(valor_carga), fmt_usd(arancel)]

        if config["incluye_seguro_en_base"] and seguro > 0:
            base_conceptos.append("Seguro estimado")
            base_montos.append(fmt_usd(seguro))

        base_conceptos.append(f"**Base para cálculo {config['impuesto_nombre']}**")
        base_montos.append(f"**{fmt_usd(base_iva)}**")

        base_conceptos.append(f"**{config['impuesto_nombre']} ({pct_iva}%)**")
        base_montos.append(f"**{fmt_usd(iva)}**")

        st.table({
            "Concepto": base_conceptos,
            "Valor": base_montos,
        })

        # Flujo de caja
        st.markdown(
            f"""
            <div style="background-color: #e8f4f8; padding: 16px; border-radius: 8px; margin-top: 12px;">
                <div style="font-size: 1.1rem; font-weight: 600;">💰 Flujo de caja requerido</div>
                <div style="display: flex; justify-content: space-between; margin-top: 8px;">
                    <span style="font-size: 1.5rem; font-weight: 700; color: #0066cc;">{fmt_usd(flujo_caja)}</span>
                    <span style="font-size: 1.2rem; color: #555;">{pct_flujo:.1f}% sobre valor carga</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.info(
        "💡 **Nota:** Esta es una estimación aproximada. Los valores reales "
        "pueden variar según la partida arancelaria, origen de la mercancía "
        "y regulaciones vigentes. Consulta con un agente aduanal para valores exactos."
    )
else:
    st.info("👆 Selecciona país, ingresa datos y presiona **Calcular** para ver los resultados.")
