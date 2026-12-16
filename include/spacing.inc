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
* SPACING.inc - SPACING(S) will determine the spacing of the
*		string S.  If S has been B-normalized, this
*		will yield the number of print positions
*		occupied by the string.
*
-INCLUDE "count.inc"
	DEFINE('SPACING(S)')
	BSPACE = CHAR(8); USCORE = '_'
	IF_OVERSTRIKE  =  BREAK(BSPACE  USCORE)
						:(SPACING_END)
SPACING	SPACING  =  SIZE(S)
	S   IF_OVERSTRIKE			:F(RETURN)
	SPACING  =  SPACING - 2 * COUNT(S,BSPACE)
+	-   COUNT(S,USCORE)			:(RETURN)
SPACING_END
