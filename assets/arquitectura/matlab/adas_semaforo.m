function [throttle_adas, luz_paro, estado, d_sem, color] = adas_semaforo(vel, det, throttle)
%#codegen
% ASISTENCIA DE SEMAFORO (no pasarse el rojo) - QCar1
%
% Entradas:
%   vel       From [Vel]              velocidad del motor en cuentas/s
%   det       From [matrix_detection] matriz [7 x 10]: id, conf, x1, y1, x2, y2, distancia[m]
%   throttle  throttle que SALE de adas_stop (conexion en cadena)
%
% Salidas:
%   throttle_adas  throttle que va al QCar
%   luz_paro       1 mientras el sistema tiene detenido el coche
%   estado         0 = LIBRE (sin semaforo), 1 = SEGUIMIENTO (semaforo visto, vigilando),
%                  2 = DETENIDO (el sistema frena por rojo), 3 = SALIDA (ignora este semaforo)
%   d_sem          distancia estimada al semaforo [m] (-1 si no hay)
%   color          color confirmado: -1 ninguno, 0 amarillo, 2 rojo, 5 verde
%
% Idea: el semaforo esta del otro lado del cruce, asi que la "linea de alto"
% es cuando el semaforo queda a D_LINEA metros. Con rojo, si el conductor
% sigue acelerando y ya no le alcanza la distancia para frenar antes de la
% linea, el sistema corta el throttle y lo mantiene detenido hasta el verde.

% ===================== PARAMETROS (ajustar aqui) =====================
DT        = 1/30;    % paso del modelo [s]
K_VEL     = (1/(720*4)) * ((13*19)/(70*37)) * 2*pi * 0.033;  % cuentas/s -> m/s

% --- como reconocer el semaforo en la matriz ---
ID_AMARILLO = 0;
ID_ROJO     = 2;
ID_VERDE    = 7;
CONF_MIN  = 0.85;    % confianza minima
N_CONF    = 3;       % detecciones acumuladas para confirmar que hay semaforo
N_COLOR   = 2;       % frames seguidos con el mismo color para aceptarlo
AMARILLO_FRENA = false;   % true: el amarillo se trata igual que el rojo

% --- medicion de distancia ---
D_SENS_LO = 0.15;    % distancias validas del sensor (descarta -1, 0 y 99)
D_SENS_HI = 4.0;
K_GEOM    = 0;       % distancia[m] * ancho de caja[px]. 0 = no usar (ver notas)
W_MIN     = 6;       % ancho minimo de caja para usar la geometrica [px]
TOL_GEOM  = 0.30;    % la profundidad se acepta si difiere < 30 % de la geometrica

% --- seguimiento ---
TOL_SEG   = 0.30;    % una lectura se acepta si difiere menos de esto de la estimacion [m]
N_CERCA   = 3;       % lecturas seguidas MAS CERCANAS que la estimacion para resincronizar
N_LEJOS   = 15;      % lecturas seguidas MAS LEJANAS para resincronizar (suelen ser el fondo)
N_OLVIDO  = 60;      % frames sin ver el semaforo para olvidarlo (2 s)

% --- linea de alto ---
D_LINEA   = 2.3;     % distancia al semaforo cuando el coche esta en la orilla del cruce [m]
TOL_PASO  = 0.30;    % si ya paso la linea mas de esto, NO se frena (ya esta dentro del cruce) [m]

% --- "prediccion" de la violacion ---
T_REACC   = 0.15;    % retraso total del sistema [s]
A_FRENO   = 2.0;     % desaceleracion del QCar al cortar el throttle [m/s^2]
MARGEN    = 0.05;    % margen extra [m]
THR_MIN   = 0.01;    % arriba de esto el conductor esta acelerando

% --- mientras esta detenido por rojo ---
N_VERDE   = 3;       % frames seguidos en verde para soltar el coche
T_MAX     = 30;      % tiempo maximo detenido; despues se regresa el mando [s]
T_SIN_VER = 3;       % si deja de ver el semaforo este tiempo, se regresa el mando [s]

% --- rearmado ---
N_PERD    = 10;      % frames seguidos sin ver el semaforo para rearmar desde SALIDA
% =====================================================================

LIBRE = 0; SEGUIM = 1; DETENIDO = 2; SALIDA = 3;
SIN_COLOR = -1;

persistent est d_est col col_cand n_col n_conf n_perd n_cerca n_lejos n_verde t_det t_sinver
if isempty(est)
    est = LIBRE; d_est = 0; col = SIN_COLOR; col_cand = SIN_COLOR; n_col = 0;
    n_conf = 0; n_perd = 0; n_cerca = 0; n_lejos = 0; n_verde = 0;
    t_det = 0; t_sinver = 0;
end

thr = double(throttle(1));
v   = abs(K_VEL * double(vel(1)));       % velocidad del coche [m/s]

% ---------- 1. Buscar el semaforo en la matriz (el de mayor confianza) ----------
hay_sem = false;
id_visto = SIN_COLOR;
d_prof  = -1;
w_caja  = 0;
mejor   = 0;
for i = 1:size(det, 2)
    id   = double(det(1, i));
    conf = double(det(2, i));
    if (id == ID_ROJO || id == ID_AMARILLO || id == ID_VERDE) && conf > CONF_MIN
        if conf > mejor
            mejor    = conf;
            hay_sem  = true;
            id_visto = id;
            d_prof   = double(det(7, i));
            w_caja   = double(det(5, i)) - double(det(3, i));
        end
    end
end

% ---------- 2. Color confirmado (N_COLOR frames seguidos iguales) ----------
if hay_sem
    if id_visto == col_cand
        n_col = n_col + 1;
    else
        col_cand = id_visto; n_col = 1;
    end
    if n_col >= N_COLOR
        col = col_cand;
    end
end

% ---------- 3. Distancia medida ----------
prof_ok = hay_sem && d_prof >= D_SENS_LO && d_prof <= D_SENS_HI;
geom_ok = hay_sem && K_GEOM > 0 && w_caja >= W_MIN;
d_med   = -1;
med_ok  = false;
if prof_ok && geom_ok
    d_geom = K_GEOM / w_caja;
    med_ok = true;
    if abs(d_prof - d_geom) <= TOL_GEOM * d_geom
        d_med = d_prof;
    else
        d_med = d_geom;
    end
elseif geom_ok
    med_ok = true; d_med = K_GEOM / w_caja;
elseif prof_ok
    med_ok = true; d_med = d_prof;
end

% ---------- 4. Seguimiento de la distancia (en todos los estados menos LIBRE) ----------
if est ~= LIBRE
    d_est = d_est - v * DT;
    if med_ok
        err = d_med - d_est;
        if abs(err) <= TOL_SEG
            d_est = d_est + 0.5 * err;
            n_cerca = 0; n_lejos = 0;
        elseif err < 0
            n_cerca = n_cerca + 1; n_lejos = 0;
            if n_cerca >= N_CERCA
                d_est = d_med; n_cerca = 0;
            end
        else
            n_lejos = n_lejos + 1; n_cerca = 0;
            if n_lejos >= N_LEJOS
                d_est = d_med; n_lejos = 0;
            end
        end
    end
    if hay_sem
        n_perd = 0;
    else
        n_perd = n_perd + 1;
    end
end

% ---------- 5. Salidas por defecto: el conductor manda ----------
throttle_adas = thr;
luz_paro      = 0;

% Hay que detenerse con este color?
alto = (col == ID_ROJO) || (AMARILLO_FRENA && col == ID_AMARILLO);

% ---------- 6. Maquina de estados ----------
switch est

    case LIBRE
        if hay_sem
            n_conf = n_conf + 1;
        elseif n_conf > 0
            n_conf = n_conf - 1;
        end
        if n_conf == 0
            col = SIN_COLOR; col_cand = SIN_COLOR; n_col = 0;
        end
        if n_conf >= N_CONF && med_ok && col ~= SIN_COLOR
            est = SEGUIM; d_est = d_med;
            n_conf = 0; n_perd = 0; n_cerca = 0; n_lejos = 0;
        end

    case SEGUIM
        d_freno = v * T_REACC + (v * v) / (2 * A_FRENO) + MARGEN;
        d_resta = d_est - D_LINEA;         % lo que falta para la linea de alto

        if alto && thr > THR_MIN && d_resta <= d_freno && d_resta >= -TOL_PASO
            % Rojo, sigue acelerando y ya no le alcanza para frenar: se lo va a pasar
            est = DETENIDO; t_det = 0; t_sinver = 0; n_verde = 0;
            throttle_adas = 0; luz_paro = 1;
        elseif n_perd >= N_OLVIDO
            est = LIBRE; n_conf = 0; col = SIN_COLOR; col_cand = SIN_COLOR; n_col = 0;
        end

    case DETENIDO
        % El sistema mantiene el coche detenido hasta ver el verde
        throttle_adas = 0;
        luz_paro      = 1;
        t_det = t_det + DT;

        if hay_sem
            t_sinver = 0;
            if id_visto == ID_VERDE
                n_verde = n_verde + 1;
            else
                n_verde = 0;
            end
        else
            t_sinver = t_sinver + DT;
        end

        if n_verde >= N_VERDE
            est = SEGUIM;                  % verde: se regresa el mando y se sigue vigilando
            throttle_adas = thr; luz_paro = 0;
        elseif t_det >= T_MAX || t_sinver >= T_SIN_VER
            est = SALIDA;                  % seguridad: no dejar el coche bloqueado
            throttle_adas = thr; luz_paro = 0;
        end

    otherwise   % SALIDA
        % Ignorar este semaforo hasta dejar de verlo
        if n_perd >= N_PERD
            est = LIBRE; n_conf = 0; col = SIN_COLOR; col_cand = SIN_COLOR; n_col = 0;
        end
end

estado = est;
color  = col;
if est == LIBRE
    d_sem = -1;
else
    d_sem = d_est;
end
end