# Router Monitor (Arquitectura Puertos y Adaptadores)

Proyecto análogo a `switch_monitor` pero orientado a routers e incluyendo métricas de ancho de banda crudas (ifInOctets/ifOutOctets) para una interfaz (índice 1 como ejemplo).

## Instalación
Usa el mismo entorno virtual y `requirements.txt` del proyecto principal (pysnmp).

## Uso
```bash
python -m router_monitor.interfaces.cli --host 192.168.1.1 --name edge-router --community public
```
Generará archivo JSONL diario en `data_routers/` y reporte Markdown en `router_reports/`.

## Notas
- Los octetos de interfaz son contadores acumulados. Para obtener bps reales: tomar dos muestras separadas t segundos y calcular `(octetos2 - octetos1) * 8 / t`.
- Ajustar OIDs a la interfaz deseada (cambiar sufijo `.1` por el índice de interfaz real).

## Extensiones sugeridas
- Implementar selección de interfaz vía argumento CLI.
- Soporte SNMPv3 similar al adaptador de switches.
- Cálculo automático de bps con muestreo periódico.
