# Tablero de vuelos

Tablero de indicadores de ventas de pasajes sobre la base VuelosBDA (SQL Server).

## Pasos para iniciar
1.  Instalar las dependencias (pip install -r requirements.txt)
2.  Ejecutar los query de la carpeta de sql
3. Abrir config.py y revisar SERVIDOR. Tiene que coincidir con el nombre de la instancia de SQL Server  (por ejemplo localhost o NOMBRE-PC\NOMBREINSTANCIA).

## Uso

- `ejecutar.bat`: genera `salida/tablero.html` y lo abre en el navegador.
- `probar.bat`: corre las pruebas y el diagnóstico de los indicadores.

## Indicadores

- **Ventas por mes:** monto y cantidad de pasajes vendidos por mes.
- **Ventas por destino:** monto y cantidad de pasajes vendidos por destino.
- **Cumplimiento de la meta:** por mes, cantidad de vuelos vendidos contra la meta. Un vuelo está vendido si tiene al menos un pasaje. La meta es de 10 vuelos vendidos por mes. Si no se alcanza, el mes figura como "no cumple".