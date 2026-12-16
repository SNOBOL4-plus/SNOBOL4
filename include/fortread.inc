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
* FORTREAD.inc - FORTREAD() will read in and return the next
*		 FORTRAN statement on the input stream.
*
-INCLUDE "read.inc"
	DEFINE('FORTREAD()T')
	FORT_COMMENT  =  POS(0) 'C'
	FORT_CONTINUE  =  POS(0) LEN(5) NOTANY(' ') REM . T
						:(FORTREAD_END)
FORTREAD	READ(FORT_COMMENT)		:S(FORTREAD)
	FORTREAD  =  READ()			:F(FRETURN)
FORTREAD_1	READ(FORT_COMMENT)		:S(FORTREAD_1)
	READ(FORT_CONTINUE)			:F(RETURN)
	FORTREAD  =  FORTREAD  T		:(FORTREAD_1)
FORTREAD_END
