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
* COPYL.inc - COPYL(L) will copy a list of LINKs.  The
*	      configuration may have loops.
*
	DEFINE('COPYL(L)T')
	DATA('LINK(NEXT,VALUE)')
						:(COPYL_END)
COPYL	DEFINE('COPYL(L)', 'COPYL_1')
	T  =  TABLE(100)
	COPYL  =  COPYL(L)
	DEFINE('COPYL(L)T')			:(RETURN)
COPYL_1	COPYL  =  L
	IDENT(DATATYPE(L), 'LINK')		:F(RETURN)
	COPYL  =  T[L]
	DIFFER(COPYL, NULL)			:S(RETURN)
	COPYL  =  COPY(L)
	T[L]  =  COPYL
	VALUE(COPYL)  =  COPYL(VALUE(L))
	NEXT(COPYL)  =  COPYL(NEXT(L))		:(RETURN)
COPYL_END
