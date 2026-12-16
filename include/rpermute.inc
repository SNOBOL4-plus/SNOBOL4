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
* RPERMUTE.inc - RPERMUTE(S) will return a random permutation
*		 of the string S.
*
-INCLUDE "random.inc"
	DEFINE('RPERMUTE(S)T')			:(RPERMUTE_END)
RPERMUTE	S  LEN(1) . T  =		:F(RETURN)
	RPERMUTE  POS(RANDOM(SIZE(RPERMUTE) + 1) - 1)
+	=  T					:(RPERMUTE)
RPERMUTE_END
