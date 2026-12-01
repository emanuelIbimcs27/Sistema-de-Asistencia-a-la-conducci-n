% CARGAR_MAPA_QCAR  Carga el mapa de la pista al workspace para Simulink.
%
% Correr ANTES de compilar/correr el modelo (o ponerlo en
% Model Properties > Callbacks > InitFcn para que se cargue solo).
%
% Crea:
%   MAPA_QCAR   [N x 5]  x, y, theta, kappa, d_cruce de cada nodo
%               (se conecta con un bloque Constant a la entrada "mapa"
%                de la MATLAB Function adas_carril)
%   MAPA_EDGES  [M x 3]  origen, destino, longitud (ids en base 1, para MATLAB)
%               (todavia no se usa; es para el path planning)

archivo_nodos = 'qcar_map_nodos.csv';
archivo_edges = 'qcar_map_edges.csv';

T = readtable(archivo_nodos);
if ~all(ismember({'kappa', 'd_cruce'}, T.Properties.VariableNames))
    error(['Al mapa le faltan las columnas kappa o d_cruce. Vuelve a generarlo con la ' ...
           'version nueva de qcar_map.py (python qcar_map.py --reprocesar <crudo>.csv).']);
end
MAPA_QCAR = [T.x, T.y, T.theta, T.kappa, T.d_cruce];

E = readtable(archivo_edges);
MAPA_EDGES = [E.origen + 1, E.destino + 1, E.longitud];

fprintf('Mapa cargado: %d nodos, %d edges, %.1f m de carril (%d nodos en zona de interseccion)\n', ...
        size(MAPA_QCAR, 1), size(MAPA_EDGES, 1), sum(MAPA_EDGES(:, 3)), sum(MAPA_QCAR(:, 5) < 0.45));