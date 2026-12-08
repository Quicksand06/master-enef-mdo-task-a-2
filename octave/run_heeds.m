
% HEEDS interface for reliability_model.m
% Reads input.txt and writes output.txt

names = {'beta', 'eta', 't0', ...
         'lambda_2', 'lambda_3', 'lambda_4', ...
         'lambda_5', 'lambda_6', 'lambda_7', ...
         'lambda_8', 'lambda_9', 'lambda_10', 'lambda_11'};

input_file = fopen('../input.txt', 'r');
if input_file == -1
    error('Cannot open input.txt');
end

data = textscan(input_file, '%s %f', ...
    'Delimiter', '=', 'Whitespace', ' \t');
fclose(input_file);

input_names = strtrim(data{1});
input_values = data{2};

x = zeros(1, 13);

for i = 1:13
    idx = find(strcmp(input_names, names{i}));

    if numel(idx) ~= 1
        error('Missing or duplicate parameter: %s', names{i});
    end

    x(i) = input_values(idx);
end

% Call teammate's reliability model
R = reliability_model(x);

% Write HEEDS responses
output_file = fopen('../output.txt', 'w');
if output_file == -1
    error('Cannot create output.txt');
end

fprintf(output_file, 'R_S_5 = %.12g\n', R(1));
fprintf(output_file, 'R_S_9 = %.12g\n', R(2));
fprintf(output_file, 'R_S_10 = %.12g\n', R(3));

fclose(output_file);
