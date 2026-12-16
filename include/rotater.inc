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
* ROTATER.inc - ROTATER(S,N) will rotate the string S right by N
*		characters.  If N is negative, rotation is to the
*		left.
*
	DEFINE('ROTATER(S,N)S1')		:(ROTATER_END)
ROTATER	IDENT(S)				:S(RETURN)
	N  =  REMDR(N, SIZE(S))
	N  =  LT(N,0)  SIZE(S) - N
	S    RTAB(N) . S  REM . S1  =  S1  S
	ROTATER  =  S				:(RETURN)
ROTATER_END
