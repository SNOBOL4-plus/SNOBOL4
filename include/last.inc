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
* LAST.inc - LAST(L) will return (by name) the name of the
*	     last NEXT field of a list.  Thus, if L1 and L2
*	     are lists, LAST(L1) = L2 will concatenate the
*	     two lists.  LAST(L) = L creates a circular list.

	DEFINE('LAST(L)')			:(LAST_END)
LAST	IDENT(L)				:S(FRETURN)
LAST_1	L  =  DIFFER(NEXT(L))  NEXT(L)		:S(LAST_1)
	LAST  =  .NEXT(L)			:(NRETURN)
LAST_END
