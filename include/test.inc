* (c) Copyright 1976 Bell Telephone Laboratories, Inc.
* (c) Copyright 1986, 1998 Catspaw, Inc.
* Program material provided courtesy of Dr. James F. Gimpel.
* Permission to distribute these programs was obtained by
* Catspaw, Inc. from James F. Gimpel and AT&T Bell Laboratories.
* Catspaw, Inc. grants permission to make and distribute verbatim
* copies of these programs provided the copyright notice and this
* permission notice are preserved on all copies.
* Catspaw, Inc. further grants permission to incorporate these
* programs and functions into programs you are developing for any
* commercial or non-commercial purpose.
* TEST.inc - TEST(ARG) accepts an unevaluated expression as argument,
*	     and returns a pattern bypasses SNOBOL4's one-character
*	     length assumption (quickscan heuristics).
*
*	     It is never necessary to use TEST(ARG) with SPITBOL,
*	     because SPITBOL does not have a one-character assumption.
*
	DEFINE('TEST(ARG)NAME')			:(TEST_END)
TEST	IDENT(DATATYPE(ARG),'EXPRESSION')	:F(TEST_1)
	NAME  =  'TEST_'  &STCOUNT
	$NAME  =  ARG
	TEST = EVAL("NULL $ *TEST('" NAME "')")	:(RETURN)
TEST_1	TEST  =  ?EVAL($ARG)  .TEST_		:S(NRETURN)F(FRETURN)
TEST_END
