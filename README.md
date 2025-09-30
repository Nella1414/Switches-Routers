# Switch Monitor (Arquitectura Puertos y Adaptadores)

Proyecto para recolectar métricas (CPU, temperatura, memoria, uptime, etc.) de un switch usando SNMP siguiendo arquitectura Hexagonal (puertos y adaptadores).

---
## 1. Estructura del proyecto
```
switch_monitor/
  domain/
    entities.py          # Entidad de dominio SwitchMetrics
    ports.py             # Puertos (interfaces) de obtención, repositorio y reporte
  application/
    use_cases.py         # Caso de uso CollectSwitchMetricsUseCase
  infrastructure/
    snmp_adapter.py      # Adaptador SNMP v2c
    snmp_v3_adapter.py   # Adaptador SNMP v3 (authPriv ejemplo)
    repository_file.py   # Persistencia JSON Lines
    report_markdown.py   # Generador de reportes Markdown
  interfaces/
    cli.py               # CLI
run_monitor.py            # Atajo: python run_monitor.py
requirements.txt          # Dependencias (pysnmp)
```

---
## 2. Prerrequisitos
Hardware / Acceso:
- Cable de consola (RJ45 a USB o USB-C según switch) o adaptador serial.
- PC con Windows (PowerShell) o Linux/Mac (adaptar comandos).

Software en tu PC:
- Python 3.10+ instalado y agregado a PATH.
- Terminal de consola para el switch (PuTTY / Tera Term / screen / minicom).
- (Opcional) Paquete Net-SNMP para ejecutar `snmpwalk` y validar OIDs.
  - Windows: descarga el instalador oficial de Net-SNMP y luego agrega la carpeta bin al PATH de tu sesión de PowerShell:
    - Instalador: https://sourceforge.net/projects/net-snmp/files/net-snmp%20binaries/5.5-binaries/net-snmp-5.5.0-2.x64.exe/download
    - Agregar a PATH (solo para la sesión actual):
      ```powershell
      $env:PATH += ";C:\usr\bin"
      ```
    - Para hacerlo permanente, ve a Configuración del sistema -> Variables de entorno -> edita PATH del usuario y añade `C:\usr\bin` o usa el siguiente comando en PowerShell:
      ```powershell
      setx PATH "$($env:PATH);C:\usr\bin"
      ```
    

Switch:
- Acceso físico (consola) inicial si aún no está configurada la IP de gestión.
- SNMP habilitado (v2c o v3) y accesible desde la red donde corre este script.

---
## 3. Conexión por consola (serial) al switch
1. Conecta el cable de consola al puerto console del switch y al puerto USB de tu PC.
2. Abre el Administrador de dispositivos (Windows) y localiza el número de puerto COM (por ejemplo COM5).
3. Abre PuTTY:
   - Connection type: Serial
   - Serial line: COM5 (ejemplo)
   - Speed (baud): 9600 (o el que use tu equipo: común 9600 / 115200)
4. Abre la sesión y entra al modo privilegiado (enable) si es Cisco:
   ```
   enable
   configure terminal
   ```

---
## 4. Configurar red de gestión (si aún no existe)
Ejemplo Cisco IOS (ajusta interfaz / VLAN):
```
interface vlan 10
 ip address 10.2.65.10 255.255.255.0
 no shutdown
exit
ip default-gateway 10.2.65.1
```
Verifica conectividad desde tu PC (ping):
```powershell
ping 10.2.65.10
```

---
## 5. Habilitar SNMP v2c (ejemplo Cisco IOS)
Escoge una comunidad NO trivial (no uses "public" en producción):
```
configure terminal
snmp-server community LAB-READ RO
end
write memory
```
O restringiendo por ACL:
```
ip access-list standard SNMP-MON
 permit 10.2.65.50 0.0.0.0   ! (host de monitoreo)
snmp-server community LAB-READ RO SNMP-MON
```

### SNMP v3 (opcional, más seguro)
```
configure terminal
snmp-server group MON-GRP v3 priv
snmp-server user monuser MON-GRP v3 auth sha AUTH_Pass123 priv aes 128 PRIV_Pass123
end
write memory
```
Luego usar el adaptador `SNMPv3MetricsProvider` en código.

---
## 6. Verificar OIDs con snmpwalk (recomendado)
Instalación rápida de Net-SNMP en Windows:

1) Descarga y ejecuta el instalador:
  https://sourceforge.net/projects/net-snmp/files/net-snmp%20binaries/5.5-binaries/net-snmp-5.5.0-2.x64.exe/download
2) Abre PowerShell y agrega la carpeta bin a tu PATH de la sesión (si no reiniciaste):
  ```powershell
  $env:PATH += ";C:\usr\bin"
  ```

Luego prueba con `snmpwalk` (ajusta IP y comunidad a tu entorno):
```
snmpwalk -v2c -c LAB-READ 10.2.65.10 1.3.6.1.2.1.1.1.0      # sysDescr
snmpwalk -v2c -c LAB-READ 10.2.65.10 1.3.6.1.2.1.1.3.0      # sysUpTime
```
Para CPU en Cisco (ejemplos):
- CISCO-PROCESS-MIB: `1.3.6.1.4.1.9.2.1.57.0` (5s average)
Temperatura (puede variar): `1.3.6.1.4.1.9.2.1.58.0` u objetos de CISCO-ENVMON-MIB.

Si tus OIDs son distintos, edita el archivo `snmp_adapter.py`:
```
CPU_OID = 'TU.OID.CPU'
TEMP_OID = 'TU.OID.TEMP'
```

---
## 7. Preparar entorno Python
Desde la carpeta raíz del proyecto (donde está `requirements.txt`):
```powershell
python -m venv .venv
./.venv/Scripts/Activate.ps1
pip install -r requirements.txt
```

Para salir del entorno:
```powershell
deactivate
```

---
## 8. Ejecución básica (SNMP v2c)
```powershell
python -m switch_monitor.interfaces.cli --host 10.2.65.10 --name core-switch --community LAB-READ
```
o usando el wrapper:
```powershell
python run_monitor.py --host 10.2.65.10 --name core-switch --community LAB-READ
```

Salida esperada (ejemplo):
```json
{
  "hostname": "core-switch",
  "cpu_usage_percent": 12.0,
  "temperature_celsius": 42.0,
  "memory_usage_percent": null,
  "uptime_seconds": 345678,
  "timestamp": "2025-09-23T10:15:11.123456Z"
}
```

Se generarán:
- Métrica en: `data/metrics_YYYYMMDD.jsonl` (append JSON por línea)
- Reporte Markdown: `reports/reporte_core-switch_YYYYMMDD_HHMMSS.md`

Desactivar reporte:
```powershell
python -m switch_monitor.interfaces.cli --host 10.2.65.10 --name core-switch --community LAB-READ --no-report
```

Cambiar directorios:
```powershell
python -m switch_monitor.interfaces.cli --host 10.2.65.10 --name core-switch --community LAB-READ --output-dir datos --reports-dir informes
```

---
## 9. Uso con SNMP v3
Crear un pequeño script (ejemplo `snmpv3_run.py`):
```python
from switch_monitor.infrastructure.snmp_v3_adapter import SNMPv3MetricsProvider
from switch_monitor.infrastructure.repository_file import JSONFileRepository
from switch_monitor.infrastructure.report_markdown import MarkdownReportGenerator
from switch_monitor.application.use_cases import CollectSwitchMetricsUseCase

provider = SNMPv3MetricsProvider(
    username='monuser',
    auth_key='AUTH_Pass123',
    priv_key='PRIV_Pass123'
)
repo = JSONFileRepository()
report = MarkdownReportGenerator()
use_case = CollectSwitchMetricsUseCase(provider, repo, report)
metrics = use_case.execute(host='10.2.65.10', hostname='core-switch-v3')
print(metrics.to_dict())
```
Ejecutar:
```powershell
python snmpv3_run.py
```

---
## 17. Guía paso a paso (ejemplo red 10.2.65.0/24)
Este flujo resume todo para un entorno donde tu PC está en 10.2.65.x con máscara 255.255.255.0.

1) Red del PC
  - Asegúrate de que tu PC tenga una IP del segmento 10.2.65.0/24 (ejemplo: 10.2.65.50, máscara 255.255.255.0, gateway 10.2.65.1 si aplica).

2) Conexión por consola al switch (si aún no tiene IP de gestión)
  - Conecta el cable de consola y abre PuTTY en modo Serial (ver sección 3 para detalles).

3) Configura IP de gestión en el switch (ejemplo Cisco IOS)
  ```
  configure terminal
  interface vlan 10
   ip address 10.2.65.10 255.255.255.0
   no shutdown
  exit
  ip default-gateway 10.2.65.1
  end
  write memory
  ```
  - Desde tu PC verifica conectividad:
    ```powershell
    ping 10.2.65.10
    ```

4) Habilita SNMP v2c en el switch (ejemplo)
  ```
  configure terminal
  snmp-server community LAB-READ RO
  end
  write memory
  ```

5) Instala Net-SNMP en Windows
  - Descarga el instalador oficial y ejecútalo:
    https://sourceforge.net/projects/net-snmp/files/net-snmp%20binaries/5.5-binaries/net-snmp-5.5.0-2.x64.exe/download
  - En PowerShell, añade la carpeta bin al PATH de tu sesión:
    ```powershell
    $env:PATH += ";C:\usr\bin"
    ```

6) Valida OIDs con snmpwalk (opcional pero recomendado)
  ```powershell
  snmpwalk -v2c -c LAB-READ 10.2.65.10 1.3.6.1.2.1.1.3.0   # sysUpTime
  ```

7) Prepara el entorno Python del proyecto
  ```powershell
  python -m venv .venv
  ./.venv/Scripts/Activate.ps1
  pip install -r requirements.txt
  ```

8) Ejecuta la recolección
  ```powershell
  python -m switch_monitor.interfaces.cli --host 10.2.65.10 --name core-switch --community LAB-READ
  # o
  python run_monitor.py --host 10.2.65.10 --name core-switch --community LAB-READ
  ```

9) Revisa resultados
  - Métricas JSONL: `data/metrics_YYYYMMDD.jsonl`
  - Reporte Markdown: `reports/reporte_core-switch_YYYYMMDD_HHMMSS.md`
  - Si no quieres reporte: añade `--no-report` al comando.

10) (Opcional) SNMP v3
  - Si tu entorno usa SNMPv3, sigue la sección 9 y ajusta usuario/credenciales.


---
## 10. Cálculo real de memoria (pendiente)
Actualmente `get_memory_usage` retorna `None`. Para implementarlo:
1. Hacer WALK a `1.3.6.1.2.1.25.2.3.1` (hrStorageTable).
2. Localizar entradas con `hrStorageType` = `1.3.6.1.2.1.25.2.1.2` (RAM).
3. Tomar `hrStorageAllocationUnits`, `hrStorageSize`, `hrStorageUsed`.
4. Calcular `% = (hrStorageUsed / hrStorageSize) * 100`.
5. Mapear índices y devolver el promedio o el específico.

---
## 11. Ejecución periódica (Windows Task Scheduler)
1. Abre Programador de tareas.
2. Crear tarea básica -> Trigger cada 5 minutos.
3. Acción: Iniciar un programa:
   - Programa: `C:\ruta\a\python.exe`
  - Argumentos: `-m switch_monitor.interfaces.cli --host 10.2.65.10 --name core-switch --community LAB-READ`
   - Iniciar en: carpeta del proyecto (para crear correctamente `data/`).

---
## 12. Solución de problemas
| Problema | Causa probable | Acción |
|----------|----------------|--------|
| Valores `null` | OID incorrecto o no soportado | Verificar con `snmpwalk` |
| Timeout | Filtro ACL / firewall / comunidad errónea | Probar ping y comunidad distinta |
| Reporte no aparece | Flag `--no-report` activado o permisos | Revisar directorio y permisos |
| SNMPv3 sin datos | Credenciales/priv protocolos incorrectos | Confirmar usuario y auth/priv en equipo |

Activar logs (sugerencia): modificar adaptador para usar `logging` y revisar eventos.

---
## 13. Extender
1. Adaptador para base de datos (InfluxDB, Prometheus exporter, Elasticsearch).
2. Módulo de alertas (umbral de temperatura / CPU) enviando correo o webhook.
3. Integrar scheduler interno (`APScheduler`).
4. Unificar código común Switch/Router en librería compartida.
5. Contenedor Docker (agregar Dockerfile + requirements congelados).

---
## 14. Seguridad mínima recomendada
- Evita comunidad "public".
- Restringe acceso SNMP por ACL.
- Prefiere SNMPv3 (authPriv) en producción.
- Control de versiones: no subir archivos con OIDs propietarios o contraseñas.

---
## 15. Licencia
Uso educativo.

---
## 16. Resumen rápido (cheat sheet)
```powershell
# 1. Activar entorno
python -m venv .venv
./.venv/Scripts/Activate.ps1
pip install -r requirements.txt

# 2. Probar conectividad
ping 10.2.65.10

# 3. Validar OIDs (ejemplo requiere snmpwalk instalado)
snmpwalk -v2c -c LAB-READ 10.2.65.10 1.3.6.1.2.1.1.3.0

# 4. Ejecutar recolección
python -m switch_monitor.interfaces.cli --host 10.2.65.10 --name core-switch --community LAB-READ
```
