function [x, y, theta, nuevo, valido, info] = vo_unpack(rx)
%#codegen
% POSE QUE REGRESA EL SERVIDOR DE VO
%
% rx      [13 x 1] double (Stream Client, puerto 18011)
% x, y    [m]   theta [rad]   (en el marco del "origen" que se mando)
% nuevo   1 solo en el paso en que llego una pose nueva (como new_vicon)
% valido  1 si la pose se midio en ese frame (0 = extrapolada o sin dato)
% info    [10 x 1]: valido, extrapolado, inliers, features, err_px,
%                   seq, proc_ms, var_x, var_y, var_theta

persistent last_seq
if isempty(last_seq)
    last_seq = 0;
end

r = double(rx(:));
x      = r(1);
y      = r(2);
theta  = r(3);
valido = r(4);
seq    = r(9);

nuevo = double(seq ~= last_seq && seq > 0);
last_seq = seq;

info = r(4:13);
end
