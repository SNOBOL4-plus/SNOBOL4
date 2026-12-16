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
* FPROFILE - FPROFILE() traces program execution, and develops
*	     counts in array FP_ARY of the number of times each
*	     statement is executed.
*
*	     It is far more efficient to use SPITBOL's &PROFILE
*	     keyword than to use FPROFILE.
*
-INCLUDE "lprog.inc"
	DEFINE('FPROFILE()')
	FP_ARY  =  ARRAY(LPROG())
	TRACE(.STCOUNT, 'KEYWORD',,'FPROFILE')
	&TRACE  =  100000			:(FPROFILE_END)
FPROFILE	FP_ARY[&LASTNO] = FP_ARY[&LASTNO] + 1	:(RETURN)
FPROFILE_END
