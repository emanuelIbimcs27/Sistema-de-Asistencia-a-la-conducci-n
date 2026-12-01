
function [gyro_cal, mag_cal] = corregir_imu(gyro, mag, gyro_bias, mag_off, mag_esc)
%#codegen
%
% CALIBRACION IMU QCAR 1
%
% gyro      = [wx wy wz]
% mag       = [mx my mz]
% gyro_bias = [bx by bz]
% mag_off   = [offset_x offset_y]
% mag_esc   = [escala_x escala_y]
%
% SALIDAS:
% gyro_cal = [wx_cal wy_cal wz_cal]
% mag_cal  = [mx_cal my_cal mz_original]

% ==========================================
% 1. VECTORES COLUMNA
% ==========================================

g = gyro(:);
m = mag(:);

b = gyro_bias(:);
off = mag_off(:);
esc = mag_esc(:);

% ==========================================
% 2. CORREGIR GIROSCOPIO
% ==========================================

gyro_cal = zeros(3,1);

gyro_cal(1) = g(1) - b(1);
gyro_cal(2) = g(2) - b(2);
gyro_cal(3) = g(3) - b(3);

% ==========================================
% 3. CORREGIR MAGNETOMETRO
% ==========================================

mag_cal = zeros(3,1);

% Eje X
mag_cal(1) = (m(1) - off(1)) * esc(1);

% Eje Y
mag_cal(2) = (m(2) - off(2)) * esc(2);

% Eje Z sin calibracion
mag_cal(3) = m(3);

end
