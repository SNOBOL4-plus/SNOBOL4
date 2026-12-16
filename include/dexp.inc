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
* DEXP.inc - DEXP(PROTO) defines functions in terms of a
*	     simple, one-line expression, such as
*		DEXP('AVE(X,Y) = (X + Y) / 2.0')
*
	DEFINE('DEXP(PROTO)NAME,ARGS')		:(DEXP_END)
DEXP	PROTO   POS(0)  SPAN(' ')  =
	PROTO   BREAK('(') . NAME  BAL . ARGS  =  NAME
	CODE(NAME  ' '  PROTO  '		:S(RETURN)F(FRETURN)')
	DEFINE(NAME  ARGS)			:(RETURN)
DEXP_END
