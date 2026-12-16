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
* FTRACE.inc - FTRACE(PROTO,LABEL) used to redefine the DEFINE
*	       function so that subsequent DEFINE calls trace
*	       the new function with user-provided routines
*	       FTR_CALL and FTR_RET.
*
*	DOES NOT WORK IN SPITBOL, WHICH DOES NOT PERMIT BUILT-IN
*	FUNCTIONS TO BE REDEFINED.
*
	DEFINE('FTRACE(PROTO,LABEL)NAME')
	OPSYN('DEFINE.','DEFINE')
*	OPSYN('DEFINE','FTRACE')
	&TRACE  =  50000			:(FTRACE_END)
FTRACE	DEFINE.(PROTO, LABEL)
	PROTO   BREAK('(') . NAME
	TRACE(NAME, 'CALL', , 'FTR_CALL')
	TRACE(NAME, 'RETURN', , 'FTR_RET')	:(RETURN)
FTRACE_END
