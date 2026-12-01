% ============================================================
% INICIALIZACION DE SERVIDORES PYTHON - QCAR1
% ============================================================
% SERVIDOR 1: Deteccion de senalamientos
[~, o1] = system('netstat -ano | findstr LISTENING | findstr :18006');
if isempty(strtrim(o1))
    system('start "QCar ONNX" cmd /k "cd /d C:\Users\user\Downloads && python servidor_qcar_best2_jpeg.py"');
    disp('Iniciando servidor de deteccion de senalamientos...');
else
    disp('Servidor de senalamientos ya esta activo.');
end

% SERVIDOR 2: Asistente de voz (modo de manejo)
% Toma GROQ_API_KEY aunque MATLAB se haya abierto antes del setx
try
    setenv('GROQ_API_KEY', winqueryreg('HKEY_CURRENT_USER', 'Environment', 'GROQ_API_KEY'));
catch
    disp('No se encontro GROQ_API_KEY. Haz setx GROQ_API_KEY "tu_llave" en PowerShell.');
end

[~, o2] = system('netstat -ano | findstr LISTENING | findstr :18131');
if isempty(strtrim(o2))
    system('start "QCar Asistente de voz" cmd /k "cd /d C:\Users\user\Downloads && python asistente_voz_simulink2.py"');
    disp('Iniciando asistente de voz...');
    pause(3);   % tiempo para que abra los puertos antes de conectar
else
    disp('Asistente de voz ya esta activo.');
end

% SERVIDOR 3: Odometria visual (RGB + profundidad -> x, y, theta)
%Puertos 18010 (frames) y 18011 (pose)
%[~, o3] = system('netstat -ano | findstr LISTENING | findstr :18010');
%if isempty(strtrim(o3))
    %system('start "QCar Odometria visual" cmd /k "cd /d C:\Users\user\Downloads && python servidor_vo_qcar.py"');
    %disp('Iniciando servidor de odometria visual...');
    %pause(3);   % tiempo para que abra los puertos antes de conectar
%else
    %disp('Servidor de odometria visual ya esta activo.');
%end



% SERVIDOR 3: Odometria LiDAR (escucha 18020 escaneos y 18021 ICP->EKF)
[~, o3] = system('netstat -ano | findstr LISTENING | findstr ":18020 "');
if isempty(strtrim(o3))
    system('start "QCar Odometria LiDAR" cmd /k "cd /d C:\Users\user\Downloads && python lidar_odometry.py"');
    disp('Iniciando odometria LiDAR...');
    pause(3);
else
    disp('Odometria LiDAR ya esta activa.');
end

% SERVIDOR 4: Comparador de odometrias (escucha 18004, 18000, 18003, 18005)
[~, o4] = system('netstat -ano | findstr LISTENING | findstr ":18004 "');
if isempty(strtrim(o4))
    system('start "QCar Comparador" cmd /k "cd /d C:\Users\user\Downloads && python comparar_odometrias.py"');
    disp('Iniciando comparador de odometrias...');
    pause(3);
else
    disp('Comparador ya esta activo.');
end

% ============================================================
% SERVIDOR 5: Alertas de voz ADAS (6 estados)
% Puerto TCP 18120
% ============================================================

[~, o5] = system('netstat -ano | findstr LISTENING | findstr ":18120 "');

if isempty(strtrim(o5))

    system('start "QCar Alertas ADAS" cmd /k "cd /d C:\Users\user\Downloads && python -u alertas_qcar_tcp.py"');

    disp('Iniciando servidor de alertas ADAS...');

    pause(3);

else

    disp('Servidor de alertas ADAS ya esta activo.');

end