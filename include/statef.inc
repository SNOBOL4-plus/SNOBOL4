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
* STATEF.inc - STATEF(PROTO,LBL) will define a state function
*	       with the given prototype and initial entry label.
*	       State functions return by executing
*			:(RET(label)) instead of :(RETURN)
*	       where label is the statement where execution
*	       begins the next time the state function is called.
*
-INCLUDE "push.inc"
	DEFINE('STATEF(PROTO,LBL)NEWL')
	DEFINE('RET(NEXT)NAME')			:(STATEF_END)
STATEF	PROTO  IDENT(LBL)  BREAK('(') . LBL
	NLBL  =  LBL  '_ENTRY'
	DEFINE(PROTO, NLBL)
	CODE(NLBL  " PUSH('" NLBL "')		:($"  NLBL ")" )
	$NLBL  =  LBL				:(RETURN)
RET	NAME  =  POP()
	$NAME  =  NEXT
	RET  =  .RETURN				:(NRETURN)
STATEF_END
