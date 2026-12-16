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
* TREEREAD.inc - TREEREAD(LEVEL) will read a tree beginning at the given
*		 level.  It will fail if this level is not found on the
*		 input.
*
-INCLUDE "read.inc"
	DEFINE('TREEREAD(LEVEL)SONS,N')
	TR_BC  =  ','
	LEVEL.TREEREAD  =  POS(0)  (SPAN(' ') | NULL)  *LEVEL
+	SPAN(' ')  REM . TREEREAD
						:(TREEREAD_END)
TREEREAD	READ(LEVEL.TREEREAD)		:F(FRETURN)
	TREEREAD  =  TRIM(TREEREAD)  TR_BC
TREEREAD_1	SONS  =  SONS  TREEREAD(LEVEL + 1)
+						:F(TREEREAD_2)
	N  =  N + 1				:(TREEREAD_1)
TREEREAD_2	TREEREAD  =  TREEREAD  N  TR_BC  SONS
						:(RETURN)
TREEREAD_END
