function pkt = vo_pack(rgbJ, depJ, t, nuevo, reset, rango, origen, Kc, Kd, ext)
%#codegen
% EMPAQUETA RGB + PROFUNDIDAD PARA EL SERVIDOR DE VO (servidor_vo_qcar.py)
%
% rgbJ    JPEG del RGB          (salida del Image Compress, tamano variable)
% depJ    JPEG de la profundidad (salida del Image Compress, tamano variable)
% t       From [time_simulation]  [s]
% nuevo   From [new_rgb]          1 si el frame es nuevo
% reset   1 = reiniciar la pose (flanco de subida)
% rango   [DMIN DMAX] que sale de vo_depth_u8
% origen  [x0; y0; theta0] pose donde arranca la VO (m, m, rad)
% Kc      From [intrin_rgb]   3x3
% Kd      From [intrin_depth] 3x3
% ext     From [ext]          4x4 depth -> RGB
%
% pkt     uint8 tamano variable (max 410000):
%         'VOQ1' | uint32 n_rgb | uint32 n_dep | 42 double | rgbJ | depJ
%
% IMPORTANTE: en el Symbol pane / Property Inspector marca "Variable size"
% en rgbJ, depJ y pkt (pkt con Size = [410000 1]).

coder.varsize('pkt', [410000 1], [1 0]);

meta = zeros(42, 1);
meta(1) = double(t(1));
meta(2) = double(nuevo(1));
meta(3) = double(reset(1));
meta(4) = double(rango(1));
meta(5) = double(rango(2));
meta(6) = double(origen(1));
meta(7) = double(origen(2));
meta(8) = double(origen(3));
kc = double(Kc);  meta(9:17)  = kc(1:9);
kd = double(Kd);  meta(18:26) = kd(1:9);
ex = double(ext); meta(27:42) = ex(1:16);

nr = uint32(numel(rgbJ));
nd = uint32(numel(depJ));

hdr = [uint8('VOQ1'), typecast(nr, 'uint8'), typecast(nd, 'uint8'), ...
       typecast(meta', 'uint8')];

pkt = [hdr(:); uint8(rgbJ(:)); uint8(depJ(:))];
end
