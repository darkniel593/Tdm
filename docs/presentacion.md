# Presentacion ejecutiva y tecnica

## Mensaje ejecutivo
La solucion implementa un componente de Test Data Management para ambientes no productivos que identifica datos sensibles, los anonimiza de forma deterministica y conserva la correlacion entre entidades.

## Mensaje tecnico
- Escaneo por columna con muestreo configurable.
- Deteccion de cédula, RUC natural, RUC de empresa, telefono y correo.
- Anonimizacion deterministica basada en semilla, scope y valor original.
- Preservacion de formato y trazabilidad completa.
- `documento_identidad` se trata como un atributo compartido y mixto entre clientes y facturas.
- La configuracion admite ambientes `dev` y `prod`, o una ruta explicita mediante `TDM_CONFIG_FILE`.

## Evidencia entregable
- Configuracion: `config/settings.yaml`
- Entradas: `data/input/*.csv`
- Salidas: `data/output/*.csv` y `data/output/*.json`
- Logs: `logs/tdm.log`

## Limitaciones actuales
- La entrada principal sigue siendo CSV.
- La evidencia de performance es basica y corresponde al dataset de ejemplo.
