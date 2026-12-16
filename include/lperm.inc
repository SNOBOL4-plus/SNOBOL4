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
* LPERM.inc - LPERM(S) returns the next reordering in lexico-
*	      graphic order of the string S.
*
-INCLUDE "reverse.inc"
	DEFINE('LPERM(S)P,T,X,R,Y,HIGHS')
	&ALPHABET   RTAB(1)  LEN(1) . HIGH_CHAR
						:(LPERM_END)
LPERM	S  =  REVERSE(S)  HIGH_CHAR
	S   LEN(1) $ T  LEN(1) $ P  *LGT(T,P)	:F(FRETURN)
	&ALPHABET   BREAK(P)  LEN(1)  REM . HIGHS
	S   BREAK(HIGHS) . X  LEN(1) . R  BREAK(P) . Y  LEN(1)
+	=   REVERSE(X P Y)   R
	LPERM  =  REVERSE(S)
	LPERM    HIGH_CHAR  =			:(RETURN)
LPERM_END
