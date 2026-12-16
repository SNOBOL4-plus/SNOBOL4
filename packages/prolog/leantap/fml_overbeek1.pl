% fml_overbeek1.pl -- OURS (the grader 2026-11-15): one test formula of leanTAP (Beckert and Posegga, 1994), read in place from /home/packages/prolog/prolog-demos/provers/leantap:
% the formula overbeek1 of its own test data leantest.pl, put in negation normal form by its nnf.pl and given to its prover, prove/2, at the
% variable limit the test data states; the answer is whether the formula is proved.
:- use_module('/home/packages/prolog/prolog-demos/provers/leantap/leantest').
:- use_module('/home/packages/prolog/prolog-demos/provers/leantap/leantap').
:- use_module('/home/packages/prolog/prolog-demos/provers/leantap/nnf').
:- initialization(main).
main :- leantest:fml(overbeek1, L, F), nnf(F, N),
    ( prove(N, L) -> write('overbeek1 proved') ; write('overbeek1 not proved') ), nl.
