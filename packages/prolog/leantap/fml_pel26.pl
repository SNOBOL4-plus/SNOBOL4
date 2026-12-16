% fml_pel26.pl -- OURS (the grader 2026-11-15): one test formula of leanTAP (Beckert and Posegga, 1994), read in place from /home/packages/prolog/prolog-demos/provers/leantap:
% the formula pel26 of its own test data leantest.pl, put in negation normal form by its nnf.pl and given to its prover, prove/2, at the
% variable limit the test data states; the answer is whether the formula is proved.
:- use_module('/home/packages/prolog/prolog-demos/provers/leantap/leantest').
:- use_module('/home/packages/prolog/prolog-demos/provers/leantap/leantap').
:- use_module('/home/packages/prolog/prolog-demos/provers/leantap/nnf').
:- initialization(main).
main :- leantest:fml(pel26, L, F), nnf(F, N),
    ( prove(N, L) -> write('pel26 proved') ; write('pel26 not proved') ), nl.
