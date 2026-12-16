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
* SKIM.inc - SKIM(S) "skims off" the first appearance of each
*	     different character of S and returns the result.
*	     SKIP("MISSISSIPPI") returns "MISP".
*
-INCLUDE "diff.inc"
	DEFINE('SKIM(S)C')			:(SKIM_END)
SKIM	S   LEN(1) . C  =			:F(RETURN)
	SKIM   C				:S(SKIM_D)
	SKIM  =  SKIM  C			:(SKIM)
SKIM_D	S  =  DIFF(S, SKIM)			:(SKIM)
SKIM_END
