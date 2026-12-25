# Publicación de la edición pública en GitHub

Esta edición es una copia independiente. No sustituye al repositorio privado
`AngelVega-Santos/mexico-en-datos-2026`, que conserva el historial y los PDF
de respaldo. No existe todavía un repositorio remoto nuevo verificado.

## Preparación en macOS

Guarda el ZIP sin descomprimir en Descargas. En Terminal ejecuta:

```bash
mkdir -p "$HOME/GitHub-local"
unzip -n "$HOME/Downloads/Mexico_en_datos_2026_Edicion_Publica.zip" -d "$HOME/GitHub-local"
cd "$HOME/GitHub-local/mexico-en-datos-2026-publico" && git init -b main
```

Usa una carpeta nueva, no la del respaldo privado. En GitHub Desktop:

1. File → Add Local Repository; selecciona `~/GitHub-local/mexico-en-datos-2026-publico`.
2. En Changes, revisa que estén los cinco estudios, `.github/workflows/validar.yml`,
   `.gitignore`, `.gitattributes`, README, CITATION y LICENSE.
3. Escribe `Edición pública reproducible de México en datos 2026` y haz Commit to main.
4. Publish repository; nombre `mexico-en-datos-2026-publico`. Conserva inicialmente
   la opción de repositorio privado y revisa la descripción.
5. Comprueba Actions (cinco estudios y cinco artefactos), README y la opción de
   citación. No publiques contraseñas ni archivos privados.
6. Tras la revisión, cambia la visibilidad desde Settings, crea una release
   `v1.0.0` en `main`, y fija la fecha de publicación real en CITATION.cff.
   Si haces ese cambio antes de la release, espera el resultado de Actions
   y selecciona el commit final al crear la etiqueta.

No vuelvas a subir los dos PDF externos de Hacienda. Sus URL y hashes están
registrados en el manifiesto. Los CSV incluidos conservan sus datos; para el
procedimiento opcional de extracción, consulta el README de gasto.

Para la difusión, usa el enlace nuevo una vez que sea público.
