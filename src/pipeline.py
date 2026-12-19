"""Pipeline local de indicadores logísticos. Execute na raiz: python -m src.pipeline."""
from pathlib import Path
import sqlite3

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
DATES = ["order_purchase_timestamp", "order_delivered_customer_date",
         "order_estimated_delivery_date", "order_delivered_carrier_date"]


def carregar_dados(raw=RAW):
    names = ["orders", "customers", "order_items", "sellers"]
    paths = {name: raw / f"olist_{name}_dataset.csv" for name in names}
    missing = [str(p) for p in paths.values() if not p.exists()]
    if missing:
        raise FileNotFoundError("Baixe os arquivos conforme data/README.md:\n" + "\n".join(missing))
    return {name: pd.read_csv(path) for name, path in paths.items()}


def consolidar(tabelas):
    orders = tabelas["orders"].copy()
    customers = tabelas["customers"][["customer_id", "customer_state"]].copy()
    items = tabelas["order_items"].copy()
    for frame, keys in [(orders, ["order_id"]), (customers, ["customer_id"]),
                        (items, ["order_id", "order_item_id"])]:
        if frame[keys].isna().any().any() or frame.duplicated(keys).any():
            raise ValueError(f"Chave ausente ou duplicada: {keys}")
    for col in DATES:
        orders[col] = pd.to_datetime(orders[col], errors="coerce")
    items["freight_value"] = pd.to_numeric(items["freight_value"], errors="coerce")
    items.loc[items["freight_value"] < 0, "freight_value"] = float("nan")
    freight = items.groupby("order_id")["freight_value"].agg(
        lambda values: values.sum() if values.notna().all() else float("nan")
    ).rename("frete_pedido").reset_index()
    df = orders.merge(customers, on="customer_id", how="left", validate="many_to_one")
    df = df.merge(freight, on="order_id", how="left", validate="one_to_one")
    assert len(df) == len(orders)
    compra, entrega, previsao, transportadora = (df[c] for c in DATES)
    df["entrega_valida"] = ((df["order_status"] == "delivered") & compra.notna()
                            & entrega.notna() & previsao.notna() & (entrega >= compra)
                            & (previsao >= compra))
    df["lead_time_dias"] = ((entrega - compra).dt.total_seconds() / 86400).where(df["entrega_valida"])
    df["no_prazo"] = (entrega.dt.normalize() <= previsao.dt.normalize()).astype("Float64").where(df["entrega_valida"])
    expedicao = (transportadora - compra).dt.total_seconds() / 86400
    df["tempo_transportadora_dias"] = expedicao.where(expedicao >= 0)
    df["cancelado"] = df["order_status"].eq("canceled")
    df["mes"] = compra.dt.to_period("M").astype("string")
    df["customer_state"] = df["customer_state"].fillna("NI")
    return df


def indicadores(df):
    otd = df["no_prazo"].mean() * 100
    return pd.Series({"pedidos": len(df), "entregas_validas": int(df["entrega_valida"].sum()),
                      "otd_pct": otd, "atraso_pct": 100 - otd,
                      "lead_time_dias": df["lead_time_dias"].mean(),
                      "tempo_transportadora_dias": df["tempo_transportadora_dias"].mean(),
                      "frete_medio_brl": df["frete_pedido"].mean(),
                      "pedidos_com_frete": int(df["frete_pedido"].notna().sum()),
                      "cancelamento_pct": df["cancelado"].mean() * 100})


def resumir(df, coluna):
    if df.empty:
        return pd.DataFrame(columns=[coluna, *indicadores(df).index])
    return pd.DataFrame([{"grupo": grupo, **indicadores(parte).to_dict()}
                         for grupo, parte in df.groupby(coluna, dropna=False)]).rename(columns={"grupo": coluna})


def executar():
    df = consolidar(carregar_dados())
    PROCESSED.mkdir(parents=True, exist_ok=True)
    resumo = indicadores(df).rename("valor").rename_axis("indicador").reset_index()
    estados = resumir(df, "customer_state")
    meses = resumir(df, "mes").sort_values("mes", na_position="last")
    df.to_csv(PROCESSED / "pedidos_tratados.csv", index=False)
    resumo.to_csv(PROCESSED / "kpis.csv", index=False)
    estados.to_csv(PROCESSED / "kpis_estado.csv", index=False)
    meses.to_csv(PROCESSED / "kpis_mes.csv", index=False)
    with sqlite3.connect(PROCESSED / "logistics.db") as conn:
        df.to_sql("pedidos", conn, if_exists="replace", index=False)
    (ROOT / "dashboards").mkdir(exist_ok=True)
    with pd.ExcelWriter(ROOT / "dashboards" / "dashboard_logistico.xlsx", engine="openpyxl") as writer:
        for name, table in [("KPIs", resumo), ("Estados", estados), ("Mensal", meses)]:
            table.to_excel(writer, sheet_name=name, index=False)
            sheet = writer.sheets[name]
            sheet.freeze_panes = "A2"
            sheet.auto_filter.ref = sheet.dimensions
            for column in sheet.columns:
                sheet.column_dimensions[column[0].column_letter].width = min(36, max(14, len(str(column[0].value)) + 3))
    (ROOT / "images").mkdir(exist_ok=True)
    valid_months = meses.dropna(subset=["mes"])
    if not valid_months.empty:
        ax = valid_months.plot(x="mes", y="pedidos", kind="line", marker="o", legend=False, figsize=(10, 4))
        ax.set(title="Volume mensal de pedidos", xlabel="Mês", ylabel="Pedidos")
        ax.figure.tight_layout()
        ax.figure.savefig(ROOT / "images" / "pedidos_mensais.png", dpi=150)
        plt.close(ax.figure)
    elegiveis = estados[(estados["entregas_validas"] >= 100) & (estados["customer_state"] != "NI")]
    if not elegiveis.empty:
        ax = elegiveis.sort_values("atraso_pct", ascending=False).head(10).sort_values("atraso_pct").plot(
            x="customer_state", y="atraso_pct", kind="barh", legend=False, figsize=(8, 5))
        ax.set(title="Taxa de atraso por UF — mínimo 100 entregas válidas", xlabel="Atraso (%)", ylabel="UF")
        ax.figure.tight_layout()
        ax.figure.savefig(ROOT / "images" / "atrasos_por_estado.png", dpi=150)
        plt.close(ax.figure)
    print(resumo.to_string(index=False))
    return df


if __name__ == "__main__":
    executar()
