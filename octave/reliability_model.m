function R = reliability_model(x)

    beta = x(1);
    eta  = x(2);
    t0   = x(3);

    lambda_all = x(4:13);

    t = [5, 9, 10];

    % Batterie
    R_B = ones(size(t));
    idx = t > t0;

    R_B(idx) = exp(- ...
        ((t(idx) - t0) ./ eta).^beta);

    % Andere zehn Komponenten
    lambda_sum = sum(lambda_all);
    R_components = exp(-lambda_sum .* t);

    % Gesamtsystem
    R = R_B .* R_components;

end
