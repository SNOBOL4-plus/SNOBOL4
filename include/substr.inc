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
* SUBSTR.inc - Extract substring
*
*  Built-in function in SNOBOL4+ and Spitbol.  Bypass definition:
*	DEFINE('SUBSTR(S,I,L)')			:(SUBSTR_END)
*SUBSTR	S  LEN(*(I - 1)) LEN(*L) . SUBSTR	:S(RETURN)F(FRETURN)
*SUBSTR_END

