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
* READ.inc - READ(P) will read in and return a line provided
*	     it is matched by the pattern P.  If there are no
*	     lines remaining or if the pattern fails, READ
*	     will fail.
*
	DEFINE('READ(P)')
						:(READ_END)
READ	LT(NF_INPUT, 0)				:S(FRETURN)
	IDENT(INPUT_BUF, NULL)			:F(READ_1)
	INPUT_BUF  =  INPUT			:F(READ_2)
READ_1
	INPUT_BUF    P				:F(FRETURN)
	READ  =  INPUT_BUF
	INPUT_BUF  =  NULL			:(RETURN)
READ_2	NF_INPUT  =  NF_INPUT - 1		:(READ)
READ_END
