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
* INORM.inc - INORM(S) will return the image normalization
*	      of the string S.
*
-INCLUDE "bnorm.inc"
-INCLUDE "order.inc"
-INCLUDE "blend.inc"
-INCLUDE "diff.inc"
	DEFINE('INORM(S)C,CC,S1,K')
	BSPACE = CHAR(8)
	IF_BSPACE  =  BREAK(BSPACE)
	PR_POS  =  POS(0)  ARB . S1  (LEN(1) BSPACE LEN(1)
+	ARBNO(BSPACE LEN(1))) . CC  (NOTANY(BSPACE) | RPOS(0)) . C
						:(INORM_END)
INORM	S    IF_BSPACE				:F(INORM_RET)
	S  =  BNORM(S)
INORM_LOOP
	S   PR_POS  =  C			:F(INORM_RET)
	CC  =  DIFF(CC,BSPACE ' ')
	CC  =  IDENT(CC,NULL)  ' '
	CC  =  BLEND( ORDER(CC), DUPL(BSPACE, SIZE(CC) - 1) )
	INORM  =  INORM  S1  CC			:(INORM_LOOP)
INORM_RET	INORM  =  INORM S		:(RETURN)
INORM_END
