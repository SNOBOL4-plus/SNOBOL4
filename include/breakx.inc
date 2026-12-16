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
* BREAKX.inc - BREAKX(S) will return a pattern that will
*	       extend itself to include characters from S
*	       if required by a rematch attempt.
*	       
*  Built-in function in SNOBOL4+ and SPITBOL.
*
*	DEFINE('BREAKX(S)')			:(BREAKX_END)
*BREAKX	BREAKX  =  BREAK(S)  ARBNO(LEN(1) BREAK(S))
*						:(RETURN)
*BREAKX_END

