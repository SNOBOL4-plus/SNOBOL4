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
* ONCE.inc - ONCE() returns a pattern that will succeed
*	     just once and only once and thereafter fail
*	     forever.  ONCE() is similar to FENCE in that it
*	     matches the null string initially.  Unlike FENCE,
*	     however, failure in subsequent tries is like FAIL,
*	     (as opposed to ABORT) which permits other alter-
*	     nates to be taken.
*
	DEFINE('ONCE(ID)NAME')			:(ONCE_END)
ONCE	ONCE  =  IDENT(ID,NULL)
+	CONVERT('ONCE(' &STCOUNT ')' , 'EXPRESSION')  :S(RETURN)
	NAME   =  'ONCE..'  ID
	ONCE   =  $NAME
	$NAME  =  FAIL				:(RETURN)
ONCE_END
