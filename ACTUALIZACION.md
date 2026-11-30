# Actualización Just the Docs V3

Paquete acumulativo de la V2, con todas las páginas de marco teórico, arquitectura, implementación y resultados, más 20 capturas aportadas por el equipo, fotografía anotada de la pista, video YouTube incrustado, cinco videos locales y miniaturas. No modifica el modelo SLX ni los scripts de control.

## Instalar
1. Abre tu repositorio local con GitHub Desktop. Crea una rama `docs-v3` desde `main`.
2. Copia el contenido interior de este ZIP a la raíz del repositorio; acepta reemplazar archivos del sitio. Conserva `Gemfile`, `Gemfile.lock`, `.github/workflows/pages.yml` y los demás archivos existentes. No borres carpetas completas.
3. Revisa Changes, haz commit (`Documentación ADAS V3 y evidencias experimentales`) y Push origin; integra a main mediante pull request.
4. Confirma Settings > Pages > GitHub Actions. Verifica Actions y abre el sitio. Usa GitHub Desktop en lugar de la subida web: algunos MP4 superan 25 MB. Cada archivo está por debajo de 100 MiB.

## Verificación local
`bundle install` y `bundle exec jekyll serve` desde la raíz del repositorio existente. Los enlaces locales utilizan `relative_url`. La compilación y el despliegue deben verificarse en el entorno real.

## Alcance
Los videos se reproducen bajo demanda, sin autoplay. Dos videos fueron recomprimidos para web; se conservan duración y pista de audio, si existe. Los tres restantes se incluyen sin cambios. YouTube debe permitir inserción; se ofrece un enlace alternativo. Verifica autorización para publicar videos e imágenes que muestran personas y equipos. Las capturas documentan el cableado mostrado; no se han ejecutado ni modificado algoritmos.

Las capturas complementarias pendientes aparecen en la galería. Verificar el acceso de Drive y los modelos binarios antes de una entrega reproducible.
