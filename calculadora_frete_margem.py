# calculadora_frete_margem.py
# -*- coding: utf-8 -*-

import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="Calculadora de Frete e Margem",
    layout="centered",
)

st.title("Calculadora de Frete x Terceiro e Margem")

st.write(
    """
    Esta calculadora ajuda a encontrar:

    - **Situação 1:** Dado o FRETE CLIENTE (Receita Bruta), qual o FRETE TERCEIRO máximo para manter a margem desejada?
    - **Situação 2:** Dado o FRETE TERCEIRO, qual FRETE CLIENTE (Receita Bruta) você precisa cobrar para atingir a margem desejada?

    **Lógica usada:**

    1. **Receita Líquida = Frete Cliente (bruto) − ICMS − Pedágio − Consulta**
    2. **Margem % = (Receita Líquida − Custos Totais) / Receita Líquida**

    Onde, nesta calculadora:

    - **Custos Totais = Frete Terceiro**
    - ICMS, Pedágio e Consulta já são descontados antes para chegar na Receita Líquida.
    """
)

situacao = st.radio(
    "Escolha a situação:",
    (
        "1) Tenho FRETE CLIENTE (Receita Bruta) e quero descobrir FRETE TERCEIRO",
        "2) Tenho FRETE TERCEIRO e quero descobrir FRETE CLIENTE (Receita Bruta)",
    )
)

margens_percentuais = [30, 35, 40]
margens = [m / 100 for m in margens_percentuais]

st.markdown("---")

# =========================================================
# FUNÇÕES AUXILIARES DE FORMATAÇÃO
# =========================================================
def fmt(valor: float) -> str:
    """Formata número com vírgula decimal (R$ 1.234,56)."""
    return f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

def fmt_simples(valor: float) -> str:
    """Formata número simples (1000,00 / 0,80)."""
    return f"{valor:.2f}".replace(".", ",")

# =========================================================
# SITUAÇÃO 1 - FRETE CLIENTE (BRUTO) → FRETE TERCEIRO
# =========================================================
if situacao.startswith("1"):
    st.subheader("Situação 1 – Calcular FRETE TERCEIRO (margem sobre RECEITA LÍQUIDA)")

    col1, col2 = st.columns(2)
    with col1:
        frete_cliente = st.number_input(
            "Frete Cliente (Receita Bruta) – R$",
            min_value=0.0,
            step=10.0,
        )

        icms_modo_1 = st.selectbox(
            "ICMS (Alagoas) – forma de cálculo",
            [
                "Informar ICMS manualmente",
                "Alíquota interna 19% (AL)",
                "Alíquota interna + FCP 20% (AL)",
            ],
        )

    with col2:
        pedagio = st.number_input("Pedágio (R$)", min_value=0.0, step=5.0)
        consulta = st.number_input(
            "Consulta cadastro (R$)", min_value=0.0, step=1.0, value=38.0
        )

    # -------- ICMS Situação 1 --------
    icms = 0.0
    if icms_modo_1 == "Informar ICMS manualmente":
        icms = st.number_input("ICMS (R$)", min_value=0.0, step=5.0, key="icms_manual_1")
    else:
        if icms_modo_1.startswith("Alíquota interna 19%"):
            aliquota_icms = 0.19
        else:  # 20% (19% + 1% FCP)
            aliquota_icms = 0.20

        if frete_cliente > 0:
            # Cálculo "por dentro" exibindo a forma 1000 / 0,80
            base_icms = frete_cliente / (1 - aliquota_icms)
            icms = base_icms - frete_cliente
        else:
            base_icms = 0.0
            icms = 0.0

        icms_str = fmt(icms)
        frete_str = fmt_simples(frete_cliente)
        divisor_str = fmt_simples(1 - aliquota_icms)

        st.markdown(
            f"**ICMS calculado automaticamente (por dentro):** R$ {icms_str}  \n"
            f"_Cálculo: {frete_str} / {divisor_str}_"
        )

    # -------- Receita Líquida Situação 1 --------
    receita_liquida = frete_cliente - icms - pedagio - consulta

    st.markdown(
        f"**Receita Líquida estimada:** R$ {fmt(receita_liquida)}  \n"
        f"(Frete Cliente {fmt(frete_cliente)} − ICMS {fmt(icms)} − Pedágio {fmt(pedagio)} − Consulta {fmt(consulta)})"
    )

    if st.button("Calcular FRETE TERCEIRO para cada margem"):
        if frete_cliente <= 0:
            st.error("Informe um Frete Cliente (Receita Bruta) maior que zero.")
        elif receita_liquida <= 0:
            st.error("A Receita Líquida ficou menor ou igual a zero. Verifique ICMS, pedágio e consulta.")
        else:
            linhas = []
            for m_pct, m in zip(margens_percentuais, margens):
                # Margem % = (Receita Líquida − Frete Terceiro) / Receita Líquida
                # => Frete Terceiro = Receita Líquida * (1 - Margem)
                frete_terceiro_max = receita_liquida * (1 - m)
                resultado_operacional = receita_liquida - frete_terceiro_max  # = receita_liquida * m

                linhas.append(
                    {
                        "Margem desejada (sobre Receita Líquida)": f"{m_pct}%",
                        "Receita Líquida (R$)": receita_liquida,
                        "Frete Terceiro máximo (R$)": frete_terceiro_max,
                        "Resultado operacional (R$)": resultado_operacional,
                    }
                )

            df = pd.DataFrame(linhas)

            st.markdown("### Resultado – FRETE TERCEIRO máximo por margem")
            st.dataframe(
                df.style.format(
                    {
                        "Receita Líquida (R$)": fmt,
                        "Frete Terceiro máximo (R$)": fmt,
                        "Resultado operacional (R$)": fmt,
                    }
                ),
                hide_index=True,
            )

            st.info(
                "A margem está sendo calculada como **(Receita Líquida − Frete Terceiro) / Receita Líquida**, "
                "onde a Receita Líquida já considera o desconto de ICMS, pedágio e consulta."
            )

# =========================================================
# SITUAÇÃO 2 - FRETE TERCEIRO → FRETE CLIENTE (BRUTO)
# =========================================================
else:
    st.subheader("Situação 2 – Calcular FRETE CLIENTE (Receita Bruta)")

    col1, col2 = st.columns(2)
    with col1:
        frete_terceiro = st.number_input("Frete Terceiro (R$)", min_value=0.0, step=10.0)

        icms_modo_2 = st.selectbox(
            "ICMS (Alagoas) – forma de cálculo",
            [
                "Informar ICMS manualmente",
                "Alíquota interna 19% (AL)",
                "Alíquota interna + FCP 20% (AL)",
            ],
        )

    with col2:
        pedagio = st.number_input("Pedágio (R$)", min_value=0.0, step=5.0)
        consulta = st.number_input(
            "Consulta cadastro (R$)", min_value=0.0, step=1.0, value=38.0
        )

    # Se for manual, pedimos o ICMS base que será somado depois
    icms_manual_val = 0.0
    if icms_modo_2 == "Informar ICMS manualmente":
        icms_manual_val = st.number_input(
            "ICMS (R$) – usado na composição do Frete Cliente",
            min_value=0.0,
            step=5.0,
            key="icms_manual_2",
        )

    if st.button("Calcular FRETE CLIENTE (Receita Bruta) para cada margem"):
        if frete_terceiro <= 0:
            st.error("Informe um Frete Terceiro maior que zero.")
        else:
            linhas = []
            for m_pct, m in zip(margens_percentuais, margens):
                # Margem % = (Receita Líquida − Frete Terceiro) / Receita Líquida
                # => Receita Líquida * (1 - Margem) = Frete Terceiro
                # => Receita Líquida = Frete Terceiro / (1 - Margem)
                divisor = 1 - m
                if divisor <= 0:
                    receita_liquida_necessaria = float("nan")
                else:
                    receita_liquida_necessaria = frete_terceiro / divisor

                # ICMS para esta margem
                if icms_modo_2 == "Informar ICMS manualmente":
                    icms_val = icms_manual_val
                else:
                    if icms_modo_2.startswith("Alíquota interna 19%"):
                        aliquota_icms = 0.19
                    else:
                        aliquota_icms = 0.20

                    # Aproximação: ICMS calculado "por dentro" usando a Receita Líquida como base
                    # (mantém a mesma lógica visual do 1000 / 0,80)
                    icms_val = receita_liquida_necessaria * aliquota_icms / (1 - aliquota_icms)

                frete_cliente_necessario = receita_liquida_necessaria + icms_val + pedagio + consulta
                resultado_operacional = receita_liquida_necessaria - frete_terceiro

                linhas.append(
                    {
                        "Margem desejada (sobre Receita Líquida)": f"{m_pct}%",
                        "Receita Líquida necessária (R$)": receita_liquida_necessaria,
                        "ICMS estimado (R$)": icms_val,
                        "Frete Cliente necessário (Receita Bruta, R$)": frete_cliente_necessario,
                        "Resultado operacional (R$)": resultado_operacional,
                    }
                )

            df = pd.DataFrame(linhas)

            st.markdown("### Resultado – Frete Cliente (Receita Bruta) necessário por margem")
            st.dataframe(
                df.style.format(
                    {
                        "Receita Líquida necessária (R$)": fmt,
                        "ICMS estimado (R$)": fmt,
                        "Frete Cliente necessário (Receita Bruta, R$)": fmt,
                        "Resultado operacional (R$)": fmt,
                    }
                ),
                hide_index=True,
            )

            st.info(
                "Para cada margem, a Receita Líquida é calculada primeiro a partir de "
                "**(Receita Líquida − Frete Terceiro) / Receita Líquida**, "
                "e o Frete Cliente (bruto) é obtido somando ICMS, pedágio e consulta."
            )
