# TDM Anonymization Challenge

## 1. Objetivo
Este proyecto implementa una solución funcional de **Test Data Management (TDM)** enfocada en:

- escaneo e identificación de datos sensibles por columna,
- anonimización determinística,
- preservación de formato,
- preservación de correlación entre entidades relacionadas,
- trazabilidad de reglas aplicadas.

La solución fue diseñada para atender el desafío técnico de anonimización planteado en el ejercicio.

## 2. Tipos de datos sensibles soportados
Actualmente se implementan los siguientes tipos:

- Cédula ecuatoriana (`cedula_ec`)
- Teléfono móvil ecuatoriano (`telefono_ec`)
- Correo electrónico (`email`)

## 3. Enfoque funcional

### 3.1 Escaneo
Cada archivo CSV de entrada es escaneado columna por columna.  
Para cada columna, el motor calcula una probabilidad de pertenencia a uno de los tipos sensibles soportados.

### 3.2 Anonimización por umbral
Una columna se anonimiza cuando su score es mayor o igual al umbral configurable.  
Umbral por defecto: `0.90`.

### 3.3 Anonimización determinística
El motor de anonimización utiliza una combinación de:

- secreto (`seed_secret`)
- scope de correlación
- valor original

Con esto genera un valor transformado estable y reproducible.

Esto garantiza:

- repetibilidad entre ejecuciones,
- consistencia entre entornos,
- preservación de correlación entre tablas.

### 3.4 Preservación de correlación
Las columnas que representan el mismo atributo lógico del negocio se agrupan bajo un mismo scope de correlación.

Ejemplo:

- `clientes.csv.cedula`
- `facturas.csv.cedula_cliente`

Ambas pertenecen al mismo scope, por lo que producen el mismo valor anonimizado para el mismo dato original.

### 3.5 Manejo de columnas mixtas
La columna `notificaciones.csv.destino` puede almacenar correo o teléfono según el canal de notificación.  
Por ello se trata como una columna mixta y se anonimiza valor por valor, detectando el tipo sensible real antes de aplicar la transformación.

## 4. Estructura del proyecto

```text
tdm_anonymization/
│
├── app/
├── config/
├── data/
│   ├── input/
│   └── output/
├── logs/
├── requirements.txt
└── README.md
```

## 5. Instalación

### 5.1 Crear entorno virtual
```bash
python -m venv .venv
```

### 5.2 Activar entorno
**Windows**
```bash
.venv\Scripts\activate
```

**Linux/macOS**
```bash
source .venv/bin/activate
```

### 5.3 Instalar dependencias
```bash
pip install -r requirements.txt
```

## 6. Ejecución

### 6.1 Generar datos de prueba
```bash
python -m app.generate_sample_data
```

### 6.2 Ejecutar escaneo y anonimización
```bash
python -m app.main
```

## 7. Salidas generadas
El proceso genera los siguientes artefactos en `data/output/`:

- `scan_report.csv`
- `anon_clientes.csv`
- `anon_facturas.csv`
- `anon_notificaciones.csv`
- `transformation_audit.csv`
- `execution_metrics.json`

## 8. Logging
Se generan logs estructurados en:

- `logs/tdm.log`

## 9. Decisiones clave de diseño

- **Python** fue elegido por su portabilidad y rapidez de implementación.
- **CSV** fue utilizado como formato de entrada reproducible y simple para pruebas locales.
- La anonimización determinística fue implementada con lógica basada en hash.
- Se introdujeron grupos de correlación para preservar integridad entre tablas relacionadas.
- Las columnas mixtas se resuelven mediante detección por valor.

## 10. Limitaciones actuales

- La implementación actual se enfoca en entrada por CSV.
- La detección está limitada a tres tipos sensibles.
- No existe todavía integración con catálogos de metadatos externos.
- No se incluye interfaz gráfica.

## 11. Mejoras futuras sugeridas

- Agregar detección de RUC natural y jurídico.
- Persistir metadatos técnicos de linaje.
- Incorporar pruebas unitarias y benchmarking.
- Soportar fuentes relacionales como PostgreSQL o SQLite.
- Exportar reportes en HTML o PDF.

## 12. Resultado alcanzado
La solución implementa un componente funcional de TDM que:

- escanea columnas de datasets relacionales,
- calcula probabilidad de pertenencia a tipos sensibles,
- aplica anonimización determinística con preservación de formato,
- mantiene correlación entre entidades relacionadas,
- genera artefactos de trazabilidad y métricas de ejecución.

Con esto se cubre el alcance funcional mínimo exigido para el desafío de anonimización del ejercicio técnico.
