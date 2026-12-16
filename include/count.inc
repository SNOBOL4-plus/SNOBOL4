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
* COUNT.inc - COUNT(S1,S2) counts the number of occurrences
*	      of string S2 in string S1.
*
-INCLUDE "breakx.inc"
	DEFINE('COUNT(S1,S2)FIRST,REST,P')
						:(COUNT_END)
COUNT	S2    LEN(1) . FIRST   REM . REST	:F(RETURN)
	P  =  POS(0)  BREAKX(FIRST)  S2
COUNT_1	S1    P  =  REST			:F(RETURN)
	COUNT  =  COUNT + 1			:(COUNT_1)
COUNT_END
