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
* RSENTENC.inc - RSENTENCE(STACK) will generate and return a
*		 random sentence according to a grammatical
*		 description read in during initialization
*		 from the INPUT variable.  The argument STACK
*		 represents a string possibly containing
*		 syntactic variables which are expanded according
*		 to the grammar.
*
*	See Gimpel, p. 354-357 for additional information.
*
-INCLUDE "balx.inc"
-INCLUDE "rselect.inc"
	DEFINE('RSENTENCE(STACK)VAR,EXP,S,TEXT')
	SYN.VAR  = POS(0)   '<'  ARB . VAR  '>'
	SNOBAL.EXP =  POS(0) '(' BALX('(<>)','"' "'") . EXP ')'
	ASGN.VAR  =  POS(0)  '='  ARB . VAR  '='
	LITERAL.TEXT    =  BREAK('<=(') . TEXT
	RSENT_TBL  =  TABLE()
	SS  =  TRIM(INPUT)
RSI_1	S  =  TRIM(INPUT)
	S  POS(0) ('<' | 'END' RPOS(0))		:S(RSI_2)
	SS  =  SS S				:(RSI_1)
RSI_2	SS   '<' ARB . NM '>::='  =
	RSENT_TBL[NM]  =  '|'  SS
	IDENT(S,'END')				:S(RSENTENCE_END)
	SS  =  S				:(RSI_1)

RSENTENCE
	STACK SYN.VAR = RSELECT(RSENT_TBL[VAR])	:S(RSENTENCE)
	STACK   SNOBAL.EXP  =			:F(RSENT_1)
	S  =  S  EVAL(EXP)			:(RSENTENCE)
RSENT_1	STACK  ASGN.VAR  =			:F(RSENT_2)
	$VAR  =  RSENTENCE('<' VAR '>')
	S  =  S  $VAR				:(RSENTENCE)
RSENT_2	STACK   LITERAL.TEXT  =			:F(RSENT_3)
	S   =   S  TEXT				:(RSENTENCE)
RSENT_3	RSENTENCE  =  S  STACK			:(RETURN)
RSENTENCE_END
