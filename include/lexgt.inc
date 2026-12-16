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
* LEXGT.inc - LEXGT(S1,S2) will determine whether S1 is lexicallly
*	      greater than S2 according to a user-supplied
*	      transliteration table in LEX_TT.
*
*	MaxSPITBOL users should consider using the &COMPARE keyword.
*
	DEFINE('LEXGT(S1,S2)')
	UPPERS_ = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
	LOWERS_ = 'abcdefghijklmnopqrstuvwxyz'
	ALPHA  =  BLEND(LOWERS_,UPPERS_)
+	DIFF(&ALPHABET, LOWERS_ UPPERS_)
	LEX_TT  =  REPLACE(&ALPHABET, ALPHA, &ALPHABET)
						:(LEXGT_END)
LEXGT	LGT( REPLACE(S1, &ALPHABET, LEX_TT),
+	REPLACE(S2, &ALPHABET, LEX_TT))		:S(RETURN)F(FRETURN)
LEXGT_END
