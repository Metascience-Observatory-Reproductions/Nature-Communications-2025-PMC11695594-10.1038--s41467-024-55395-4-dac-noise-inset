% Regenerate the blue dots of the Fig. 2f inset in PMC11695594 (Nature Communications 2025,
% doi:10.1038/s41467-024-55395-4) and compare them with the page coordinates stored in the article
% PDF (dac_inset_points.csv). Runs in MATLAB and in GNU Octave.
%
% MATLAB's default generator (a fresh session, or rng('default')) is the Mersenne Twister seeded
% with 5489. Octave has no rng('default'), so the same Mersenne Twister state is loaded from
% mt19937_seed5489_state.txt (624 state words plus the position word, as Octave expects); the first
% two draws are then 0.8147 and 0.9058, MATLAB's well-known first values.

if exist('OCTAVE_VERSION', 'builtin')
  rand('state', load('mt19937_seed5489_state.txt'));
else
  rng('default');
end
first = rand(1, 2);                     % check: 0.8147 0.9058 (counted among the 12149 earlier draws)
rand(12147, 1);                         % the rest of the 12149 earlier draws, discarded
u = rand(101, 1);                       % the 101 blue dots

% axis of the inset, read from the figure: 0.22 V (bottom tick) to 0.25 V (top tick); the ticks'
% centres sit at these PDF page y coordinates (points)
Y0 = 462.654997558;  H = 37.001;  V0 = 0.22;  VSPAN = 0.03;
level = [0.2258838*ones(51, 1); 0.2390406*ones(50, 1)];   % V, dots 1-51 and 52-101
v = level + 0.005*u;                    % |V_out,DAC| in volts
y = Y0 + (v - V0)/VSPAN*H;              % page y coordinate (points), before the PDF's rounding

fid = fopen('dac_inset_points.csv');
fgetl(fid);                             % header
pub = zeros(101, 1);  n = 0;
while true
  ln = fgetl(fid);
  if ~ischar(ln), break; end
  f = strsplit(ln, ',');
  if strcmp(f{1}, 'blue')
    n = n + 1;  pub(n) = str2double(f{4});
  end
end
fclose(fid);
ok = floor(y*1000 + 0.5) == round(pub*1000);    % round to 3 decimals
fprintf('first draws: %.4f %.4f\n', first);
fprintf('blue dots 1-51  : %d of 51\n', nnz(ok(1:51)));
fprintf('blue dots 52-101: %d of 50\n', nnz(ok(52:101)));
fprintf('%d of %d published coordinates reproduced at their stored precision (3 decimals).\n', nnz(ok), numel(ok));
