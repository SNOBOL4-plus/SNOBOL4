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
* RPAD.inc - RPAD(S,N,C) will pad string S on the right with
*	     character C until the string is N characters long.
*	     S is returned if it is >= N characters long.  C
*	     is taken to be ' ' if unspecified.
*
*  RPAD is a built-in function in Spitbol.  Omit definition:
*
*	DEFINE('RPAD(S,N,C)')			:(RPAD_END)
*RPAD	RPAD  =  GE(SIZE(S), N)  S		:S(RETURN)
*	C  =  IDENT(C)  ' '
*	RPAD  =  S  DUPL(C, N - SIZE(S))	:(RETURN)
*RPAD_END

