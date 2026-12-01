function [yaw_rad, yaw_deg] = estimar_yaw(wz, Ts, reset)
%#codegen
%
% Estimacion de orientacion mediante giroscopio
%
% wz: velocidad angular [rad/s]
% Ts: tiempo de muestreo [s]
% reset: reiniciar estimacion
%
% Referencia inicial:
% QCar comienza con heading pi/2 rad

persistent yaw

if isempty(yaw)
    yaw = 0;
end

% Signo del giro
SIGNO_GIRO = 1.0;

% Reinicio
if reset
    yaw = 0;

elseif Ts > 0
    % Integracion de velocidad angular
    yaw = yaw + SIGNO_GIRO * double(wz) * double(Ts);
end

% Normalizacion entre -pi y pi
yaw_rad = atan2(sin(yaw), cos(yaw));

% Conversion a grados entre 0 y 360
yaw_deg = mod(yaw_rad * 180/pi, 360);

end
