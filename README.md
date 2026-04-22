# TDM Anonimización - Desafío Técnico

## 1. Objetivo
Este proyecto implementa una solución funcional de **Test Data Management (TDM)** enfocada en:

- escaneo e identificación de datos sensibles por columna,
- anonimización determinística,
- preservación de formato,
- preservación de correlación entre entidades relacionadas,
- trazabilidad de reglas aplicadas.

La solución fue diseñada para atender el desafío técnico de anonimización planteado en el ejercicio.

## 2. Alcance cubierto del desafío
La solución cubre los siguientes puntos del ejercicio 1:

- escáner e identificación de datos sensibles por columna mediante muestreo,
- cálculo de probabilidad de pertenencia a tipos sensibles,
- umbral configurable para decidir anonimización,
- anonimización determinística basada en semilla y scope,
- preservación de formato y validez del dato anonimizado,
- preservación de correlación e integridad lógica entre tablas relacionadas,
- trazabilidad mediante reportes de escaneo, auditoría de transformación y métricas de ejecución.

## 3. Requisitos previos
- **Python 3.12**
- `pip` disponible
- entorno virtual recomendado
- sistema operativo compatible: Windows, Linux o macOS

## 4. Tipos de datos sensibles soportados
Actualmente se implementan los siguientes tipos:

- Cédula ecuatoriana (`cedula_ec`)
- RUC natural (`ruc_natural`)
- RUC de empresa (`ruc_empresa`)
- Teléfono móvil ecuatoriano (`telefono_ec`)
- Correo electrónico (`email`)

## 5. Enfoque funcional

### 5.1 Escaneo
Cada archivo CSV de entrada es escaneado columna por columna. Para cada columna, el motor calcula una probabilidad de pertenencia a uno de los tipos sensibles soportados usando un muestreo configurable.

### 5.2 Anonimización por umbral
Una columna se anonimiza cuando su score es mayor o igual al umbral configurable.  
Umbral por defecto: `0.90`.

### 5.3 Anonimización determinística
El motor de anonimización utiliza una combinación de:

- secreto (`seed_secret`)
- scope de correlación
- valor original

Con esto genera un valor transformado estable y reproducible.

Esto garantiza:

- repetibilidad entre ejecuciones,
- consistencia entre entornos,
- preservación de correlación entre tablas.

### 5.4 Preservación de correlación
Las columnas que representan el mismo atributo lógico del negocio se agrupan bajo un mismo scope de correlación.

Ejemplo:

- `clientes.csv.documento_identidad`
- `facturas.csv.documento_identidad`

Ambas pertenecen al mismo scope, por lo que producen el mismo valor anonimizado para el mismo dato original.

### 5.5 Manejo de columnas mixtas
Las columnas `clientes.csv.documento_identidad` y `facturas.csv.documento_identidad` pueden almacenar cédula, RUC natural o RUC de empresa según el cliente.  
Por ello se tratan como columnas mixtas y se anonimiza valor por valor, detectando el tipo sensible real antes de aplicar la transformación.  
La columna `notificaciones.csv.destino` también se trata como mixta porque puede almacenar correo o teléfono según el canal de notificación.

### 5.6 Muestreo
El parámetro `sample_size` controla cuántos valores por columna se evalúan durante el escaneo.  
Cuando la columna tiene más registros que el tamaño de muestra, se toma una muestra determinista para mantener reproducibilidad.

## 6. Estructura del proyecto

```text
tdm_anonymization/
│
├── app/
├── config/
├── docs/
├── data/
│   ├── input/
│   └── output/
├── logs/
├── requirements.txt
├── tests/
└── README.md
```

## 7. Instalación

### 7.1 Crear entorno virtual
```bash
python -m venv .venv
```

### 7.2 Activar entorno
**Windows**
```bash
.venv\Scripts\activate
```

**Linux/macOS**
```bash
source .venv/bin/activate
```

### 7.3 Instalar dependencias
```bash
pip install -r requirements.txt
```

## 7.4 Configuración por ambiente
La aplicación resuelve la configuración según la siguiente prioridad:

1. `TDM_CONFIG_FILE` si se define con una ruta explícita.
2. `TDM_ENV` si se define como `dev` o `prod`.
3. `config/settings.dev.yaml` si no se define ninguna variable.
4. `config/settings.yaml` como respaldo.

Ejemplos:

```bash
export TDM_ENV=dev
python -m app.main
```

```bash
export TDM_ENV=prod
python -m app.main
```

```bash
export TDM_CONFIG_FILE=config/settings.prod.yaml
python -m app.main
```

## 8. Ejecución

### 8.1 Generar datos de prueba
```bash
python -m app.generate_sample_data
```

Para generar un volumen mayor:
```bash
TDM_SAMPLE_ROWS=1000 python -m app.generate_sample_data
```

### 8.2 Ejecutar escaneo y anonimización
```bash
python -m app.main
```

## 9. Salidas generadas
El proceso genera los siguientes artefactos en `data/output/`:

- `scan_report.csv`
- `anon_clientes.csv`
- `anon_facturas.csv`
- `anon_notificaciones.csv`
- `transformation_audit.csv`
- `execution_metrics.json`

## 10. Documentacion de soporte
Se incluyen entregables de referencia en:

- `docs/arquitectura.md`
- `docs/presentacion.md`

## 11. Logging
Se generan logs estructurados en:

- `logs/tdm.log`

## 12. Buenas prácticas implementadas
- configuración externa mediante YAML,
- separación por módulos,
- logging estructurado,
- muestreo configurable,
- umbral configurable,
- reproducibilidad por semilla,
- correlación preservada por grupos de scope,
- tratamiento especial para columnas mixtas,
- artefactos de auditoría y métricas.

## 13. Limitaciones actuales
- La implementación actual se enfoca en entrada por CSV.
- No existe todavía integración con catálogos de metadatos externos.
- No se incluye interfaz gráfica.
- La evidencia de performance es básica y corresponde al dataset de ejemplo.

## 14. Mejoras futuras sugeridas
- Persistir metadatos técnicos de linaje.
- Soportar fuentes relacionales como PostgreSQL o SQLite.
- Exportar reportes en HTML o PDF.

## 15. Resultado alcanzado
La solución implementa un componente funcional de TDM que:

- escanea columnas de datasets relacionales,
- calcula probabilidad de pertenencia a tipos sensibles,
- aplica anonimización determinística con preservación de formato,
- mantiene correlación entre entidades relacionadas,
- genera artefactos de trazabilidad y métricas de ejecución.

Con esto se cubre el alcance funcional principal exigido para el desafío de anonimización del ejercicio técnico.
