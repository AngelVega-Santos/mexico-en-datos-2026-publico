# Validación local

Registro histórico de la edición privada. Ver actualización al final.

Fecha de referencia: 22 de diciembre de 2026.

- Integridad SHA-256: verificada para 6 archivos de fuentes.
- 18 filas de gasto mensual, 31 filas de clasificación funcional en cada
  tabla trimestral; coincidencia de conceptos y cifras observadas de septiembre.
- Conciliaciones de categorías, totales y avances: aprobadas, con tolerancia
  explícita de redondeo.
- Ruff: aprobado.
- Black: aprobado para archivos .py; estándar de 88 caracteres.
- Pytest: 4 pruebas aprobadas, incluida detección de corrupción del archivo.
- Ejecución del programa completo: aprobada.
- Ocho PNG y ocho SVG generados, inspección visual del conjunto.
- Notebook opcional: las rutinas invocadas están probadas por el programa,
  no se garantiza ejecución en cualquier instalación de Jupyter.
- CI disponible, aún no ejecutada en GitHub.

## Edición pública | 24 de diciembre de 2026

Sin los dos PDF externos: seis pruebas aprobadas (dos añadidas para
comprobar que los CSV son obligatorios y que un PDF local alterado se
rechaza), Ruff, Black, ejecución del programa y cuatro celdas del notebook.
Las tablas y el JSON de indicadores coinciden con la edición privada.
Consulta la [auditoría integrada](../docs/AUDITORIA.md).
