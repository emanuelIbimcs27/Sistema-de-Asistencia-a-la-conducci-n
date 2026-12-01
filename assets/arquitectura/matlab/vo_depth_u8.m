function [img, rango] = vo_depth_u8(depth)
%#codegen
% PROFUNDIDAD -> IMAGEN DE 8 BITS (para mandarla en JPEG al servidor de VO)
%
% depth: [480 x 640] single, metros, profundidad CRUDA (From [depth_frame])
% img:   [480 x 640 x 3] uint8, gris replicado en 3 canales (mismo formato
%        que rgb_frame, para que el Image Compress lo acepte igual)
%        0       = sin dato / fuera de rango
%        1..255  = DMIN..DMAX lineal  (paso = 4.0/254 = 1.6 cm)
% rango: [DMIN DMAX], viaja en el paquete para que Python decodifique igual

DMIN = single(0.2);
DMAX = single(4.2);

d = single(depth);
q = 1 + 254 * (d - DMIN) / (DMAX - DMIN);
q(~(d >= DMIN & d <= DMAX)) = 0;      % NaN, 0 y fuera de rango -> 0
g = uint8(round(q));

img = zeros(size(g, 1), size(g, 2), 3, 'uint8');
img(:, :, 1) = g;
img(:, :, 2) = g;
img(:, :, 3) = g;

rango = double([DMIN DMAX]);
end
