-- SQLite: execute após python -m src.pipeline
-- Indicadores gerais. AVG ignora NULL, preservando denominadores válidos.
SELECT COUNT(*) AS pedidos,
       SUM(entrega_valida) AS entregas_validas,
       ROUND(100.0 * AVG(no_prazo), 2) AS otd_pct,
       ROUND(100.0 * (1 - AVG(no_prazo)), 2) AS atraso_pct,
       ROUND(AVG(lead_time_dias), 2) AS lead_time_dias,
       ROUND(AVG(tempo_transportadora_dias), 2) AS tempo_transportadora_dias,
       ROUND(AVG(frete_pedido), 2) AS frete_medio_brl,
       COUNT(frete_pedido) AS pedidos_com_frete,
       ROUND(100.0 * AVG(cancelado), 2) AS cancelamento_pct
FROM pedidos;

-- Regiões prioritárias: volume mínimo definido para reduzir instabilidade.
SELECT customer_state AS uf, COUNT(*) AS pedidos,
       SUM(entrega_valida) AS entregas_validas,
       ROUND(100.0 * (1 - AVG(no_prazo)), 2) AS atraso_pct,
       ROUND(AVG(frete_pedido), 2) AS frete_medio_brl
FROM pedidos
WHERE customer_state <> 'NI'
GROUP BY customer_state
HAVING SUM(entrega_valida) >= 100
ORDER BY atraso_pct DESC;

-- Volume mensal: não incluir compras sem data válida.
SELECT mes, COUNT(*) AS pedidos,
       ROUND(100.0 * AVG(no_prazo), 2) AS otd_pct
FROM pedidos
WHERE mes IS NOT NULL
GROUP BY mes
ORDER BY mes;
