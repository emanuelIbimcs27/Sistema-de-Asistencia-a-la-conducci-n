function [out, dbg] = addDepth(detections, depth, Kc, Kd)
%#codegen
% PLAN B: SIN Image Align. Mapea la caja RGB a la imagen de profundidad
% usando los intrinsecos de cada camara.
%
% detections: [6 x 10] single -> (id, conf, x1, y1, x2, y2)
%             pixeles del frame RGB 640x480, base 0 (OpenCV)
% depth:      [480 x 640] single, metros, profundidad CRUDA
%             (From [depth_frame], NO la salida del Image Align)
% Kc:         intrinsecos RGB   (From [intrin_rgb])   3x3
% Kd:         intrinsecos depth (From [intrin_depth]) 3x3
% out:        [7 x 10] single -> fila 7 = distancia [m]
%             0.15..MAX_RANGE = distancia medida [m]
%             FAR     (99) = objeto fuera de rango (mas lejos que MAX_RANGE)
%             NO_DATA (-1) = no se pudo medir
%             0            = columna sin deteccion
% dbg:        [8 x 10] single
%             1-4: c1 c2 r1 r2 (ROI ya convertida a pixeles de DEPTH)
%             5:   n pixeles validos
%             6-8: percentil 10, 50 y 90 de la ROI [m]

out = zeros(7, 10, 'single');
dbg = zeros(8, 10, 'single');

% --- PARAMETROS ---
NO_DATA   = single(-1);
FAR       = single(99);   % "muy lejos / fuera de rango"
MIN_DIST  = single(0.15);
MAX_RANGE = single(4);    % rango confiable D435 (ideal 0.3-3 m)
MAX_DIST  = single(10);   % lo que la camara puede llegar a reportar
FAR_FRAC  = 0.5;          % si >50% de los pixeles con dato estan lejos -> FAR
SHRINK_X  = 0.25;
TOP_CUT   = 0.30;
BOT_CUT   = 0.20;
BIN       = single(0.05);
NBINS     = 200;
MIN_VALID = 15;
MAX_SAMP  = 4096;

% Ajuste fino manual (pixeles de depth). Empezar en 0; si la ROI queda
% corrida de forma constante, corregir aqui. La separacion fisica entre
% sensores (~1.5 cm) da unos 5-10 px de corrimiento horizontal a <1 m.
DU = 0;
DV = 0;

CONE_ID    = 1;
K_GEOM     = 98.5;
MIN_W_GEOM = 6;

% --- intrinsecos (acepta K o K transpuesta) ---
[fxc, fyc, cxc, cyc] = leerK(Kc);
[fxd, fyd, cxd, cyd] = leerK(Kd);
sx = fxd / fxc;
sy = fyd / fyc;

[H, W] = size(depth);
buf    = zeros(1, MAX_SAMP, 'single');
counts = zeros(1, NBINS);

for i = 1:10

    if detections(2, i) <= 0
        continue;
    end

    % OpenCV base 0 (sin +1 aqui: los intrinsecos tambien son base 0)
    x1r = double(detections(3, i));
    y1r = double(detections(4, i));
    x2r = double(detections(5, i));
    y2r = double(detections(6, i));

    w = x2r - x1r;
    h = y2r - y1r;

    dist = NO_DATA;

    if w >= 1 && h >= 1

        % 1. ROI en pixeles RGB
        u1 = x1r + SHRINK_X * w;   u2 = x2r - SHRINK_X * w;
        v1 = y1r + TOP_CUT  * h;   v2 = y2r - BOT_CUT  * h;

        % 2. RGB -> depth (mismo rayo, otra camara) y a base 1
        c1 = min(max(round(cxd + (u1 - cxc) * sx + DU) + 1, 1), W);
        c2 = min(max(round(cxd + (u2 - cxc) * sx + DU) + 1, 1), W);
        r1 = min(max(round(cyd + (v1 - cyc) * sy + DV) + 1, 1), H);
        r2 = min(max(round(cyd + (v2 - cyc) * sy + DV) + 1, 1), H);

        area = (c2 - c1 + 1) * (r2 - r1 + 1);
        step = max(1, ceil(sqrt(area / MAX_SAMP)));

        % 3. pixeles validos + histograma
        buf(:)    = single(Inf);
        counts(:) = 0;
        n = 0;
        nfar = 0;   % pixeles con dato pero mas alla de MAX_RANGE
        for r = r1:step:r2
            for c = c1:step:c2
                d = depth(r, c);
                if d > MAX_RANGE && d <= MAX_DIST
                    nfar = nfar + 1;
                elseif d >= MIN_DIST && d <= MAX_RANGE && n < MAX_SAMP
                    n = n + 1;
                    buf(n) = d;
                    b = min(NBINS, floor((d - MIN_DIST) / BIN) + 1);
                    counts(b) = counts(b) + 1;
                end
            end
        end

        if nfar >= MIN_VALID && nfar > FAR_FRAC * (n + nfar)
            % 4a. la mayoria de la ROI esta mas lejos que el rango confiable
            dist = FAR;

        elseif n >= MIN_VALID
            % 4. grupo de profundidad dominante (moda suavizada)
            best = 1; bestc = -1;
            for b = 1:NBINS
                s = counts(b);
                if b > 1,     s = s + counts(b - 1); end
                if b < NBINS, s = s + counts(b + 1); end
                if s > bestc
                    bestc = s; best = b;
                end
            end
            lo = MIN_DIST + single(best - 2) * BIN;
            hi = MIN_DIST + single(best + 1) * BIN;

            acc = single(0); m = 0;
            for k = 1:n
                if buf(k) >= lo && buf(k) < hi
                    acc = acc + buf(k); m = m + 1;
                end
            end
            if m > 0
                dist = acc / single(m);
            end

            v = sort(buf);
            dbg(6, i) = v(max(1, ceil(0.10 * n)));
            dbg(7, i) = v(max(1, ceil(0.50 * n)));
            dbg(8, i) = v(max(1, ceil(0.90 * n)));

        elseif detections(1, i) == CONE_ID && w >= MIN_W_GEOM
            % 5. sensor sin dato: respaldo geometrico (solo conos)
            dist = single(K_GEOM / w);
            if dist > MAX_RANGE
                dist = FAR;
            end
        end

        dbg(1:4, i) = single([c1; c2; r1; r2]);
        dbg(5, i)   = single(n);
    end

    out(1:6, i) = detections(:, i);
    out(7, i)   = dist;
end
end


function [fx, fy, cx, cy] = leerK(K)
% Acepta [fx 0 cx; 0 fy cy; 0 0 1] o su transpuesta
K  = double(K);
fx = K(1, 1);
fy = K(2, 2);
if abs(K(1, 3)) > 1
    cx = K(1, 3);  cy = K(2, 3);
else
    cx = K(3, 1);  cy = K(3, 2);
end
end