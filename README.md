# ADAS · QCar 1

Sitio en español del proyecto terminal de Emanuel Iturbe Rebolledo y Diego Márquez Esqueda. Funciona con Jekyll, Just the Docs y GitHub Pages. El repositorio contiene la documentación editable y las figuras. Las instrucciones de operación del vehículo describen el equipo y los archivos de laboratorio necesarios.

## Publicar en GitHub Pages

1. Descomprime el ZIP y crea un repositorio en tu cuenta de GitHub con rama principal `main`.
2. Desde la carpeta que contiene este README, sube **su contenido** a la raíz del repositorio, incluyendo `.github/workflows/pages.yml`. Con GitHub Desktop puedes añadir esa carpeta como repositorio, hacer el primer commit y elegir **Publish repository**. La carpeta oculta `.github` queda incluida por Git.
3. En **Settings → Pages → Build and deployment → Source** selecciona **GitHub Actions**.
4. En **Actions → Deploy Jekyll site to Pages → Run workflow**, selecciona `main`. Los siguientes cambios en `main` publicarán una nueva versión automáticamente.
5. Abre la dirección indicada en el despliegue de **github-pages**. El flujo detecta el nombre del repositorio y ajusta las rutas de imágenes, navegación y búsqueda.

## Editar y probar

- `index.md` es la portada. `manual.md` y `reporte.md` definen las dos ramas.
- Cada capítulo está en `docs/`. Su encabezado YAML define el título, la rama con `parent` y el orden con `nav_order`.
- Coloca las nuevas capturas en `assets/figuras/`. El capítulo **Guía de capturas del modelo** indica bloques, encuadres y pies de figura. Utiliza nombres sin espacios y el filtro Liquid `relative_url` como en las imágenes existentes.
- Con Ruby 3.3 y Bundler instalados, ejecuta `bundle install` y `bundle exec jekyll serve`. Abre la dirección local que indique Jekyll.
- Para verificar la compilación de un sitio de proyecto, ejecuta `bundle exec jekyll build --baseurl /qcar-terminal`.

La revisión distingue el estado estático del SLX, las métricas guardadas en los notebooks y los resultados de pista reportados en las diapositivas. El enlace compartido de Drive se encuentra en el capítulo de datos.
