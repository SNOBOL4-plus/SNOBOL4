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
* REVL.inc - REVL(L) will reverse a list L.
*
	DEFINE('REVL(L)T')
	DATA('LINK(NEXT,VALUE)')		:(REVL_END)
REVL	REVL  =  L
	IDENT(DATATYPE(L), 'LINK')		:F(RETURN)
	L  =  NEXT(REVL)
	NEXT(REVL)  =
REVL_1	IDENT(L)				:S(RETURN)
	T  =  NEXT(L)
	NEXT(L)  =  REVL
	REVL  =  L
	L  =  T					:(REVL_1)
REVL_END
