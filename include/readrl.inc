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
* READRL.inc - READRL(P) will read a list in reverse.  That is,
*	       the head of the returned list will contain the
*	       last string read.  P is a pattern to indicate
*	       the end of list.  If P is null, the list is read
*	       in until an end-of-file condition is encountered.
*
	DEFINE('READRL(P)')
	DATA('LIST(NEXT,VALUE)')		:(READRL_END)
READRL	P  =  IDENT(P)  ABORT
READRL_1	S  =  INPUT			:F(RETURN)
	S   P					:S(RETURN)
	READRL  =  LINK(READRL, S)		:(READRL_1)
READRL_END
