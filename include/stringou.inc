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
* STRINGOUT.inc - STRINGOUT(A,SEP) will serve to convert from array
*		  to string.  SEP contains a separation string to be
*		  inserted between strings of the array A.
*
	DEFINE('STRINGOUT(A,SEP)I')		:(STRINGOUT_END)
STRINGOUT	I  =  1
	STRINGOUT  =  A[1]			:F(RETURN)
STRINGOUT_1	I  =  I + 1
	STRINGOUT  =  STRINGOUT  SEP  A[I]	:S(STRINGOUT_1)F(RETURN)
STRINGOUT_END
