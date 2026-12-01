# Panel de 4 ESP32 con secuencias independientes

Esta versión permite:

- Control manual individual o grupal.
- Una secuencia distinta para cada ESP32.
- Iniciar/detener cada secuencia por separado.
- Repetición independiente en cada semáforo.
- Ejecutar las cuatro secuencias al mismo tiempo.
- Copiar la secuencia del Semáforo 1 a los cuatro.

## Ejecutar

1. Instala Python.
2. En esta carpeta ejecuta:

   pip install -r requirements.txt

3. Luego:

   python app.py

4. Abre:

   http://127.0.0.1:5000

Usa las IP reales que imprimen tus ESP32 en el Monitor Serie.
