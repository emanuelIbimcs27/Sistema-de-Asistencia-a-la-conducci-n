%% exportar_vuelta_csv.m
% Convierte el archivo .mat que guarda el bloque Host Disk en un CSV.
%
% Host Disk guarda una matriz [n_senales+1 x N]:
%   fila 1       -> tiempo de simulacion [s]
%   filas 2..71  -> matriz de deteccion 7x10 aplanada (Reshape [70 1])
%                   orden: objeto 1 (clase, conf, x1, y1, x2, y2, dist),
%                          objeto 2 (...), ..., objeto 10
%   filas 72..74 -> pose de odometria wheel: X, Y, THETA
%   fila 75      -> vel       (velocidad del encoder [m/s])     <- NUEVO
%   fila 76      -> throttle  (acelerador aplicado al QCar)     <- NUEVO
%   fila 77      -> (opcional) bandera "nueva deteccion"
%
% Tambien acepta los .mat viejos (sin vel ni throttle).
% Resultado: una fila por paso de tiempo (30 Hz), columnas con nombre.
%clear; clc;

%% 1) Elegir el archivo
[archivo, carpeta] = uigetfile('*.mat', 'Elige el .mat de la vuelta');
if isequal(archivo, 0)
    error('No se eligio ningun archivo.');
end
ruta = fullfile(carpeta, archivo);
S = load(ruta);
nombres_var = fieldnames(S);
M = S.(nombres_var{1});      % la unica variable que guarda Host Disk
fprintf('Variable "%s": %d filas x %d muestras\n', nombres_var{1}, size(M,1), size(M,2));

%% 2) Transponer: ahora cada fila es un instante de tiempo
D = M.';                     % [N x n_columnas]

%% 3) Nombres de columnas
Ts = 1/30;                   % paso fijo del modelo
campos = {'clase', 'conf', 'x1', 'y1', 'x2', 'y2', 'dist'};
nombres = {'t'};
for k = 1:10
    for c = 1:numel(campos)
        nombres{end+1} = sprintf('%s_%d', campos{c}, k); %#ok<SAGROW>
    end
end
nombres = [nombres, {'X', 'Y', 'THETA'}];     % 74 columnas base

% Detectar que version del modelo genero el archivo
n_base = numel(nombres);                       % 74
switch size(D, 2)
    case n_base                                % viejo, sin extras
        fprintf('Formato viejo: sin vel ni throttle.\n');
    case n_base + 1                            % viejo + bandera
        nombres = [nombres, {'nueva_det'}];
        fprintf('Formato viejo con bandera de deteccion.\n');
    case n_base + 2                            % nuevo
        nombres = [nombres, {'vel', 'throttle'}];
    case n_base + 3                            % nuevo + bandera
        nombres = [nombres, {'vel', 'throttle', 'nueva_det'}];
    otherwise
        error(['Hay %d columnas (sin contar el tiempo: %d). Se esperaban %d a %d. ' ...
               'Revisa el numero de entradas del Mux que va al Host Disk.'], ...
               size(D,2), size(D,2)-1, n_base, n_base+3);
end

%% 4) Tabla + numero de frame (para alinear con el video al etiquetar)
T = array2table(D, 'VariableNames', nombres);
T.frame = round(T.t / Ts);
T = movevars(T, 'frame', 'After', 't');

%% 5) Guardar CSV con el mismo nombre que el .mat
[~, base] = fileparts(archivo);
salida = fullfile(carpeta, [base '.csv']);
writetable(T, salida);

fprintf('Listo: %s  (%d filas, %d columnas)\n', salida, height(T), width(T));
fprintf('Duracion de la vuelta: %.1f s\n', T.t(end) - T.t(1));
fprintf('Frames con al menos una deteccion: %d\n', sum(T.conf_1 > 0));
if ismember('vel', T.Properties.VariableNames)
    fprintf('Velocidad: media %.2f m/s, max %.2f m/s\n', mean(T.vel), max(T.vel));
    fprintf('Throttle: min %.3f, max %.3f\n', min(T.throttle), max(T.throttle));
end
