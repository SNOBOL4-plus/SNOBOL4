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
* INSERT.inc - INSERT(T,S) will insert the string S into the tree T
*	       and return the modified tree.  If T is null, a root
*	       node is created and returned.
*
	DEFINE('INSERT(T,S)V')
	DATA('BTNODE(VALUE,NO,LSON,RSON)')	:(INSERT_END)
INSERT	INSERT  =  IDENT(T)  BTNODE(S,1)	:S(RETURN)
	INSERT  =  T
	V  =  VALUE(T)
	NO(T)  =  IDENT(S,V)  NO(T) + 1		:S(RETURN)
	RSON(T)  =  LGT(S,V)  INSERT(RSON(T),S)	:S(RETURN)
	LSON(T)  =  INSERT(LSON(T), S)		:(RETURN)
INSERT_END
