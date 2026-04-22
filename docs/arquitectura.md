# Arquitectura de la solucion

## Proposito
Este componente de TDM recibe archivos CSV relacionales, identifica columnas con datos sensibles, aplica anonimización deterministica y genera evidencia de trazabilidad.

## Flujo funcional
1. Se carga la configuracion desde `config/settings.yaml`.
2. Se escanean los archivos de entrada con muestreo configurable.
3. Se calcula la probabilidad de pertenencia por tipo sensible.
4. Se anonimizan las columnas o celdas que superan el umbral.
5. Se generan reportes de escaneo, auditoria y metricas.

## Componentes
- `app/main.py`: orquestacion del flujo.
- `app/scanner.py`: deteccion por columna con muestreo.
- `app/transform.py`: aplicacion de reglas de anonimización.
- `app/anonymizer.py`: generacion deterministica de valores sinteticos.
- `app/report.py`: persistencia de CSV y JSON.
- `app/utils.py`: logging y generacion de datos de prueba.

## Diagrama
```mermaid
flowchart TD
    A[config/settings.yaml] --> B[app/main.py]
    B --> C[app/scanner.py]
    C --> D[data/output/scan_report.csv]
    B --> E[app/transform.py]
    E --> F[app/anonymizer.py]
    F --> G[data/output/anon_*.csv]
    E --> H[data/output/transformation_audit.csv]
    B --> I[data/output/execution_metrics.json]
```

## Consideraciones
- La correlacion se preserva mediante `scope`.
- En el ejemplo funcional, `documento_identidad` se comparte entre clientes y facturas para representar el mismo atributo logico.
- `documento_identidad` se trata como una columna mixta porque puede contener cédula, RUC natural o RUC de empresa.
- La configuracion se resuelve por ambiente con `TDM_ENV` o `TDM_CONFIG_FILE`.
- El proceso es reproducible gracias a `seed_secret`.
- El escaneo usa `sample_size` para limitar el costo por columna.
