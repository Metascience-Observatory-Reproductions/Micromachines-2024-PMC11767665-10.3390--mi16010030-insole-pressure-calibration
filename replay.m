% Regenerate the three "±" columns of Table 4 in PMC11767665 (Micromachines 2025, 16(1), 30).
% Runs in MATLAB and in GNU Octave.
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
first = rand(1, 2);                    % check: 0.8147 0.9058 (counted among the 55 earlier draws)
rand(53, 1);                           % the rest of the 55 earlier draws, not used by Table 4
mass_sd     = 0.02 + 0.1*rand(11, 1);  % "Mass (kg)" ± column
force_sd    = 9.81*mass_sd;            % "Force (N)" ± column
pressure_sd = force_sd/0.1692;         % "Pressure (Kpa)" ± column (1.692e-4 m^2, N -> kPa)

fid = fopen('table4.csv'); fgetl(fid); P = []; % analog, code, mass, ±, force, ±, pressure, ±
while true
  l = fgetl(fid);
  if ~ischar(l), break; end
  P(end + 1, :) = str2double(strsplit(l, ','));
end
fclose(fid);
fprintf('first draws: %.4f %.4f\n\n', first);
fprintf('%6s | %11s | %11s | %11s\n', 'analog', 'Mass SD', 'Force SD', 'Pressure SD');
for i = 1:11
  fprintf('%6d | %5.2f %5.2f | %5.2f %5.2f | %5.2f %5.2f\n', P(i, 1), P(i, 4), mass_sd(i), ...
          P(i, 6), force_sd(i), P(i, 8), pressure_sd(i));
end
ok = round(100*[mass_sd force_sd pressure_sd]) == round(100*P(:, [4 6 8]));
fprintf('\n%d of %d published cells reproduced exactly at 2 decimals.\n', nnz(ok), numel(ok));
