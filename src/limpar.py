"""Limpeza dos dados: lê o arquivo bruto, padroniza e devolve uma tabela confiável.

Regra de ouro: nunca edite dados/brutos à mão. Toda correção mora aqui.
"""

import pandas as pd

COLUNAS = {
    "ID Paciente": "id",
    "Data do Atendimento": "data",
    "Unidade": "unidade",
    "Idade": "idade",
    "Sexo": "sexo",
    "Glicemia (mg/dL)": "glicemia",
}


def ler_brutos(caminho):
    # Tudo entra como texto: quem decide o tipo de cada coluna é você, não o leitor
    return pd.read_csv(caminho, sep=";", dtype=str, na_values=["", "NA", "-"])


def converter_data(s):
    # Aceita 31/01/2026 e 2026-01-31
    br = pd.to_datetime(s, format="%d/%m/%Y", errors="coerce")
    iso = pd.to_datetime(s, format="%Y-%m-%d", errors="coerce")
    return br.fillna(iso)


def limpar(brutos):
    d = brutos.rename(columns=COLUNAS)
    d = d.apply(lambda coluna: coluna.str.strip()).drop_duplicates()
    d["data"] = converter_data(d["data"])
    d["unidade"] = d["unidade"].str.title()
    d["idade"] = d["idade"].str.extract(r"(\d+)", expand=False).astype("Int64")
    d["sexo"] = d["sexo"].str[0].str.upper()
    d["glicemia"] = d["glicemia"].str.replace(",", ".").astype(float)
    # 999 é código de "não medido", não um valor real
    d["glicemia"] = d["glicemia"].mask(d["glicemia"] == 999)
    return d.sort_values("id", ignore_index=True)


def validar(d):
    """Se algo fugir do esperado, o relatório para aqui em vez de mentir em silêncio."""
    regras = {
        "há pacientes repetidos": d["id"].is_unique,
        "há datas inválidas": d["data"].notna().all(),
        "há unidades desconhecidas": d["unidade"].isin(["Centro", "Leste", "Norte", "Sul"]).all(),
        "há sexo fora de F/M": d["sexo"].isin(["F", "M"]).all(),
        "há idade fora de 0 a 120": d["idade"].dropna().between(0, 120).all(),
        "há glicemia fora de 20 a 600": d["glicemia"].dropna().between(20, 600).all(),
    }
    falhas = [mensagem for mensagem, passou in regras.items() if not passou]
    if falhas:
        raise ValueError("Dados reprovados: " + "; ".join(falhas))
    return d
