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
* READL.inc - READL(P) will read in a sequence of items, placing
*	      them in a list, and return the head of a list.  P is
*	      a pattern to indicate the end of the list.
*
*	Example: READL(POS(0) 'STOP') will read a sequence of
*	strings up to but not including the first string having
*	'STOP' in column 1.
*
	DEFINE('READL(P)N,S')
	DATA('LINK(NEXT,VALUE)')		:(READL_END)
READL	P  =  IDENT(P)  ABORT
	N  =  .READL
READL_1	S  =  INPUT				:F(RETURN)
	S   P					:S(RETURN)
	$N  =  LINK( ,S)
	N  =  .NEXT($N)				:(READL_1)
READL_END
