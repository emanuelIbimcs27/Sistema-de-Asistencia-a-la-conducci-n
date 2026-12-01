function [steering_adas, estado, e_lat, e_psi, peso] = adas_carril(steer_drv, pose, nuevo, vel, marcha, mapa)
%#codegen
% ASISTENCIA DE CARRIL (no invadir el carril contrario ni salirse) - QCar1
%
% Entradas:
%   steer_drv  From [steering]   steering del conductor [rad] (+ = izquierda)
%   pose       [x; y; theta]     pose actual del coche en el marco de VICON
%                                (theta: 0 hacia +Y, positivo a la izquierda)
%   nuevo      1 cuando llego una pose nueva (salida "new" del Stream Client)
%   vel        From [Vel]        velocidad del motor en cuentas/s
%   marcha     From [marcha]     1 = drive, -1 = reversa, 0 = neutral
%   mapa       Constant MAPA_QCAR  [N x 5]: x, y, theta, kappa, d_cruce de cada nodo
%                                (lo crea cargar_mapa_qcar.m)
%
% Salidas:
%   steering_adas  steering que va al QCar (igual al del conductor si no hay intervencion)
%   estado         0 = LIBRE       (dentro del carril, manda el conductor)
%                  1 = CORRIGIENDO (cerca de la orilla, el sistema ayuda)
%                  2 = INVASION    (una llanta ya piso la linea; corrige al maximo.
%                                   Dentro de una interseccion el limite es mas amplio)
%                  3 = SIN_REF     (pose vieja o coche fuera del mapa; no interviene)
%                  4 = INHIBIDO    (reversa o neutral; no interviene)
%   e_lat          error lateral del frente del coche respecto al centro del carril [m]
%                  (+ = coche a la izquierda)
%   e_psi          error de rumbo respecto al carril [rad]     (+ = coche apuntando a la izquierda)
%   peso           0..1, cuanto manda el sistema (0 = conductor, 1 = sistema)
%
% Idea: se busca el nodo del mapa mas cercano con rumbo parecido al del coche
% (ese es "su" carril). Mientras el coche va centrado no se toca nada. Cuando
% se acerca a la orilla, el steering se mezcla poco a poco con el de un
% seguidor de carril (Stanley + curvatura del mapa) hasta mandar por completo
% cuando la llanta llega a la linea.

% ===================== PARAMETROS (ajustar aqui) =====================
DT        = 1/30;    % paso del modelo [s]
K_VEL     = (1/(720*4)) * ((13*19)/(70*37)) * 2*pi * 0.033;  % cuentas/s -> m/s

% --- geometria ---
ANCHO_CARRIL = 0.36; % [m]
ANCHO_COCHE  = 0.21; % [m]
L_EJES       = 0.256;% distancia entre ejes del QCar [m]
STEER_MAX    = 0.5;  % [rad]
SIGNO_STEER  = 1;    % 1 si steering positivo = izquierda; -1 si es al reves

% --- zona de intervencion ---
E_LIBRE   = 0.03;    % dentro de +-E_LIBRE del centro no se interviene [m]
E_BORDE   = (ANCHO_CARRIL - ANCHO_COCHE) / 2;   % 0.075 m: la llanta toca la linea

% --- intersecciones: ahi no hay lineas y cada quien toma la vuelta distinto,
%     asi que cerca de una bifurcacion/union los limites se abren ---
E_LIBRE_X = 0.10;    % zona libre dentro de la interseccion [m]
E_BORDE_X = 0.20;    % desviacion a la que el sistema manda por completo [m]
D_PLENO   = 0.20;    % a menos de esto de la bifurcacion: tolerancia completa [m]
D_CRUCE   = 0.45;    % de D_PLENO a D_CRUCE la tolerancia se va cerrando;
                     % mas lejos que D_CRUCE aplican los limites normales [m]

% --- seguidor de carril ---
K_LAT     = 1.5;     % ganancia del error lateral (Stanley)
V0        = 0.30;    % suaviza la correccion a baja velocidad [m/s]
K_PSI     = 1.0;     % ganancia del error de rumbo

% --- transiciones ---
W_SUBE    = 6.0;     % rapidez con que el sistema toma el mando [1/s]
W_BAJA    = 3.0;     % rapidez con que lo regresa [1/s]

% --- punto de control ---
L_FRENTE  = 0.15;    % el error se mide en un punto adelante del centro del coche
                     % (aprox. la defensa delantera, que es lo primero que
                     % invade). Tambien compensa el retardo del sistema [m]

% --- busqueda en el mapa ---
D_BUSCA   = 0.30;    % nodos mas lejos que esto no se consideran [m]
RUMBO_MAX = 1.2;     % diferencia maxima de rumbo coche-carril [rad] (~70 deg)
K_INTENC  = 0.10;    % en bifurcaciones, prefiere el ramal hacia donde gira el conductor [m/rad]

% --- validez de la pose ---
T_POSE    = 0.30;    % sin pose nueva por mas de esto -> SIN_REF [s]
% =====================================================================

LIBRE = 0; CORRIGE = 1; INVASION = 2; SIN_REF = 3; INHIBIDO = 4;

persistent w delta t_sin
if isempty(w)
    w = 0; delta = 0; t_sin = 1000;
end

sd = min(max(double(steer_drv(1)), -STEER_MAX), STEER_MAX);
x  = double(pose(1));
y  = double(pose(2));
th = double(pose(3));
v  = abs(K_VEL * double(vel(1)));

e_lat = 0;
e_psi = 0;
e_cen = 0;

% punto de control: el frente del coche (rumbo matematico = theta + pi/2)
xf = x - L_FRENTE * sin(th);
yf = y + L_FRENTE * cos(th);

% ---------- 1. Validez de la pose ----------
t_sin = min(t_sin + DT, 1000);
if double(nuevo(1)) ~= 0
    t_sin = 0;
end
pose_ok = isfinite(x) && isfinite(y) && isfinite(th) && t_sin <= T_POSE;

% ---------- 2. Buscar el carril (nodo mas cercano con rumbo parecido) ----------
hay_carril = false;
kappa      = 0;
d_cruce    = 99;
if pose_ok
    mejor = 1e9;
    N = size(mapa, 1);
    for i = 1:N
        dx = xf - double(mapa(i, 1));
        dy = yf - double(mapa(i, 2));
        d  = sqrt(dx * dx + dy * dy);
        if d > D_BUSCA
            continue;
        end
        thn = double(mapa(i, 3));
        dth = atan2(sin(th - thn), cos(th - thn));
        if abs(dth) > RUMBO_MAX
            continue;
        end
        kn = double(mapa(i, 4));
        costo = d + K_INTENC * abs(atan(L_EJES * kn) - SIGNO_STEER * sd);
        if costo < mejor
            mejor = costo;
            hay_carril = true;
            % rumbo matematico del carril = theta + pi/2
            %   direccion del carril: (-sin(thn), cos(thn))
            %   normal a la izquierda: (-cos(thn), -sin(thn))
            % (en curva, un punto adelante del coche cae por fuera del
            %  arco aunque el coche vaya centrado: se compensa con kappa)
            e_lat = -dx * cos(thn) - dy * sin(thn) + 0.5 * kn * L_FRENTE^2;
            e_psi = dth + kn * L_FRENTE;
            kappa = kn;
            % error lateral del CENTRO del coche respecto al mismo nodo
            d_cruce = double(mapa(i, 5));
            e_cen = -(x - double(mapa(i, 1))) * cos(thn) ...
                    -(y - double(mapa(i, 2))) * sin(thn) - 0.5 * kn * L_FRENTE^2;
        end
    end
end

% ---------- 3. Maquina de estados y peso del sistema ----------
w_obj = 0;
if marcha(1) ~= 1
    est = INHIBIDO;
elseif ~pose_ok || ~hay_carril
    est = SIN_REF;
else
    a = max(abs(e_lat), abs(e_cen));   % cuenta el frente o el centro, lo que este peor

    % limites segun que tan cerca esta de una interseccion (f = 1 dentro, 0 lejos)
    f  = min(max((D_CRUCE - d_cruce) / (D_CRUCE - D_PLENO), 0), 1);
    eL = E_LIBRE + f * (E_LIBRE_X - E_LIBRE);
    eB = E_BORDE + f * (E_BORDE_X - E_BORDE);

    w_obj = min(max((a - eL) / (eB - eL), 0), 1);
    if a > eB
        est = INVASION;
    elseif w_obj > 0 || w > 0.02
        est = CORRIGE;
    else
        est = LIBRE;
    end
end

% ---------- 4. Steering ----------
if est == INHIBIDO || est == SIN_REF
    % Sin referencia confiable: se regresa el mando suavemente
    w     = 0;
    delta = 0.8 * delta;
else
    % el peso sube y baja con rampa para que no haya jalones
    dw = w_obj - w;
    dw = min(max(dw, -W_BAJA * DT), W_SUBE * DT);
    w  = w + dw;

    % steering que mantendria el coche en el centro del carril
    s_carril = atan(L_EJES * kappa) - K_PSI * e_psi - atan(K_LAT * e_lat / (V0 + v));
    s_carril = SIGNO_STEER * min(max(s_carril, -STEER_MAX), STEER_MAX);

    cmd = (1 - w) * sd + w * s_carril;

    % si el conductor ya esta corrigiendo mas fuerte que el sistema, se le deja
    if SIGNO_STEER * e_lat > 0
        cmd = min(cmd, sd);
    else
        cmd = max(cmd, sd);
    end
    if w <= 0
        cmd = sd;
    end
    delta = cmd - sd;
end

steering_adas = min(max(sd + delta, -STEER_MAX), STEER_MAX);
estado = est;
peso   = w;
end