## Copyright (C) 2026 scsfv
##
## This program is free software: you can redistribute it and/or modify
## it under the terms of the GNU General Public License as published by
## the Free Software Foundation, either version 3 of the License, or
## (at your option) any later version.
##
## This program is distributed in the hope that it will be useful,
## but WITHOUT ANY WARRANTY; without even the implied warranty of
## MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
## GNU General Public License for more details.
##
## You should have received a copy of the GNU General Public License
## along with this program.  If not, see <https://www.gnu.org/licenses/>.

## -*- texinfo -*-
## @deftypefn {} {@var{retval} =} aufgabe2 (@var{input1}, @var{input2})
##
## @seealso{}
## @end deftypefn

## Author: scsfv <scsfv@SAMI>
## Created: 2026-12-06

clear;
clc;
close all;

% Widerstand
lambda = 1.64e-5;

% Zeit in Jahren
t = 0:0.1:10;
% Zuverlaessigkeitsfunktionen
f = lambda .* exp(-lambda .* t);
F = 1 - exp(-lambda .* t);
R = exp(-lambda .* t);
h = lambda .* ones(size(t));

% Darstellung der vier Funktionen
figure;

subplot(2,2,1);
plot(t,f,'LineWidth',2);
title('Ausfalldichte f(t)');
xlabel('Zeit (Jahre)');
grid on;

subplot(2,2,2);
plot(t,F,'LineWidth',2);
title('Ausfallwahrscheinlichkeit F(t)');
xlabel('Zeit (Jahre)');
grid on;

subplot(2,2,3);
plot(t,R,'LineWidth',2);
title('Uberlebenswahrscheinlichkeit R(t)');
xlabel('Zeit (Jahre)');
grid on;

subplot(2,2,4);
plot(t,h,'LineWidth',2);
title('Ausfallrate h(t)');
xlabel('Zeit (Jahre)');
grid on;


% ==========================================
% Batterie - Weibull-Verteilung
% ==========================================

beta = 6.55;
eta = 1.79;
t0 = 9.02;

% Zuverlaessigkeitsfunktionen der Batterie
R_B = ones(size(t));
f_B = zeros(size(t));
F_B = zeros(size(t));
h_B = zeros(size(t));

idx = t > t0;

R_B(idx) = exp(-((t(idx)-t0)./eta).^beta);
F_B = 1 - R_B;

f_B(idx) = (beta/eta) .* ...
    ((t(idx)-t0)./eta).^(beta-1) .* R_B(idx);

h_B(idx) = (beta/eta) .* ...
    ((t(idx)-t0)./eta).^(beta-1);

% Darstellung der vier Funktionen der Batterie
figure;

subplot(2,2,1);
plot(t,f_B,'LineWidth',2);
title('Ausfalldichte Batterie f_B(t)');
xlabel('Zeit (Jahre)');
grid on;

subplot(2,2,2);
plot(t,F_B,'LineWidth',2);
title('Ausfallwahrscheinlichkeit Batterie F_B(t)');
xlabel('Zeit (Jahre)');
grid on;

subplot(2,2,3);
plot(t,R_B,'LineWidth',2);
title('Uberlebenswahrscheinlichkeit Batterie R_B(t)');
xlabel('Zeit (Jahre)');
grid on;

subplot(2,2,4);
plot(t,h_B,'LineWidth',2);
title('Ausfallrate Batterie h_B(t)');
xlabel('Zeit (Jahre)');
grid on;

% ==========================================
% Gesamtsystem - 11 Komponenten
% ==========================================

lambda_all = [1.56e-7, 1.56e-7, 2.00e-9, 1.32e-4, ...
              1.81e-4, 1.64e-5, 1.56e-7, 1.56e-7, ...
              1.56e-7, 2.53e-4];

% Summe der Ausfallraten
lambda_sum = sum(lambda_all);

% Zuverlaessigkeit der zehn Komponenten
R_components = exp(-lambda_sum .* t);

% Zuverlaessigkeit des Gesamtsystems
R_system = R_B .* R_components;

% Plot der Systemzuverlaessigkeit
figure;
plot(t, R_system, 'LineWidth', 2);
title('Zuverlaessigkeit des Gesamtsystems R_s(t)');
xlabel('Zeit (Jahre)');
ylabel('R_s(t)');
grid on;

% Werte bei 5, 9 und 10 Jahren
t_check = [5, 9, 10];

R_check = interp1(t, R_system, t_check);

disp('Systemzuverlaessigkeit:');
disp([t_check' R_check']);

% Sensitivitaetsanalyse
t_check = [5, 9, 10];

factors = [0.90, 0.95, 1.00, 1.05, 1.10];

R_sensitivity = zeros(length(factors), length(t_check));

for k = 1:length(factors)

    lambda_var = lambda_all * factors(k);
    lambda_sum_var = sum(lambda_var);

    R_components_var = exp(-lambda_sum_var .* t_check);

    R_B_check = ones(size(t_check));
    idx_check = t_check > t0;

    R_B_check(idx_check) = exp(- ...
        ((t_check(idx_check)-t0)./eta).^beta);

    R_sensitivity(k,:) = R_B_check .* R_components_var;

end

disp('Sensitivitaetsanalyse:');
disp('Faktor       R(5)       R(9)       R(10)');
disp([factors' R_sensitivity]);




