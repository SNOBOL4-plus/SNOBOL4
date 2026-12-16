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
* INSERTB.inc - INSERT(T,S) will insert the string S into the
*		backward-growing binary tree T.  The root of the
*		returned tree will contain S.
*
	DEFINE('INSERTB(T,S)V')
	DATA('BTNODE(VALUE,NO,LSON,RSON)')
						:(INSERTB_END)
INSERTB	INSERTB  =  IDENT(T)  BTNODE(S,1)	:S(RETURN)
	V  =  VALUE(T)
	NO(T)  =  IDENT(S,V)  NO(T) + 1		:S(RETURN)
	LGT(S,V)				:F(INSERTB_L)
	INSERTB  =   INSERTB(RSON(T), S)
	RSON(T)  =  LSON(INSERTB)
	LSON(INSERTB)  =  T			:(RETURN)
INSERTB_L	INSERTB  =  INSERTB(LSON(T), S)
	LSON(T)  =  RSON(INSERTB)
	RSON(INSERTB)  =  T			:(RETURN)
INSERTB_END
