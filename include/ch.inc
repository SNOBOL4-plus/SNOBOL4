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
* CH.inc - CH(HEX) will convert the sequence of hexidecimal
*	   digits into the corresponding character string.
*	   CH is the inverse of HEX.
*
-INCLUDE "base10.inc"
	DEFINE('CH(HEX)T,C,N')
						:(CH_END)
CH	HEX    LEN(2) . T  =			:F(RETURN)
	C  =  BASE10(T,16)
	&ALPHABET   LEN(C)  LEN(1) . C
	CH  =  CH  C				:(CH)
CH_END
