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
* AGT - Alphabetic comparison with upper and lower case letters
*       treated as equal.
*
* Note: Using MaxSPITBOL, it will be more efficient to set
*	&COMPARE = 1, and use the regular LGT operator.
*
	DEFINE('AGT(S1,S2)')
	UPPERS_ = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
	LOWERS_ = 'abcdefghijklmnopqrstuvwxyz'
	AGT_TT  =  REPLACE(&ALPHABET, UPPERS_, LOWERS_)
						:(AGT_END)
AGT	LGT( REPLACE(S1, &ALPHABET, AGT_TT),
+	REPLACE(S2, &ALPHABET, AGT_TT))		:S(RETURN)F(FRETURN)
AGT_END
