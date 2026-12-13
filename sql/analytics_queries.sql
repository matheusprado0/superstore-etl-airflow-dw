-- 1. Faturamento total e quantidade de pedidos por Ano (Fato + Dim Tempo)
SELECT
    t.ano,
    COUNT(DISTINCT f.order_id) AS total_pedidos,
    SUM(f.sales)               AS faturamento_total
FROM dw.fato_vendas f
JOIN dw.dim_tempo t ON f.sk_tempo_pedido = t.sk_tempo
GROUP BY t.ano
ORDER BY t.ano;

-- 2. Faturamento por Categoria de Produto (Fato + Dim Produto)
SELECT
    p.category,
    COUNT(*)                     AS itens_vendidos,
    SUM(f.sales)                 AS faturamento_total,
    ROUND(AVG(f.sales), 2)       AS ticket_medio_item
FROM dw.fato_vendas f
JOIN dw.dim_produto p ON f.sk_produto = p.sk_produto
GROUP BY p.category
ORDER BY faturamento_total DESC;

-- 3. Faturamento e tempo médio de envio por Região (Fato + Dim Localidade)
SELECT
    l.region,
    SUM(f.sales)                 AS faturamento_total,
    ROUND(AVG(f.dias_envio), 2)  AS media_dias_envio
FROM dw.fato_vendas f
JOIN dw.dim_localidade l ON f.sk_localidade = l.sk_localidade
GROUP BY l.region
ORDER BY faturamento_total DESC;

-- 4. Top 5 Clientes por Faturamento (Fato + Dim Cliente)
SELECT
    c.customer_name,
    c.segment,
    COUNT(DISTINCT f.order_id) AS total_pedidos,
    SUM(f.sales)               AS faturamento_total
FROM dw.fato_vendas f
JOIN dw.dim_cliente c ON f.sk_cliente = c.sk_cliente
GROUP BY c.customer_name, c.segment
ORDER BY faturamento_total DESC
LIMIT 5;