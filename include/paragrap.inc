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
* PARAGRAPH.inc - PARAGRAPH(FIRST_LINE) will read in a paragraph
*		  provided the first line on input matches the
*		  pattern FIRST_LINE.  The paragraph is assumed
*		  to continue until a blank appears in column 1.
*		  It will fail if a paragraph is not found.
*
-INCLUDE "read.inc"
	DEFINE('PARAGRAPH(FIRST_LINE)T,P')
	PARA_CONTINUE  =  POS(0)  NOTANY(' ')
						:(PARAGRAPH_END)
PARAGRAPH   P  =  TRIM(READ(FIRST_LINE))	:F(FRETURN)
PARAGRAPH_1 T  =  ' '
	    P    POS(0)  RTAB(1)  '.'		:F(PARAGRAPH_2)
	    T  =  '  '
PARAGRAPH_2 P  =  P T TRIM(READ(PARA_CONTINUE))	:S(PARAGRAPH_1)
	    PARAGRAPH  =  P			:(RETURN)
PARAGRAPH_END
