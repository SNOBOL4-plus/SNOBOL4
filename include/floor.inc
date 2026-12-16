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
* FLOORCEIL.inc
*	FLOOR(X) will return the largest integer not greater than X.
*	CEIL(X) will return the smallest integer not less than X.
*
-INCLUDE "dexp.inc"
	DEXP('CEIL(X) = -FLOOR(-X)')

	DEFINE('FLOOR(X)')			:(FLOOR_END)
FLOOR	FLOOR  =  CONVERT(X,'INTEGER')
	GE(X,0)					:S(RETURN)
	FLOOR  =  NE(X,FLOOR)  FLOOR - 1	:(RETURN)
FLOOR_END
