function [steering, throttle, rearLeft, rearRight, frontLeft, frontRight, ...
          brakeLights, reverseInd, headLeft, headRight, marcha] = adaptador_qcar(x, y, botones, t)
% Pega este código dentro de un bloque MATLAB Function en el modelo de IO del QCar.
% Entradas:
%   x, y     ejes del Host Game Controller, normalizados a [-1, 1]
%   botones  bitmask uint32 de QUARC (bit 0 = botón 1) o vector de 0/1
%   t        tiempo, desde un bloque Clock (se usa para el parpadeo)

% ===== Parámetros (ajústalos aquí) =====
STEER_MAX       = 0.5;    % rad
THROTTLE_MAX    = 0.2;    % rango del QCar es ±0.2; empieza con 0.1 si quieres ir con cuidado
INVERTIR_VOL    = true;  % true si el QCar gira al lado contrario
INVERTIR_PED    = true;   % pon false si al acelerar la "y" ya sale positiva
ZONA_MUERTA     = 0.03;
PALANCA_MANTEN  = false;  % igual que en VolanteQCar
UMBRAL_FRENO    = 0.05;
PERIODO_PARPADEO = 0.7;   % s (encendido + apagado)
% Botones
B_APAGAR = 1; B_FAROS = 2; B_IZQ = 5; B_DER = 6;
B_DRIVE = 8; B_REV = 7; B_INTERM = 9;
% =======================================

persistent marchaP lucesP farosP prev
if isempty(marchaP)
    marchaP = 0; lucesP = 0; farosP = false; prev = false(1, 12);
end

% --- Botones a vector lógico ---
b = false(1, 12);
if numel(botones) == 1
    m = uint32(botones);
    for k = 1:12
        b(k) = bitget(m, k) == 1;
    end
else
    n = min(numel(botones), 12);
    for k = 1:n
        b(k) = botones(k) > 0.5;
    end
end
sube = b & ~prev;
prev = b;

% --- Ejes ---
vx = zonaMuerta(x, ZONA_MUERTA);
vy = zonaMuerta(y, ZONA_MUERTA);
if INVERTIR_VOL, vx = -vx; end
if INVERTIR_PED, vy = -vy; end
acel  = max(vy, 0);
freno = max(-vy, 0);

% --- Marcha ---
if PALANCA_MANTEN
    if b(B_DRIVE),   marchaP = 1;
    elseif b(B_REV), marchaP = -1;
    else,            marchaP = 0;
    end
else
    if sube(B_DRIVE),   marchaP = 1;
    elseif sube(B_REV), marchaP = -1;
    end
end

% --- Luces ---
if sube(B_APAGAR)
    lucesP = 0;
elseif sube(B_INTERM)
    lucesP = 3;
elseif sube(B_IZQ)
    lucesP = 1;
elseif sube(B_DER)
    lucesP = 2;
end
if sube(B_FAROS)
    farosP = ~farosP;
end

parpadeo = mod(t, PERIODO_PARPADEO) < PERIODO_PARPADEO/2;
izqOn = (lucesP == 1 || lucesP == 3) && parpadeo;
derOn = (lucesP == 2 || lucesP == 3) && parpadeo;

% --- Salidas al QCar ---
steering = STEER_MAX * vx;
if freno > UMBRAL_FRENO
    throttle = 0;
else
    throttle = THROTTLE_MAX * acel * marchaP;
end

rearLeft    = double(izqOn);
frontLeft   = double(izqOn);
rearRight   = double(derOn);
frontRight  = double(derOn);
brakeLights = double(freno > UMBRAL_FRENO);
reverseInd  = double(marchaP == -1);
headLeft    = double(farosP);
headRight   = double(farosP);
marcha      = marchaP;
end

function v = zonaMuerta(v, zm)
if abs(v) < zm
    v = 0;
else
    v = sign(v) * (abs(v) - zm) / (1 - zm);
end
v = min(max(v, -1), 1);
end
