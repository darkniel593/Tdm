"""
Módulo para la generación de datos de muestra.

Crea archivos CSV simulados (`clientes.csv`, `facturas.csv`, `notificaciones.csv`)
que sirven como datos de entrada de prueba (mock) para la detección de datos sensibles. 
Utiliza generadores aleatorios coherentes, como el de cédulas de identidad ecuatorianas.
"""
from __future__ import annotations

from pathlib import Path
import csv
import os
import random
from datetime import date, timedelta

from app.utils import (
    generate_valid_ec_cedula,
    generate_valid_ec_ruc_empresa,
    generate_valid_ec_ruc_natural,
)

FIRST_NAMES = ["Ana", "Luis", "Carla", "Pedro", "Maria", "Jorge", "Sofia", "Daniel"]
LAST_NAMES = ["Perez", "Gomez", "Romero", "Morales", "Lopez", "Vera", "Mendoza", "Cruz"]
STREETS = [
    "Av Amazonas y Naciones Unidas",
    "Av 6 de Diciembre y Eloy Alfaro",
    "Calle Loja y Guayaquil",
    "Av Colon y Reina Victoria",
    "Av Patria y 10 de Agosto",
]


def random_phone() -> str:
    """
    Genera una cadena numérica que simula un número de teléfono celular ecuatoriano.

    Returns:
        str: Cadena de 10 dígitos que comienza con '09' seguida de 8 números aleatorios.
    """
    return "09" + "".join(str(random.randint(0, 9)) for _ in range(8))


def random_email(nombre: str, apellido: str) -> str:
    """
    Genera una dirección de correo electrónico aleatoria basada en un nombre y apellido.

    Args:
        nombre (str): Nombre de la persona.
        apellido (str): Apellido de la persona.

    Returns:
        str: Dirección de correo electrónico generada en formato 'nombre.apellido@testmail.com'.
    """
    return f"{nombre.lower()}.{apellido.lower()}@testmail.com"


def _resolve_row_count(row_count: int | None = None) -> int:
    """
    Resuelve la cantidad de registros a generar.

    Args:
        row_count (int | None): Valor explicito de filas a generar.

    Returns:
        int: Cantidad final de registros.
    """
    if row_count is not None:
        return row_count

    env_value = os.getenv("TDM_SAMPLE_ROWS")
    if env_value:
        return max(1, int(env_value))

    return 10


def main(row_count: int | None = None) -> None:
    """
    Función principal que orquesta la creación de los archivos CSV de prueba.

    El flujo consiste en:
    1. Establecer una semilla para números aleatorios, garantizando reproductibilidad.
    2. Asegurar que exista el directorio destino 'data/input'.
    3. Construir listas de variables y relacionarlas lógicamente en tres categorías:
       clientes, facturas y notificaciones.
    4. Guardar estas categorías como tres archivos CSV distintos con sus respectivos encabezados.
    """
    random.seed(42)
    total_rows = _resolve_row_count(row_count)

    input_path = Path("data/input")
    input_path.mkdir(parents=True, exist_ok=True)

    clientes = []
    facturas = []
    notificaciones = []
    base_date = date(2026, 4, 1)

    document_kinds = ["cedula", "ruc_natural", "ruc_empresa"]

    for i in range(1, total_rows + 1):
        customer_id = f"CUS{i:03d}"
        nombre = random.choice(FIRST_NAMES)
        apellido = random.choice(LAST_NAMES)
        telefono = random_phone()
        email = random_email(nombre, apellido)
        direccion = random.choice(STREETS)
        document_kind = random.choice(document_kinds)

        if document_kind == "cedula":
            documento_identidad = generate_valid_ec_cedula(random.randint(1, 24))
        elif document_kind == "ruc_natural":
            documento_identidad = generate_valid_ec_ruc_natural(random.randint(1, 24))
        else:
            documento_identidad = generate_valid_ec_ruc_empresa(random.randint(1, 24))

        clientes.append({
            "customer_id": customer_id,
            "nombre": nombre,
            "apellido": apellido,
            "documento_identidad": documento_identidad,
            "telefono": telefono,
            "email": email,
            "direccion": direccion,
        })

        facturas.append({
            "invoice_id": f"FAC{i:03d}",
            "customer_id": customer_id,
            "documento_identidad": documento_identidad,
            "monto": f"{random.uniform(10, 250):.2f}",
            "fecha_factura": (base_date + timedelta(days=i - 1)).isoformat(),
        })

        canal = "EMAIL" if i % 2 == 0 else "SMS"
        destino = email if canal == "EMAIL" else telefono

        notificaciones.append({
            "notification_id": f"NOT{i:03d}",
            "customer_id": customer_id,
            "canal": canal,
            "destino": destino,
            "fecha_envio": f"{(base_date + timedelta(days=i - 1)).isoformat()} 10:00:00",
        })

    for filename, rows in [
        ("clientes.csv", clientes),
        ("facturas.csv", facturas),
        ("notificaciones.csv", notificaciones),
    ]:
        with open(input_path / filename, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)

    print("Sample data generated successfully.")


if __name__ == "__main__":
    main()
