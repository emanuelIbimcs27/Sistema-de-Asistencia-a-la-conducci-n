function [flag_sem, prob, color, dist_sem] = ADAS_RNA_semaforos(det_in, vel_in, thr_in)
%#codegen
% Las entradas pueden llegar como single: se pasan a double para que todo el calculo sea double
det = double(det_in);  vel = double(vel_in);  thr_pedal = double(thr_in);
% =========================================================================
%  ADAS - Prediccion de infracciones en SEMAFOROS con red neuronal multicapa
%  Notebook: Prediccion_infracciones_semaforos_v1.ipynb
%
%  ENTRADAS
%    det       : matriz de deteccion 7x10  [id; conf; x1; y1; x2; y2; d]
%    vel       : velocidad (misma senal y unidades que la columna vel del CSV)
%    thr_pedal : throttle DEL PEDAL (antes de cualquier ADAS). Alimenta a la red.
%
%  SALIDAS (igual que la red de senalamientos: solo predice, NO toca el throttle)
%    flag_sem  : 1 = la red predice que se va a pasar el semaforo.
%                Se queda en 1 hasta que el semaforo se pone verde o se pierde de vista 1.5 s.
%    prob      : probabilidad de infraccion que da la red (0 a 1)
%    color     : -1 sin semaforo | 0 amarillo | 2 rojo | 7 verde
%    dist_sem  : distancia usada por la red (-1 si no hay dato)
%
%  flag_sem y color van a adas_throttle_rna, que es la que modifica el throttle y la luz.
%
%  El bloque debe correr cada 1/30 s (igual que la grabacion de los CSV).
%  modelo_semaforos.mat debe estar en la misma carpeta que el .slx.
% =========================================================================

% ---- Parametros: deben coincidir con la celda de CONFIGURACION del notebook
CONF_MIN = 0.5;    % confianza minima del detector
HOLD     = 15;     % frames que se sostiene la ultima distancia valida
GAP      = 45;     % > 1.5 s sin ver semaforo = pasada nueva
NREF     = 60;     % 2 s antes de ver el semaforo = referencia de manejo
NCONSEC  = 15;     % frames seguidos con p > 0.5 para intervenir (0.5 s)
DIST_CRUCE = 2.2;  % distancia al semaforo en la linea de cruce (medida: 2.2 a 2.45 m). Menos = ya esta cruzando
FS       = 30;

% ---- Pesos de la red (se leen al compilar)
M  = coder.load('modelo_semaforos.mat', 'W1','b1','W2','b2','W3','b3','mu','sigma');
W1 = double(M.W1);  b1 = double(M.b1(:)');
W2 = double(M.W2);  b2 = double(M.b2(:)');
W3 = double(M.W3);  b3 = double(M.b3);
MU = double(M.mu(:)');  SG = double(M.sigma(:)');

% ---- Memoria entre pasos
persistent bufV bufT k ultDist edad desde kIni vRef tRef colPrev kCambio cnt est
if isempty(k)
    bufV = zeros(1, 61);  bufT = zeros(1, 61);
    k = 0;  ultDist = -1;  edad = 999;  desde = 999;
    kIni = 0;  vRef = 0;  tRef = 0;
    colPrev = -1;  kCambio = 0;  cnt = 0;  est = 0;
end
k = k + 1;

% ---- 1) Historial de velocidad y pedal (buffers de 61 muestras, la 61 es la actual)
bufV = [bufV(2:61) vel];
bufT = [bufT(2:61) thr_pedal];
m15     = min(k, 15);
thr_m05 = mean(bufT(61-m15+1:61));          % pedal promedio del ultimo 0.5 s
if k > 30
    dthr_1s = thr_pedal - bufT(31);
    dvel_1s = vel - bufV(31);
else
    dthr_1s = 0;  dvel_1s = 0;
end
if k > 15
    dvel_05 = vel - bufV(46);
else
    dvel_05 = 0;
end

% ---- 2) Semaforo del frame: primer objeto con clase 0/2/7 y conf >= CONF_MIN
c = -1;  dRaw = -1;  ancho = 0;  alto = 0;
for j = 1:10
    cl = det(1, j);
    if det(2, j) >= CONF_MIN && (cl == 0 || cl == 2 || cl == 7)
        c = cl;
        dRaw  = det(7, j);
        ancho = det(5, j) - det(3, j);
        alto  = det(6, j) - det(4, j);
        break;
    end
end
visto = (c >= 0);

% ---- 3) Distancia sostenida (si llega -1 o 99, usa la ultima valida hasta HOLD frames)
if visto && dRaw >= 0 && dRaw <= 50
    ultDist = dRaw;  edad = 0;  dist = dRaw;
else
    edad = edad + 1;
    if visto && edad <= HOLD
        dist = ultDist;
    else
        dist = -1;
    end
end

% ---- 4) Inicio / fin de pasada
if visto
    if desde > GAP                       % pasada nueva
        nPrev = min(k - 1, NREF);        % 2 s ANTERIORES al primer frame visto
        if nPrev > 0
            vRef = mean(bufV(61-nPrev:60));
            tRef = mean(bufT(61-nPrev:60));
        else
            vRef = vel;  tRef = thr_pedal;
        end
        kIni = k;  kCambio = k;  colPrev = c;  cnt = 0;  est = 1;
    end
    desde = 0;
    if c ~= colPrev                      % cambio de color
        kCambio = k;  colPrev = c;
    end
else
    desde = desde + 1;
end

% ---- 5) Red neuronal (solo con semaforo visible)
p = 0;
if visto
    t_visto = (k - kIni) / FS;
    t_color = (k - kCambio) / FS;
    % MISMO ORDEN que VARS_FINAL (B_relativas) en el notebook
    x = [double(c == 2), double(c == 0), double(c == 7), dist, ancho, alto, ...
         dthr_1s, dvel_05, dvel_1s, t_visto, t_color, ...
         vel - vRef, thr_m05 - tRef];
    z  = (x - MU) ./ SG;
    h1 = max(0, z  * W1 + b1);
    h2 = max(0, h1 * W2 + b2);
    p  = 1 / (1 + exp(-(h2 * W3 + b3)));
    if c == 7                            % en verde no se interviene
        p = 0;
    end
    if p > 0.5
        cnt = cnt + 1;
    else
        cnt = 0;
    end
end

% ---- 6) Flag por pasada: 0 sin semaforo | 1 vigilando | 2 infraccion predicha | 3 ya se puso verde
%                         4 ya paso la linea de cruce (no se interviene en esta pasada)
if desde > GAP                           % no hay semaforo (o la pasada termino)
    est = 0;  cnt = 0;
elseif est == 1 && dist >= 0 && dist < DIST_CRUCE   % ya esta dentro de la interseccion
    est = 4;
elseif est == 1 && cnt >= NCONSEC        % la red predice infraccion
    est = 2;
elseif est == 2 && visto && c == 7       % se puso verde: el flag baja
    est = 3;
end

% ---- 7) Salidas
flag_sem = double(est == 2);
prob     = p;
color    = c;
dist_sem = dist;
end