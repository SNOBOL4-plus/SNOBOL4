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
* SYSTEM.inc - SYSTEM() will return which of the various SNOBOL4
*	       processors it is running under.
*
	DEFINE('SYSTEM()K')			:(SYSTEM_END)
SYSTEM	IDENT(DATATYPE(.X), 'STRING')		:F(SYSTEM_2)
	K  =  SIZE(&ALPHABET)
	SYSTEM  =  EQ(K,512) 'HONEYWELL MAINBOL'  :S(RETURN)
	SYSTEM  =  EQ(K,256)  'IBM MAINBOL'	:S(SYSTEM_1)
	SYSTEM  =  EQ(K,128)  'PDP-10 MAINBOL'	:S(RETURN)
	SYSTEM  =  'CDC MAINBOL'
	&ALPHABET  '()'				:S(SYSTEM_1)
	SYSTEM  =  'UNIVAC MAINBOL'		:(RETURN)
SYSTEM_1	OPSYN('OLD_SHARP','#',2)
	OPSYN('#','+',2)
	T  =  1  5 # 5
	OPSYN('#','OLD_SHARP',2)
	EQ(T,110)				:S(RETURN)
	SYSTEM  =  SYSTEM ' WITH BLOCKS'	:(RETURN)
SYSTEM_2
	SYSTEM = DIFFER(SUBSTR('ABC',2,1),'B')  'FASBOL' :S(RETURN)
	SYSTEM = EQ(SIZE(&ALPHABET),128) 'SITBOL'  :S(RETURN)
	SYSTEM  =  'SPITBOL'			:(RETURN)
SYSTEM_END
