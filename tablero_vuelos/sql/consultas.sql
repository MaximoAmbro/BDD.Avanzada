-- Consultas de los indicadores del tablero.
-- Cada bloque empieza con una linea que dice INDICADOR, dos puntos y el nombre del indicador.
-- Para cambiar el tablero, modificar la consulta correspondiente.

USE VuelosBDA;
GO

-- INDICADOR: ventas_por_mes
SELECT YEAR(p.fecha_venta)  AS anio,
       MONTH(p.fecha_venta) AS mes,
       COUNT(*)             AS pasajes_vendidos,
       SUM(p.precio)        AS monto_total
FROM pasajes p
GROUP BY YEAR(p.fecha_venta), MONTH(p.fecha_venta)
ORDER BY anio, mes;
GO

-- INDICADOR: ventas_por_destino
SELECT d.ciudad,
       d.pais,
       COUNT(p.id_pasaje)         AS pasajes_vendidos,
       COALESCE(SUM(p.precio), 0) AS monto_total
FROM destinos d
JOIN vuelos v       ON v.id_destino = d.id_destino
LEFT JOIN pasajes p ON p.id_vuelo = v.id_vuelo
GROUP BY d.id_destino, d.ciudad, d.pais
ORDER BY monto_total DESC;
GO

-- INDICADOR: cumplimiento_meta
-- Cuenta los vuelos vendidos por mes: vuelos con al menos un pasaje.
SELECT m.anio,
       m.mes,
       m.vuelos_objetivo,
       COUNT(DISTINCT CASE WHEN p.id_pasaje IS NOT NULL THEN v.id_vuelo END) AS vuelos_vendidos,
       CASE WHEN COUNT(DISTINCT CASE WHEN p.id_pasaje IS NOT NULL THEN v.id_vuelo END) >= m.vuelos_objetivo
            THEN N'cumple'
            ELSE N'no cumple'
       END AS estado
FROM metas_mensuales m
LEFT JOIN vuelos v  ON YEAR(v.fecha_salida) = m.anio AND MONTH(v.fecha_salida) = m.mes
LEFT JOIN pasajes p ON p.id_vuelo = v.id_vuelo
GROUP BY m.anio, m.mes, m.vuelos_objetivo
ORDER BY m.anio, m.mes;
GO
