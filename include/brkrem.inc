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
* BRKREM - BRKREM(S) returns a pattern that will behave
*	   like BREAK(S) if that pattern would succeed and
*	   will match the remainder of the subject otherwise.
*
-INCLUDE "diff.inc"
	DEFINE('BRKREM(S)CS')			:(BRKREM_END)
BRKREM	BRKREM  =  IDENT(S)  REM		:S(RETURN)
	CS  =  DIFF(&ALPHABET, S)
	IDENT(CS)				:S(RETURN)
	BRKREM  =  RPOS(0) | SPAN(CS) RPOS(0) | BREAK(S)
						:(RETURN)
BRKREM_END
