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
* REDEFINE.inc - REDEFINE(OP,DEF,LBL) will redefine the built-in
*	         operator OP to the name of the function given
*		 with prototype DEF and entry label LBL.  The
*		 old definition of the operator is preserved in
*		 the function name with appended period.
*
* CAUTION - This cannot be used with SPITBOL, which does not
*	    permit the redefition of built-in operators.
*
	DEFINE('REDEFINE(OP,DEF,LBL)NAME,N,FLAG')
						:(REDEFINE_END)
REDEFINE	DEF  BREAK('(') . NAME '(' BREAK('),') LEN(1) . FLAG
	N  =  1
	N  =  IDENT(FLAG, ',')  2
	N   =  IDENT(OP)
	OP  =  IDENT(OP)  NAME
	OPSYN(NAME '.', OP, N)
	DEFINE(DEF, LBL)
	OPSYN(OP, NAME, N)			:(RETURN)
REDEFINE_END
