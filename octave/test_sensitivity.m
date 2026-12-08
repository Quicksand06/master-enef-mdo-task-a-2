clear;
clc;

% Nominalwerte der 13 Parameter
x = [6.55, 1.79, 9.02, ...
     1.56e-7, 1.56e-7, 2.00e-9, ...
     1.32e-4, 1.81e-4, 1.64e-5, ...
     1.56e-7, 1.56e-7, 1.56e-7, ...
     2.53e-4];

% Nominalergebnis
R_nominal = reliability_model(x);

% Variation um +/- 5 Prozent und +/- 10 Prozent
variation = [0.05, 0.10];

for v = 1:length(variation)

    delta = variation(v);

  R_min = R_nominal;
  R_max = R_nominal;

    % Jeden Parameter einzeln variieren
    for i = 1:13

        x_low = x;
        x_high = x;

        x_low(i) = x(i) * (1-delta);
        x_high(i) = x(i) * (1+delta);

        R_low = reliability_model(x_low);
        R_high = reliability_model(x_high);

        R_min = min(R_min, min(R_low, R_high));
        R_max = max(R_max, max(R_low, R_high));

    end

    fprintf('\nVariation +/- %.0f Prozent\n', delta*100);
    disp('Nominalwerte R(5), R(9), R(10):');
    disp(R_nominal);

    disp('Kleinste Werte:');
    disp(R_min);

    disp('Groesste Werte:');
    disp(R_max);

end
