-- Crea la base VuelosBDA y sus tablas.
-- Si la base ya existe, la borra antes: ejecutar solo para empezar de cero.
-- Ejecutar primero este archivo y despues sql/datos.sql.

USE master;
GO

IF DB_ID(N'VuelosBDA') IS NOT NULL
BEGIN
    ALTER DATABASE VuelosBDA SET SINGLE_USER WITH ROLLBACK IMMEDIATE;
    DROP DATABASE VuelosBDA;
END
GO

CREATE DATABASE VuelosBDA;
GO

USE VuelosBDA;
GO

CREATE TABLE destinos (
    id_destino  INT IDENTITY(1,1) PRIMARY KEY,
    ciudad      NVARCHAR(80) NOT NULL,
    pais        NVARCHAR(80) NOT NULL
);
GO

CREATE TABLE vuelos (
    id_vuelo     INT IDENTITY(1,1) PRIMARY KEY,
    id_destino   INT NOT NULL REFERENCES destinos(id_destino),
    fecha_salida DATE NOT NULL,
    capacidad    INT NOT NULL CHECK (capacidad > 0)
);
GO

CREATE TABLE pasajes (
    id_pasaje   INT IDENTITY(1,1) PRIMARY KEY,
    id_vuelo    INT NOT NULL REFERENCES vuelos(id_vuelo),
    fecha_venta DATE NOT NULL,
    precio      DECIMAL(12,2) NOT NULL CHECK (precio >= 0)
);
GO

CREATE TABLE metas_mensuales (
    anio             INT NOT NULL,
    mes              INT NOT NULL CHECK (mes BETWEEN 1 AND 12),
    vuelos_objetivo  INT NOT NULL CHECK (vuelos_objetivo >= 0),
    PRIMARY KEY (anio, mes)
);
GO
