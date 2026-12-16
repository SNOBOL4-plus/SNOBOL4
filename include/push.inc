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
* PUSH.inc - PUSH(X) will add X to the head of a stack pointed
*	     to by global PUSH_POP.  It returns by name, pointing
*	     to the VALUE cell of the LINK just allocated.
*
	DEFINE('PUSH(X)')
	DEFINE('POP()')
	DEFINE('TOP()')
	DATA('LINK(NEXT,VALUE)')
						:(PUSH_END)
PUSH	PUSH_POP  =  LINK(PUSH_POP,X)
	PUSH  =  .VALUE(PUSH_POP)		:(NRETURN)
POP	IDENT(PUSH_POP)				:S(FRETURN)
	POP  =  VALUE(PUSH_POP)
	PUSH_POP  =  NEXT(PUSH_POP)		:(RETURN)
TOP	IDENT(PUSH_POP)				:S(FRETURN)
	TOP  =  .VALUE(PUSH_POP)		:(NRETURN)
PUSH_END
