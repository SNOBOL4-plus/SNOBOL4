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
* FORTPUT.inc - FORTPUT(S) will output a FORTRAN statement S.
*		The statement will be output, labeled, numbered,
*		and continued if necessary.
*
-INCLUDE "put.inc"
	DEFINE('FORTPUT(S)T')			:(FORTPUT_END)
FORTPUT	S    (LEN(72) | REM) . T  =
	PUT(T)
	IDENT(S,NULL)				:S(RETURN)
	S  =  DUPL(' ',5)  '1' S		:(FORTPUT)
FORTPUT_END
