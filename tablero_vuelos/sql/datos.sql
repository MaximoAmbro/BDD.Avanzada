-- Carga de datos de prueba para VuelosBDA.
-- Requiere haber ejecutado antes sql/crear_bd.sql.
-- Los vuelos vendidos por mes son aleatorios: cada ejecucion produce valores distintos.
-- Meses que no cumplen la meta (menos de 10 vuelos vendidos): 2, 4, 6, 7, 8 y 11.
-- Meses que cumplen: 10 a 30 vuelos vendidos.

USE VuelosBDA;
GO

INSERT INTO destinos (ciudad, pais) VALUES
    (N'Rio de Janeiro', N'Brasil'),
    (N'Madrid',         N'Espana'),
    (N'Miami',          N'Estados Unidos'),
    (N'Santiago',       N'Chile'),
    (N'Punta Cana',     N'Republica Dominicana');
GO

-- Meta fija: 10 vuelos vendidos por mes
INSERT INTO metas_mensuales (anio, mes, vuelos_objetivo)
SELECT 2026, t.m, 10
FROM (VALUES (1),(2),(3),(4),(5),(6),(7),(8),(9),(10),(11),(12)) AS t(m);
GO

DECLARE @mes INT = 1;
DECLARE @cantidad INT;
DECLARE @vuelos_por_mes TABLE (mes INT PRIMARY KEY, cantidad INT NOT NULL);

WHILE @mes <= 12
BEGIN
    IF @mes IN (2, 4, 6, 7, 8, 11)
        SET @cantidad = ABS(CHECKSUM(NEWID())) % 10;          -- 0 a 9
    ELSE
        SET @cantidad = 10 + ABS(CHECKSUM(NEWID())) % 21;     -- 10 a 30

    INSERT INTO @vuelos_por_mes (mes, cantidad) VALUES (@mes, @cantidad);
    SET @mes += 1;
END;

;WITH nums AS (
    SELECT TOP (30) ROW_NUMBER() OVER (ORDER BY (SELECT NULL)) AS n
    FROM sys.all_objects
)
INSERT INTO vuelos (id_destino, fecha_salida, capacidad)
SELECT ((n - 1 + vm.mes) % 5) + 1,
       DATEFROMPARTS(2026, vm.mes, 1 + (n - 1) % 28),
       180
FROM @vuelos_por_mes vm
CROSS JOIN nums
WHERE n <= vm.cantidad;
GO

-- Pasajes: entre 60 y 159 ventas por vuelo, fechadas antes de la salida
;WITH nums AS (
    SELECT TOP (160) ROW_NUMBER() OVER (ORDER BY (SELECT NULL)) AS n
    FROM sys.all_objects a
    CROSS JOIN sys.all_objects b
)
INSERT INTO pasajes (id_vuelo, fecha_venta, precio)
SELECT v.id_vuelo,
       DATEADD(DAY, -((n * 7) % 60) - 1, v.fecha_salida),
       CAST(80 + (v.id_destino * 45) + ((n * 11) % 40) AS DECIMAL(12,2))
FROM vuelos v
CROSS JOIN nums
WHERE n <= 60 + (v.id_vuelo * 13) % 100;
GO

-- Verificacion: vuelos vendidos y meta por mes
SELECT m.mes,
       m.vuelos_objetivo,
       COUNT(DISTINCT CASE WHEN p.id_pasaje IS NOT NULL THEN v.id_vuelo END) AS vuelos_vendidos
FROM metas_mensuales m
LEFT JOIN vuelos v   ON YEAR(v.fecha_salida) = m.anio AND MONTH(v.fecha_salida) = m.mes
LEFT JOIN pasajes p  ON p.id_vuelo = v.id_vuelo
GROUP BY m.mes, m.vuelos_objetivo
ORDER BY m.mes;
GO
