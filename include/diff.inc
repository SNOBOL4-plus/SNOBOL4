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
* DIFF.inc - DIFF(S1,S2) will return the set difference, S1 - S2,
*	     which is a string containing all those characters that
*	     are in S1 and not S2.
*
	DEFINE('DIFF(S1,S2)')			:(DIFF_END)
DIFF	DIFF  =  S1
	IDENT(S2,NULL)				:S(RETURN)
	S2  =  SPAN(S2)
DIFF_1	DIFF    S2  =				:S(DIFF_1)F(RETURN)
DIFF_END
