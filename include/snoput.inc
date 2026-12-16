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
* SNOPUT.inc - SNOPUT(S) will output SNOBOL4 statement S.  It will
*	       handle automatically: labeling, numbering, writing,
*	       and if necessary for long lines, continuation.
*
-INCLUDE "put.inc"
-INCLUDE "peel.inc"
	DEFINE('SNOPUT(S)')			:(SNOPUT_END)
SNOPUT	PUT(PEEL(.S,72))			:F(ERROR)
SNOPUT_1	IDENT(S,NULL)			:S(RETURN)
	PUT('+' PEEL(.S,71))			:F(ERROR)S(SNOPUT_1)
SNOPUT_END
