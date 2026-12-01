function [refrng, refang, reflen] = guardaRef(dist, head, n, nuevo)
persistent r a l listo
if isempty(listo)
    r = zeros(size(dist), 'like', dist);
    a = zeros(size(head), 'like', head);
    l = zeros('like', n);
    listo = false;
end
% captura un solo escaneo, ya con el motor a velocidad
if ~listo && nuevo && n > 300
    r = dist; a = head; l = n; listo = true;
end
refrng = r; refang = a; reflen = l;
