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
* LINEARIZE.inc - LINEARIZE(T) will linearize a binary tree of
*		  the kind used in INSERT.  The tree will be
*		  strung via its right sons.  The value returned
*		  will be the first node of the tree.  If T is
*		  null, LINEARIZE will fail.
*
	DEFINE('LINEARIZE(T)')			:(LINEARIZE_END)
LINEARIZE	IDENT(T)			:S(FRETURN)

	LINEARIZE = IDENT(LSON(T))  T		:S(LIN_1)
	LINEARIZE  =  LINEARIZE(LSON(T))
	$LAST_NAME  =  T
LIN_1	RSON(T)  =  LINEARIZE(RSON(T))		:S(RETURN)
	LAST_NAME  =  .RSON(T)			:(RETURN)
LINEARIZE_END
