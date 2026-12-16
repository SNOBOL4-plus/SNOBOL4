```Snocone
// infinite_snobol4.md -- THE SCRIPtix PROGRAM: Icon generates SNOBOL4 expressions and drives, SNOBOL4 EVALs each one and checks
// it against a SPITBOL child, every difference reported, in ONE file (Lon 2026-10-02, in-chat to the ceo: "The Icon drives the
// generation of SNOBOL4 expressions, passes the string to a SNOBOL4 function, which calls EVAL and communicates to the
// CHILD-PROCESS, compares and reports differences."; "we'll proceed with the SCRIPtix demo using some of the same SNOBOL4 and
// Icon programs you've already created, but ALL in one file, except the child processes. I suppose you could do batches, with
// 1024, 2048, 4096, or 8192 at a time. This is the ULTIMATE test of SCRIPtix."; "You could use that instead of IPC COMM's.
// Better DEMO since it straight SNOBOL4 feature."; "Let's have the Icon drive but still put the S4 code first."; "Change that
// ugly SNOBOL4 code to Snocone.").
// HOW IT RUNS (Lon: "change the rules, what ever works for Icon and SNOBOL4 combo." and "But we want Icon to drive since it has
// the infinite loop."): this Snocone section starts the program. It sets the evaluator's globals, defines inf_render(),
// inf_judge(), check() and the test's functions f, g and h, reads the arguments, and its last statement hands the program to the
// Icon section's drive(), which owns the loop: batch after batch it writes the next lines and calls check() on them.
// check(batch, sbl, base) opens the batch file and the SPITBOL child on it through SPITBOL's own pipe file I/O,
// INPUT(.inf_oracle, 8, '!*sbl -bf inf_eval.sno < batch'), and judges every line exactly as the child's inf_eval.sno does --
// EVAL under SETEXIT, the same rendering (inf_render here is inf_eval.sno's, statement for statement), the child's lines read
// with &TRIM off so a rendered null string keeps its blank -- printing a DIFF line (numbered from base) for each disagreement
// and returning how many. A batch opens with its PRE-SET lines, which give a..z their values, and its code may stomp on them
// (Lon: "So add the a through z as pre-sets for the entire batch. They can be stomped on. That is the fun of the batch.");
// state lives for the whole batch on both sides. THE CLOSED WORLD (Lon 2026-10-03, in-chat to the ceo: "Let's begin designing
// new PRESETS, a through z, 26 variables. And interesting strings, "a" .. "z". Have TABLES/ARRAY indexed by number with
// values, "a" .. "z". Use interesting integers, 0 .. 9 ... 36 string values ... sprinkling the pattern with CAPTURES, immediate
// and conditional, to variables with names capital A..Z. All single letter names. Then write supporting code never using
// single variable names. So by keeping the access through indirection pointing back into this small set of characters a..z
// and variables a..z, then I thinking interesting things will happen."; "So we could have a[0] = \"a\", and a[1] = \"b\".";
// "Build the pattern from literal strings containing a..z union with 0..9. And build the subject string also from those. I
// suspect some parenthesis, brackets, and braces in a balanced manner in a pattern would be good."; "The test is to run the
// pattern, and the results are values X..Z."; "From now on do not allow assignment, =, operator in expressions since they
// would modify subsequent tests. Just assign CONDITIONAL and IMMEDIATE to X through Z for each."; "create an Icon generator
// that is grammar aware like we have, but that has smarts. Like when outputting a, it will do a[random number 0..9] instead.")
// is preset 3, the default: a = ARRAY('0:35') holding the 36 strings 'a'..'z' '0'..'9' by number, b..j = 1..9 and k = 0 (each
// integer names the letter that holds it: a[b] is 'b'), l..t the ring l = 'm' ... t = 'l' that $ walks, u = TABLE() the
// inverse (u[a[n]] = n for all 36), v..z five patterns carrying captures into X, Y and Z, the three cells a direct $ or .
// names, while PATTERN . h(n) and PATTERN $ $g(n) capture into any capital A..Z; the 26 capitals are nulled by one chained
// assignment at the top of every batch, since the SPITBOL child restarts per batch and the Snocone evaluator does not (check()
// nulls inf_caps at the top of every batch for the same reason). The preset line (inf_caps = 1), the second line of the batch,
// turns the result line into the evaluated value followed by the 26 capitals, A=- for null, else A= and the rendered value.
// MATCHABILITY (Lon: "Get away from the inf_* samplings and use a random technique dipping into the entire pool of available
// characters found in the randomly generated subject string."): the subject is emitted first; every character a pattern
// needs -- a literal, a character-set argument, a run -- is a random dip into that subject's own characters (c_pool, c_lit,
// c_run), the whole alphabet only when the subject is not a literal; no fixed list and no sampled list is drawn from, and
// the closed world's "every" walk is a second random walk under seed+1.
// USEFULNESS (Lon: "You should note how many before/after changed values of X, Y, and Z are found, which gives indication on
// usefulness of the tests."): EVERY TEST STARTS FROM NULL CAPITALS on both sides (inf_capnull before each line; the SPITBOL
// side does the same), so each test is independent and one divergence is one bug -- the first hunt read 781 of 845 DIFF lines
// as the cascade of one earlier capture; check() counts the lines whose X= Y= Z= cells are not all null after the test, and the
// batch line says how many "moved X Y Z". NO PRESET PATTERN DEFERS THROUGH A CAPITAL: x = *$l, never *$X, because after X
// captured 'x' the deferred reference reached its own cell and SPITBOL looped forever on Y ? x (the language, measured
// 2026-10-03: 13 CPU minutes before the ceo killed it). In the closed world the binary operators are spaced canonically and the unary ones are not (the
// test is the pattern, not the tokenizer: a first thousand tests at random spacing were 57% SPITBOL syntax errors), and the
// kind defaults to match unless kind= is given.
// NO ASSIGNMENT IN A TEST: neither walk emits the = operator; a test changes the world only through its captures, and
// the SMART EMITTERS (c_value, c_pvalue, c_subj, c_prim, c_sarg, c_index, c_elem) emit each cell the way its value is reached,
// a as a[random 0..9], an integer cell as a subscript, a ring cell behind $, a capture cell bare, behind $ or deferred as *$X.
// THE VARIABLES a..z BELONG TO THE TEST (Lon: "So never use variable a..z since
// they are used by the test for simplicity."): every name here is inf_-prefixed, as in inf_eval.sno, because SNOBOL4 scope is
// dynamic. Evaluating two function levels down from the child's flat loop, &FNCLEVEL and &RTNTYPE describe two different
// programs; the Icon section's exclusion list names them. THE SUPPORTING CODE USES NO SINGLE-LETTER NAME, and the test's
// three functions are f, g and h (Lon 2026-10-03: "We should add a f, g, h as FUNCTIONS that return a value and a name of
// variable, like .a or .x. And return \"a\" and \"x\"." then "Then you could have PATTERN . f() will assign to variable A (not a).
// I said it wrong. Use capitols from NAMES in the program."): f(n) returns a VALUE, the value of the cell named by the n-th
// string ($a[n]: f(1) is 1, f(11) is 'm', f(21) is the pattern v, f(0) is the array a itself); g(n) returns the STRING that
// names the CAPITAL of the n-th string ('A' for 0, 'X' for 23; a digit stays itself), a name to indirect through, so
// PATTERN $ $g(n) captures into that capital; h(n) returns the NAME of that capital (.A, a value of datatype NAME), so
// PATTERN . h(n) captures into it; each fails when a[n] does not exist or names no capital. h reads the names from
// inf_names, the one table of the supporting code that spells the capitals, because SCRIP cannot lower the name operator
// over an indirect variable (.$x, a SPITBOL form; hq_snobol4's row). A call saves and restores the cell that shares its
// name, so calling f leaves the cell f as it was.
// Arguments, key=value: batch=N (1024 default; 2048, 4096, 8192 at a time), sbl=COMMAND (the child's oracle command, default
// /home/oracles/spitbol/bin/sbl -bf), and the generator's own words, each handed to the Icon section's inf_opt: walk=
// random|every|both kind=expr|match|both count= limit= seed= elimit= plimit= climit= preset=0|1|2|3 (3 the closed world,
// the default; 0 alternates 1 and 2 by batch) batches=N (stop after N batches; 0, the default, runs the generator dry)
// scope=N (0 to the Icon section's inf_scope_max(): the construct families of DESIGN-PLAN random-codegen-scope's steps 1..N;
// 0, the default, is the grammar from before the ladder).
&TRIM = 1;
inf_safe = DUPL('.', 32) SUBSTR(&ALPHABET, 33, 95) DUPL('.', 129);
inf_bsize = 1024;
inf_sbl = '/home/oracles/spitbol/bin/sbl -bf';
// AN AGGREGATE IS RENDERED BY WHAT IT HOLDS (DESIGN-PLAN random-codegen-scope step 9, R3; inf_eval.sno's renderer statement for
// statement): an ARRAY as ARRAY, its prototype and its items by index in brackets, a two-dimensional one row after row; a TABLE as
// TABLE, its size (the rows CONVERT gives it, which hold only the entries whose value is not null) and its entries key=value in
// brackets, sorted by their rendered text, so that no engine's hash order shows; an item, a key or a value renders as a value does,
// an aggregate inside one by its name only, and every other datatype is its name. Every pattern here is anchored by its own first
// element, because a batch may set &ANCHOR.
function inf_render(inf_value, inf_inner) inf_dtype {
    inf_dtype = DATATYPE(inf_value);
    inf_render = inf_dtype;
    if (IDENT(inf_dtype, 'STRING')) { inf_render = inf_dtype ' ' SIZE(inf_value) ' ' REPLACE(inf_value, &ALPHABET, inf_safe); return; }
    if ((IDENT(inf_dtype, 'INTEGER'), IDENT(inf_dtype, 'REAL'))) { inf_render = inf_dtype ' ' inf_value; return; }
    if (DIFFER(inf_inner)) { return; }
    if (IDENT(inf_dtype, 'ARRAY')) { inf_render = inf_dtype ' ' PROTOTYPE(inf_value) ' [' inf_items(inf_value) ']'; return; }
    if (IDENT(inf_dtype, 'TABLE')) { inf_render = inf_dtype ' ' inf_entries(inf_value); }
    return;
}
function inf_low(inf_spec) inf_text {
    if (inf_spec ? BREAK(':') . inf_text ':') { inf_low = inf_text + 0; return; }
    inf_low = 1;
    return;
}
function inf_items(inf_arr) inf_proto, inf_dim1, inf_dim2, inf_lo2, inf_i, inf_j, inf_item, inf_sep {
    inf_proto = PROTOTYPE(inf_arr);
    inf_items = '';
    inf_sep = '';
    if (inf_proto ? BREAK(',') . inf_dim1 ',' REM . inf_dim2) {
        if (inf_dim2 ? BREAK(',')) { return; }
        inf_i = inf_low(inf_dim1);
        inf_lo2 = inf_low(inf_dim2);
        while (inf_item = inf_arr[inf_i, inf_lo2]) {
            inf_j = inf_lo2;
            while (inf_item = inf_arr[inf_i, inf_j]) {
                inf_items = inf_items inf_sep inf_render(inf_item, 1);
                inf_sep = ', ';
                inf_j = inf_j + 1;
            }
            inf_i = inf_i + 1;
        }
        return;
    }
    inf_i = inf_low(inf_proto);
    while (inf_item = inf_arr[inf_i]) {
        inf_items = inf_items inf_sep inf_render(inf_item, 1);
        inf_sep = ', ';
        inf_i = inf_i + 1;
    }
    return;
}
function inf_entries(inf_tbl) inf_pairs, inf_proto, inf_count, inf_keys, inf_entry, inf_i, inf_j, inf_sep {
    if (~(inf_pairs = CONVERT(inf_tbl, 'ARRAY'))) { inf_entries = '0 []'; return; }
    inf_proto = PROTOTYPE(inf_pairs);
    inf_proto ? BREAK(',') . inf_count;
    inf_keys = ARRAY(inf_count);
    inf_i = 1;
    while (inf_entry = inf_render(inf_pairs[inf_i, 1], 1) '=' inf_render(inf_pairs[inf_i, 2], 1)) {
        inf_j = inf_i;
        while (GT(inf_j, 1) LGT(inf_keys[inf_j - 1], inf_entry)) {
            inf_keys[inf_j] = inf_keys[inf_j - 1];
            inf_j = inf_j - 1;
        }
        inf_keys[inf_j] = inf_entry;
        inf_i = inf_i + 1;
    }
    inf_entries = inf_count ' [';
    inf_sep = '';
    inf_i = 1;
    while (inf_entry = inf_keys[inf_i]) {
        inf_entries = inf_entries inf_sep inf_entry;
        inf_sep = ', ';
        inf_i = inf_i + 1;
    }
    inf_entries = inf_entries ']';
    return;
}
inf_names = TABLE();
inf_names['A'] = .A; inf_names['B'] = .B; inf_names['C'] = .C; inf_names['D'] = .D; inf_names['E'] = .E; inf_names['F'] = .F; inf_names['G'] = .G; inf_names['H'] = .H; inf_names['I'] = .I; inf_names['J'] = .J; inf_names['K'] = .K; inf_names['L'] = .L; inf_names['M'] = .M; inf_names['N'] = .N; inf_names['O'] = .O; inf_names['P'] = .P; inf_names['Q'] = .Q; inf_names['R'] = .R; inf_names['S'] = .S; inf_names['T'] = .T; inf_names['U'] = .U; inf_names['V'] = .V; inf_names['W'] = .W; inf_names['X'] = .X; inf_names['Y'] = .Y; inf_names['Z'] = .Z;
function f(inf_arg) inf_s { if (~(inf_s = a[inf_arg])) { freturn; } f = $inf_s; return; }
function g(inf_arg) inf_s { if (~(inf_s = a[inf_arg])) { freturn; } g = REPLACE(inf_s, &LCASE, &UCASE); return; }
function h(inf_arg) inf_s {
    if (~(inf_s = a[inf_arg])) { freturn; }
    h = inf_names[REPLACE(inf_s, &LCASE, &UCASE)];
    if (~DIFFER(h)) { freturn; }
    nreturn;
}
function inf_capnull() inf_rest, inf_letter {
    inf_rest = &UCASE;
    while (inf_rest ? LEN(1) . inf_letter = '') { $inf_letter = ''; }
    return;
}
function inf_capline() inf_rest, inf_letter {
    inf_rest = &UCASE;
    inf_capline = '';
    while (inf_rest ? LEN(1) . inf_letter = '') {
        if (DIFFER($inf_letter)) { inf_capline = inf_capline ' ' inf_letter '=' inf_render($inf_letter); }
        else { inf_capline = inf_capline ' ' inf_letter '=-'; }
    }
    return;
}
// THE FIRST ERROR IS THE RESULT, AND THE TEST RUNS ON (step 11, Q5 as the ceo ruled; inf_eval.sno's handler statement for statement):
// the handler records ERROR n, the first of the test, and, inside a function the test entered (&FNCLEVEL above the test's own), leaves
// by freturn, so that function returns failing and the test goes on, where a handler that never returned left the evaluator inside that
// frame; at the test's own level there is no frame to unwind, so the test ends there, as before.
function inf_judge(inf_line) inf_result {
    &ERRLIMIT = 1000;
    inf_err = '';
    inf_level = &FNCLEVEL;
    SETEXIT('inf_errh');
    if (inf_result = EVAL(inf_line)) { inf_judge = inf_render(inf_result); } else { inf_judge = 'FAIL'; }
    if (DIFFER(inf_err)) { inf_judge = inf_err; }
    if (DIFFER(inf_caps)) { inf_judge = inf_judge ' |' inf_capline(); }
    return;
inf_errh:
    if (IDENT(inf_err)) { inf_err = 'ERROR ' &ERRTYPE; }
    if (GT(&FNCLEVEL, inf_level)) { SETEXIT('inf_errh'); freturn; }
    inf_judge = inf_err;
    if (DIFFER(inf_caps)) { inf_judge = inf_judge ' |' inf_capline(); }
    return;
}
function inf_moved_count() { inf_moved_count = inf_moved; return; }
function check(inf_batch, inf_cmd, inf_base) inf_line, inf_want, inf_got, inf_count, inf_differ, inf_xyz {
    if (~INPUT(.inf_expr, 7, inf_batch)) { OUTPUT = 'infinite_snobol4: the batch file ' inf_batch ' does not open'; freturn; }
    if (~INPUT(.inf_oracle, 8, '!*' inf_cmd ' inf_eval.sno < ' inf_batch)) {
        OUTPUT = 'infinite_snobol4: the SPITBOL child does not start: ' inf_cmd ' inf_eval.sno';
        freturn;
    }
    inf_count = 0;
    inf_differ = 0;
    inf_moved = 0;
    inf_caps = '';
    while (inf_line = inf_expr) {
        &TRIM = 0;
        if (~(inf_want = inf_oracle)) {
            &TRIM = 1;
            OUTPUT = 'infinite_snobol4: the SPITBOL child answered fewer lines than the batch holds, at line ' (inf_base + inf_count + 1);
            freturn;
        }
        &TRIM = 1;
        inf_count = inf_count + 1;
        if (inf_want ? ARB ' X=' REM . inf_xyz) { if (DIFFER(inf_xyz, '- Y=- Z=-')) { inf_moved = inf_moved + 1; } }
        inf_capnull();
        inf_got = inf_judge(inf_line);
        if (DIFFER(inf_got, inf_want)) {
            OUTPUT = 'DIFF ' (inf_base + inf_count) '  ' inf_line '  spitbol: ' inf_want '  scrip: ' inf_got;
            inf_differ = inf_differ + 1;
        }
    }
    if (inf_oracle) { OUTPUT = 'infinite_snobol4: the SPITBOL child answered more lines than the batch holds'; freturn; }
    ENDFILE(7);
    ENDFILE(8);
    check = inf_differ;
    return;
}
function inf_setarg(inf_arg) inf_key, inf_val {
    if (~(inf_arg ? BREAK('=') . inf_key '=' REM . inf_val)) { freturn; }
    // kind=stmt is the CODE road (step 11), which needs a direct goto Snocone does not spell: the SCRIPtix road refuses it (R3)
    if (IDENT(inf_key, 'kind') IDENT(inf_val, 'stmt')) { OUTPUT = 'infinite_snobol4: kind=stmt is the CODE road of inf_eval.sno, which the SCRIPtix road does not take'; freturn; }
    if (IDENT(inf_key, 'batch')) {
        if (INTEGER(inf_val) GT(inf_val, 0)) { inf_bsize = inf_val; return; }
        freturn;
    }
    if (IDENT(inf_key, 'sbl')) { inf_sbl = inf_val; return; }
    if (inf_opt(inf_key, inf_val)) { return; }
    freturn;
}
function inf_readargs() inf_index, inf_arg {
    inf_index = HOST(3);
    while (inf_arg = HOST(2, inf_index)) {
        inf_index = inf_index + 1;
        if (~inf_setarg(inf_arg)) {
            OUTPUT = 'infinite_snobol4: an argument is batch=N, sbl=COMMAND or a generator word key=value, not ' inf_arg;
            freturn;
        }
    }
    return;
}
```

```Icon
global check, inf_moved_count
# The Icon section drives: drive(bsize, sbl), called by the Snocone section's last statement once the arguments are read,
# loops batch after batch -- inf_batch writes the next expressions to inf_batch.txt from one generator held in a co-expression,
# and the Snocone section's check() evaluates them against the SPITBOL child and returns how many differ. One line per batch, a
# total at the end; a SCRIP that agrees with SPITBOL prints nothing else.
global tokens, limit, leaves, subjects, pleaves, opt, gen, nbatch, closed, caps, given, subj_chars, scope
procedure inf_variables()
    return ["a", "b", "c", "d", "e", "i", "j", "k", "l", "m", "n", "o", "p", "q", "r", "s", "t", "u", "v", "w", "x", "y", "z",
            "$r", "$s", "$x", ".i", "a[1]", "a[2]", "a[10]", "a[26]", "t['a']", "t['b']", "t[0]", "t[3]", "t[r]", "t[s]",
            "f(i)", "f(l)", "g(i)", "g(l)", "h(i)", "h(l)", "$g(l)", "$h(i)", "APPLY(x, i)", "APPLY(y, s)", "APPLY(z, r)", "EVAL(e)"];
end
procedure inf_pattern_variables()
    return ["p", "q", "u", "v", "w", "*p", "f(i)", "*f(l)"];
end
procedure c_alpha()
    return &lcase || &digits;
end
procedure c_caps()
    return ["X", "Y", "Z", "h(0)", "$g(1)"];
end
procedure c_pool()
    if \subj_chars & *subj_chars > 0 then return subj_chars;
    return c_alpha();
end
procedure c_lit(n)
    local s;
    s := "";
    every 1 to n do s ||:= ?c_pool();
    return s;
end
procedure c_run(n)
    local s, i, p;
    p := subj_chars;
    if /p | *p < n | ?10 > 6 then return c_lit(n);
    i := ?(*p - n + 1);
    return p[i:i + n];
end
procedure c_bal(d)
    local s, i, al;
    al := c_alpha();
    s := "";
    every 1 to ?3 do
        if ?10 <= 6 | d <= 0 then s ||:= ?al
        else { i := ?3; s ||:= "([{"[i] || c_bal(d - 1) || ")]}"[i]; };
    return s;
end
procedure c_digit()
    return string(?10 - 1);
end
procedure c_char()
    return ?c_alpha();
end
procedure c_int()
    return ?"bcdefghijk";
end
procedure c_ring()
    return ?"lmnopqrst";
end
procedure c_patc()
    return ?"vwxyz";
end
procedure c_cap()
    return ?"XYZ";
end
procedure c_index()
    local r;
    r := ?100;
    return ( (r <= 50, c_digit())
           | (r <= 75, c_int())
           | (r <= 85, "u[" || c_cap() || "]")
           | (r <= 92, "u['" || c_char() || "']")
           | ("u[g(" || c_digit() || ")]")
           );
end
procedure c_elem()
    local r;
    r := ?100;
    return ( (r <= 75, "a[" || c_index() || "]")
           | (r <= 90, "ITEM(a, " || c_index() || ")")
           | ("ITEM($a[0], " || c_index() || ")")
           );
end
procedure c_value(d)
    local r;
    if scope >= 3 & (/d | \d < 2) & ?100 <= 35 then return c_builtin(d);
    if scope >= 6 & (/d | \d < 2) & ?100 <= 30 then return c_unary(d);
    if scope >= 7 & (/d | \d < 2) & ?100 <= 35 then return c_numfun(d);
    if scope >= 9 & (/d | \d < 2) & ?100 <= 40 then return c_aggr(d);
    if scope >= 10 & (/d | \d < 2) & ?100 <= 85 then return c_opsyn(d);
    if scope >= 12 & (/d | \d < 2) & ?100 <= 50 then return c_data(d);
    r := ?100;
    return ( (r <= 22, c_elem())
           | (r <= 34, c_int())
           | (r <= 42, c_ring())
           | (r <= 50, "$" || c_ring())
           | (r <= 55, "$$" || c_ring())
           | (r <= 65, c_cap())
           | (r <= 70, "$" || c_cap())
           | (r <= 76, "u[" || c_elem() || "]")
           | (r <= 80, "u['" || c_char() || "']")
           | (r <= 84, "f(" || c_index() || ")")
           | (r <= 88, "g(" || c_index() || ")")
           | (r <= 91, "h(" || c_index() || ")")
           | (r <= 94, "$g(" || c_index() || ")")
           | (r <= 96, "$h(" || c_index() || ")")
           | (r <= 98, c_patc())
           | ("APPLY('f', " || c_index() || ")")
           );
end
procedure c_pvalue()
    local r;
    r := ?100;
    return ( (r <= 35, c_patc())
           | (r <= 55, "*" || c_patc())
           | (r <= 60, "*" || c_cap())
           | (r <= 65, "*$" || c_cap())
           | (r <= 72, "*" || c_elem())
           | (r <= 82, "f(" || string(20 + ?5) || ")")
           | (r <= 88, "*f(" || c_index() || ")")
           | (r <= 91, "*$g(" || c_index() || ")")
           | (r <= 97, c_elem())
           | (c_cap())
           );
end
procedure c_str()
    local r;
    r := ?100;
    return "'" || ( (r <= 40, c_run(1)) | (r <= 70, c_run(2)) | (r <= 78, c_run(3)) | (r <= 86, ?["()", "[]", "{}", "(", ")"]) | (r <= 92, "") | c_bal(1) ) || "'";
end
procedure c_subjstr()
    local r;
    r := ?100;
    return "'" || ( (r <= 30, c_lit(3 + ?5)) | (r <= 75, c_bal(3)) | (r <= 85, c_lit(1 + ?2)) | (r <= 90, "") | c_bal(4) ) || "'";
end
procedure c_subj()
    local r, s;
    if scope >= 3 & ?100 <= 20 then { subj_chars := &null; return c_sfun(); };
    r := ?100;
    subj_chars := &null;
    if r <= 70 then { s := c_subjstr(); subj_chars := s[2:-1]; return s; };
    return ( (r <= 78, c_elem())
           | (r <= 84, c_elem() || " " || c_elem())
           | (r <= 88, c_elem() || " " || c_subjstr())
           | (r <= 92, "$" || c_ring())
           | (r <= 96, "g(" || c_index() || ") f(" || c_index() || ")")
           | (c_ring() || " " || c_elem())
           );
end
procedure c_sarg()
    local r;
    if scope >= 3 & ?100 <= 20 then return c_sbuilt();
    r := ?100;
    return ( (r <= 60, "'" || c_lit(1 + ?4) || "'")
           | (r <= 70, ?["'()'", "'[]'", "'{}'", "'([{'", "')]}'", "'([{)]}'"])
           | (r <= 82, c_elem())
           | (r <= 86, c_cap())
           | (r <= 90, "*" || c_cap())
           | (r <= 93, "*$" || c_cap())
           | (r <= 96, "g(" || c_index() || ")")
           | ("$" || c_ring())
           );
end
procedure c_prim()
    local r;
    if scope >= 3 & ?100 <= 25 then return ( (?4 = 1, "DUPL(" || c_dpat() || ", " || string(?4 - 1) || ")") | (c_pred() || " " || c_prim()) );
    r := ?100;
    return ( (r <= 40, ?["ANY", "NOTANY", "SPAN", "BREAK", "BREAKX"] || "(" || c_sarg() || ")")
           | (r <= 62, ?["POS", "RPOS", "LEN", "TAB", "RTAB"] || "(" || c_parg() || ")")
           | (r <= 74, ?["ARB", "BAL", "REM", "FAIL", "FENCE", "ABORT", "ARB", "BAL", "REM"])
           | (r <= 84, c_str())
           | (r <= 91, c_elem())
           | c_pvalue()
           );
end
# STEP 3, value-builtins (scope >= 3): the string builtins, the predicates and the conversions as values (c_value), as subjects (c_subj),
# as character-set arguments built from pool strings (c_sarg), and in patterns: a predicate as a guard before a primitive, DUPL of a
# pattern (c_prim). A predicate returns the null string or fails, so as a guard it decides whether the pattern is built at all. Nesting
# stops at two levels (d), and DUPL repeats a pattern at most three times, so ARB and BAL repeated stay far from a combinatorial hang.
procedure c_builtin(d)
    return ( (?100 <= 55, c_sfun(d)) | c_pred(d) );
end
procedure c_barg(d)
    local r;
    r := ?100;
    return ( (r <= 70, c_value(d)) | c_str() );
end
procedure c_narg(d)
    local r;
    r := ?100;
    return ( (r <= 50, c_index()) | (r <= 75, c_int()) | (r <= 85, "SIZE(" || c_barg(d) || ")") | c_value(d) );
end
procedure c_sfun(d)
    local b, n, k;
    n := 1 + (\d | 0);
    b := ?["SIZE", "DUPL", "REPLACE", "REVERSE", "TRIM", "SUBSTR", "LPAD", "RPAD", "CHAR", "CONVERT", "DATATYPE"];
    if b == ("SIZE" | "REVERSE" | "TRIM" | "DATATYPE") then return b || "(" || c_barg(n) || ")";
    if b == "DUPL" then return b || "(" || c_barg(n) || ", " || c_narg(n) || ")";
    if b == "SUBSTR" then return b || "(" || c_barg(n) || ", " || c_narg(n) || ((?2 = 1, ", " || c_narg(n)) | "") || ")";
    if b == ("LPAD" | "RPAD") then return b || "(" || c_barg(n) || ", " || c_narg(n) || ((?2 = 1, ", '" || c_char() || "'") | "") || ")";
    if b == "CHAR" then return b || "(" || ((?2 = 1, c_narg(n)) | string(31 + ?96)) || ")";
    if b == "CONVERT" then return b || "(" || c_barg(n) || ", '" || ?["STRING", "INTEGER", "REAL", "PATTERN", "NAME", "EXPRESSION"] || "')";
    k := 1 + ?3;
    return b || "(" || c_barg(n) || ", " || ( (?4 = 1, ?["&LCASE, &UCASE", "&UCASE, &LCASE"])
                                            | (?3 = 1, "'" || c_lit(k) || "', '" || c_lit(1 + ?3) || "'")
                                            | ("'" || c_lit(k) || "', '" || c_lit(k) || "'") ) || ")";
end
procedure c_pred(d)
    local p, n;
    n := 1 + (\d | 0);
    p := ?["IDENT", "DIFFER", "EQ", "NE", "LT", "LE", "GT", "GE", "LEQ", "LNE", "LLT", "LLE", "LGT", "LGE", "INTEGER"];
    if p == ("IDENT" | "DIFFER") & ?4 = 1 then return p || "(" || c_barg(n) || ")";
    if p == "INTEGER" then return p || "(" || ((?2 = 1, c_narg(n)) | c_barg(n)) || ")";
    if p == ("EQ" | "NE" | "LT" | "LE" | "GT" | "GE") then return p || "(" || c_narg(n) || ", " || c_narg(n) || ")";
    return p || "(" || c_barg(n) || ", " || c_barg(n) || ")";
end
procedure c_sbuilt()
    local s, k;
    s := "'" || c_lit(1 + ?4) || "'";
    k := ?4;
    return ( (k = 1, "REVERSE(" || s || ")")
           | (k = 2, "DUPL(" || s || ", " || string(?3) || ")")
           | (k = 3, "SUBSTR(" || s || ", " || string(?3) || ")")
           | ("REPLACE(" || s || ", '" || c_char() || "', '" || c_char() || "')")
           );
end
procedure c_dpat()
    local r;
    r := ?100;
    return ( (r <= 40, ?["ANY", "SPAN", "BREAK", "NOTANY"] || "('" || c_lit(1 + ?2) || "')")
           | (r <= 70, ?["LEN", "POS", "TAB"] || "(" || c_parg() || ")")
           | (r <= 85, "*" || c_patc())
           | ?["ARB", "BAL", "REM", "FENCE"]
           );
end
# STEP 4, cursor-and-deferred-args (scope >= 4): the cursor assigned into a capital, @X, @h(n) or @$g(n), as a pattern element (r_pelem);
# the argument of LEN POS RPOS TAB RTAB deferred, *b, *(b + c), *u[...], *f(n) or *X, which is evaluated at match time and may be no
# integer there (CEO-1917's class), or a negative or long one (c_parg, which is c_index below scope 4).
procedure c_at()
    local r;
    r := ?100;
    return "@" || ( (r <= 50, c_cap()) | (r <= 80, "h(" || c_index() || ")") | ("$g(" || c_index() || ")") );
end
procedure c_parg()
    local r;
    if scope >= 4 & ?100 <= 40 then {
        r := ?100;
        return ( (r <= 20, "*" || c_int())
               | (r <= 35, "*(" || c_int() || " + " || c_int() || ")")
               | (r <= 45, "*u['" || c_char() || "']")
               | (r <= 55, "*u[" || c_cap() || "]")
               | (r <= 70, "*f(" || c_index() || ")")
               | (r <= 80, "*" || c_cap())
               | (r <= 90, "-" || c_int())
               | ?["36", "99"]
               );
    };
    return c_index();
end
# STEP 5, replacement-into-a-capital (scope >= 5, the closed world's match walk): a test may assign only to a capital, which both sides
# null before every test, so no test changes a later one (the design's R2). Through EVAL a replacement needs its subject to be a name
# standing alone, so the replacing shapes embed the match: (W = subject) (W ? pattern = replacement) W, the same after (W = V = subject)
# with V last, and the embedded match's value alone; one in ten is the statement shape (W = subject) W ? pattern = replacement, whose
# subject is a concatenation, so it reads error 212 on every engine that agrees with sbl.
procedure c_replace()
    local w, v, subj, pat, repl, k;
    w := ?"ABCDEFGHIJKLMNOPQRSTUVW";
    v := ?"ABCDEFGHIJKLMNOPQRSTUVW";
    subj := r_subject();
    pat := if ?100 <= 50 then r_token(?["'" || c_char() || "'", "'" || c_run(1 + ?2) || "'", c_patc(), "*" || c_patc(), c_cap()]) else r_palt();
    repl := "'" || c_lit(?3 - 1) || "'";
    k := ?100;
    return ( (k <= 40, r_token("(" || w || " = ") || subj || r_token(") (" || w || " ? ") || pat || r_token(" = " || repl || ") " || w))
           | (k <= 75, r_token("(" || w || " = " || v || " = ") || subj || r_token(") (" || w || " ? ") || pat || r_token(" = " || repl || ") " || v))
           | (k <= 90, r_token("(" || w || " = ") || subj || r_token(") (" || w || " ? ") || pat || r_token(" = " || repl || ")"))
           | (r_token("(" || w || " = ") || subj || r_token(") " || w || " ? ") || pat || r_token(" = " || repl))
           );
end
# STEP 6, unary-operators (scope >= 6): the negation ~ and the interrogation ? of a value, the name of a capital, of an element and of an
# indirect capital (.X, .a[i], .$g(n)), the indirection through a string literal ($'c'), SPITBOL's alternative evaluation (value, value),
# whose operands are half the time plain cells so that one may fail (a[99]) and the next answer; and ~(subject ? pattern) and
# ?(subject ? pattern) as whole tests of the closed world's match walk.
procedure c_unary(d)
    local r, n;
    n := 1 + (\d | 0);
    r := ?100;
    return ( (r <= 13, "~" || c_value(n))
           | (r <= 21, "?" || c_value(n))
           | (r <= 31, "." || c_cap())
           | (r <= 46, ".a[" || c_index() || "]")
           | (r <= 51, ".$g(" || c_index() || ")")
           | (r <= 71, "$'" || c_char() || "'")
           | ("(" || c_alt(n) || ", " || c_alt(n) || ")")
           );
end
procedure c_alt(d)
    local r;
    r := ?100;
    return ( (r <= 50, c_value(d))
           | (r <= 60, c_int())
           | (r <= 70, "$" || c_ring())
           | (r <= 80, c_cap())
           | (r <= 90, "a[" || c_digit() || "]")
           | ("a[" || ?["36", "99", "-1"] || "]")
           );
end
# STEP 7, arithmetic-closed-world (scope >= 7): reals (0. 1.5 2.0E1 -0.5 1E300), the largest integer and the most negative one, quoted
# digits, division by k (0), powers of small cells and mixed real and integer arithmetic as leaves of the expression walk (c_num), and
# REMDR CHOP REAL INTEGER ATAN COS SIN TAN EXP LN SQRT as values (c_numfun); a real renders as SPITBOL writes it.
procedure c_real()
    return ?["0.", "1.5", "2.0E1", "-0.5", "1E300"];
end
procedure c_num()
    local r;
    r := ?100;
    return ( (r <= 22, c_real())
           | (r <= 32, ?["9223372036854775807", "(-9223372036854775807 - 1)"])
           | (r <= 44, "'" || c_digit() || ((?2 = 1, c_digit()) | "") || "'")
           | (r <= 50, "(" || c_int() || " / k)")
           | (r <= 56, "(" || c_int() || " ** " || ?"bcd" || ")")
           | (r <= 64, "(" || c_real() || " " || ?["+", "-", "*", "/"] || " " || c_int() || ")")
           | c_numfun()
           );
end
procedure c_numfun(d)
    local f, n;
    n := 1 + (\d | 0);
    f := ?["REMDR", "CHOP", "REAL", "INTEGER", "ATAN", "COS", "SIN", "TAN", "EXP", "LN", "SQRT"];
    if f == "REMDR" then return f || "(" || c_narg(n) || ", " || c_narg(n) || ")";
    return f || "(" || c_rarg(n) || ")";
end
procedure c_rarg(d)
    local r;
    r := ?100;
    return ( (r <= 40, c_real()) | (r <= 70, c_narg(d)) | (r <= 85, "'" || c_digit() || "'") | c_value(d) );
end
# STEP 9, aggregates-rendered (scope >= 9): arrays and tables as values (c_value) and as leaves of the expression walk (r_leaf), which
# inf_render renders by what they hold (both spellings): ARRAY(n), ARRAY('0:2') and its kin, two-dimensional ones among them, with or
# without an initial value; TABLE(); COPY of a, of u or of a value; SORT and RSORT of u, of a, of a copy and of a fresh array or table,
# by key, by value or by a column there is not; PROTOTYPE of an array; CONVERT(u, 'ARRAY') and its kin both ways; and the two-subscript
# reference, a[b, c] on the one-dimensional a and an element of the 36-row array that SORT(u), RSORT(u) or CONVERT(u, 'ARRAY') gives.
# PROTOTYPE of a table is left out: the manual defines it for an array only, and SPITBOL answers the table's count of hash headers.
procedure c_aggr(d)
    local r, n;
    n := 1 + (\d | 0);
    r := ?100;
    return ( (r <= 8, "ARRAY(" || c_index() || ")")
           | (r <= 16, "ARRAY(" || c_proto() || ((?2 = 1, ", " || c_value(n)) | "") || ")")
           | (r <= 28, "TABLE()")
           | (r <= 42, "COPY(" || ((?3 = 1, c_value(n)) | ?["a", "u"]) || ")")
           | (r <= 64, ?["SORT", "RSORT"] || "(" || c_sorted(n) || ")")
           | (r <= 76, "PROTOTYPE(" || c_array() || ")")
           | (r <= 84, "CONVERT(" || ?["u, 'ARRAY'", "u, 'ARRAY'", "SORT(u), 'TABLE'", "a, 'TABLE'", "TABLE(), 'ARRAY'"] || ")")
           | (r <= 92, "a[" || c_sub() || ", " || c_sub() || "]")
           | (?["SORT(u)", "RSORT(u)", "CONVERT(u, 'ARRAY')"] || "[" || c_sub() || ", " || ?["1", "2", "1", "2", "3"] || "]")
           );
end
procedure c_proto()
    return ?["'0:2'", "'0:2'", "'1:3'", "'-1:1'", "'2,2'", "'0:1,2'", "'3,2'"];
end
procedure c_sub()
    return (?2 = 1, c_int()) | c_digit();
end
procedure c_sorted(d)
    local r;
    r := ?100;
    return ( (r <= 30, "u" || ((?2 = 1, ", " || ?["1", "2", "0", "3"]) | ""))
           | (r <= 50, "a")
           | (r <= 60, "COPY(a)")
           | (r <= 70, "CONVERT(u, 'ARRAY'), " || ?["1", "2"])
           | (r <= 80, "ARRAY(" || c_proto() || ((?2 = 1, ", " || c_value(d)) | "") || ")")
           | (r <= 85, "TABLE()")
           | c_value(d)
           );
end
procedure c_array()
    local r;
    r := ?100;
    return ( (r <= 25, "a")
           | (r <= 45, ?["SORT(u)", "RSORT(u)", "CONVERT(u, 'ARRAY')"])
           | (r <= 65, "ARRAY(" || c_index() || ")")
           | (r <= 85, "ARRAY(" || c_proto() || ")")
           | ?["COPY(a)", "f(0)"]
           );
end
# STEP 10, opsyn-operators (scope >= 10): the operators the batch's presets define by OPSYN (c_presets), as values: a unary one before
# an index or a value, unspaced as the closed world spells every unary operator; a binary one between a value and a number, spaced and
# in parentheses, whatever function the batch gave it; and ARG of the test's functions and of names that are no program-defined function.
procedure c_opsyn(d)
    local r, n;
    n := 1 + (\d | 0);
    r := ?100;
    return ( (r <= 60, ?"#%!/=|" || ((?2 = 1, c_index()) | c_value(n)))
           | (r <= 93, "(" || c_barg(n) || " " || ?"&@#%~" || " " || c_narg(n) || ")")
           | ("ARG(" || ?["'f'", "'g'", "'h'", "'f'", "'SIZE'", "'#'"] || ", " || ?["1", "1", "0", "2"] || ")")
           );
end
# STEP 11, the-code-road (kind=stmt, scope >= 11): a test is one to three statements that inf_eval.sno compiles by CODE and enters by a
# direct goto, spelt as SPITBOL reads the text of CODE, whose column one is the label field at its start and after every semicolon: an
# unlabeled statement begins with a blank, a labeled one with its label inf_L1..inf_L3; a goto names only a later statement's label,
# inf_ok or inf_no, so every path through a test, and through the older tests whose labels it may reach, ends; the last statement leaves
# by :S(inf_ok)F(inf_no), and an END may follow it, which ends the text's compilation. The statements assign only capitals (R2): an
# assignment, a match with or without ?, a replacement into a capital, a function a capital names defined by DEFINE and called, and a
# CODE as a value or as the operand of a direct goto, whose own text leaves by inf_ok or inf_no.
procedure r_stmt()
    local n, i, s, w, f, v;
    limit := 3 * limit;
    if ?100 <= 15 then {
        f := ?"QRSTUVW";
        w := ?"ABCDEFGHIJKLMNOP";
        v := r_token(s_value());
        return ( (?2 = 1, "inf_L1 ") | " " ) || "DEFINE('" || f || "()') :(inf_L2);" || f || " " || f || " = " || v ||
               ?[" :(RETURN)", " :S(RETURN)F(FRETURN)"] || ";inf_L2 " || w || " = " || f || "() :S(inf_ok)F(inf_no)";
    };
    n := ?3;
    s := "";
    every i := 1 to n do {
        s ||:= (if i > 1 then ";" else "") || ((?2 = 1, "inf_L" || i) | "") || " " || s_body();
        if i = n | not r_room(3) then { s ||:= " :S(inf_ok)F(inf_no)"; break; };
        s ||:= s_goto(i, n);
    };
    if ?100 <= 8 then s ||:= ";END";
    return s;
end
procedure s_value()
    local r;
    r := ?100;
    return ( (r <= 40, c_value()) | (r <= 65, c_subj()) | (r <= 92, r_match()) | ("CODE(\" " || s_inner() || "\")") );
end
procedure s_inner()
    return ?"ABCDEFGHIJKLMNOP" || " = " || ?["'" || c_lit(1 + ?2) || "'", c_int(), c_cap(), "a[" || c_digit() || "]"] || " :S(inf_ok)F(inf_no)";
end
procedure s_body()
    local r, w;
    if scope >= 12 & ?100 <= 15 then {
        w := ?"ABCDEFGHIJKLMNOPQRSTUVW";
        return w || " = " || c_obj() || "; " || ?["inf_u", "inf_v"] || "(" || w || ") = " || s_value();
    };
    r := ?100;
    w := ?"ABCDEFGHIJKLMNOPQRSTUVW";
    return ( (r <= 40, w || " = " || s_value())
           | (r <= 58, r_subject() || r_token(" ? ") || r_palt())
           | (r <= 68, w || " " || r_palt())
           | (r <= 85, w || " ? " || r_palt() || " = '" || c_lit(?3 - 1) || "'")
           | (w || " " || r_palt() || " = '" || c_lit(?3 - 1) || "'")
           );
end
procedure s_goto(i, n)
    local r;
    r := ?100;
    return ( (r <= 25, "")
           | (r <= 42, " :S(" || s_target(i, n) || ")")
           | (r <= 59, " :F(" || s_target(i, n) || ")")
           | (r <= 74, " :(" || s_target(i, n) || ")")
           | (r <= 86, " :S(" || s_target(i, n) || ")F(" || s_target(i, n) || ")")
           | (r <= 93, " :<" || c_cap() || ">")
           | (" :<CODE(\" " || s_inner() || "\")>")
           );
end
procedure s_target(i, n)
    return ?["inf_ok", "inf_no", "inf_L" || (i + ?(n - i))];
end
# STEP 12, data-types (scope >= 12): the program-defined types the presets define (inf_pt(inf_u,inf_v), inf_pair(inf_u,inf_v),
# inf_cell(inf_u)) as values: an object made with its fields given or not, a field of one or of a value that is none (41), the name of a
# field (.inf_u(...)), DATATYPE of an object, and LOCAL of the test's functions; under the CODE road a field is an assignment target
# (s_body: W = inf_pt(...); inf_u(W) = value), assigning only through a capital the test made the object in, as R2 has it.
procedure c_data(d)
    local r, n;
    n := 1 + (\d | 0);
    r := ?100;
    return ( (r <= 35, ?["inf_u", "inf_v"] || "(" || c_obj(n) || ")")
           | (r <= 48, "DATATYPE(" || c_obj(n) || ")")
           | (r <= 60, "." || ?["inf_u", "inf_v"] || "(" || c_obj(n) || ")")
           | (r <= 72, c_obj(n))
           | (r <= 82, ?["inf_u", "inf_v"] || "(" || c_value(n) || ")")
           | ("LOCAL(" || ?["'f'", "'g'", "'h'", "'f'", "'inf_pt'"] || ", " || ?["1", "1", "0", "2"] || ")")
           );
end
procedure c_obj(d)
    local r;
    r := ?100;
    return ( (r <= 45, "inf_pt(" || c_value(d) || ", " || c_value(d) || ")")
           | (r <= 70, "inf_pair(" || c_value(d) || ", " || c_value(d) || ")")
           | (r <= 85, "inf_cell(" || c_value(d) || ")")
           | ?["inf_pt()", "inf_pt(" || c_int() || ")", "inf_cell()"]
           );
end
procedure c_presets()
    local l, x, n;
    l := ["(A = B = C = D = E = F = G = H = I = J = K = L = M = N = O = P = Q = R = S = T = U = V = W = X = Y = Z = '')", "(inf_caps = 1)",
          "(a = ARRAY('0:35'))"];
    n := 0;
    every x := !(&lcase || &digits) do { put(l, "(a[" || n || "] = '" || x || "')"); n +:= 1; };
    n := 1;
    every x := !"bcdefghij" do { put(l, "(" || x || " = " || n || ")"); n +:= 1; };
    put(l, "(k = 0)");
    every x := 12 to 19 do put(l, "(" || &lcase[x] || " = '" || &lcase[x + 1] || "')");
    put(l, "(t = 'l')");
    put(l, "(u = TABLE())");
    n := 0;
    every x := !(&lcase || &digits) do { put(l, "(u['" || x || "'] = " || n || ")"); n +:= 1; };
    every put(l, !["(v = LEN(1) $ X)", "(w = ANY('bcd') . Y)", "(x = *$l)", "(y = BREAK('n') $ Z)", "(z = POS(0) *v *w)"]);
    # STEP 8, anchor-fullscan-batches (scope >= 8): z becomes a right-recursive pattern, which SPITBOL answers at once (measured: nested
    # parentheses, under ARB and ARBNO), and the batch runs anchored or not and in fullscan or quickscan mode, drawn from the batch's seed
    # by arithmetic so that no random number the tests draw is taken
    if scope >= 8 then {
        l[-1] := "(z = '(' *z ')' | ANY(&LCASE))";
        n := integer(opt["seed"]) + (\nbatch | 1);
        put(l, "(&ANCHOR = " || n % 2 || ")");
        put(l, "(&FULLSCAN = " || (n / 2) % 2 || ")");
    };
    # STEP 10, opsyn-operators (scope >= 10): the operators SPITBOL leaves undefined are defined by OPSYN for the batch, the unary
    # # % ! / = | over f g h SIZE REVERSE TRIM CHAR and the binary & @ # % ~ over REMDR DUPL LGT LPAD RPAD, each batch a rotation drawn
    # from its seed by arithmetic, as step 8's keywords are; every closed-world batch defines all eleven, so the Snocone evaluator, which
    # outlives a batch, starts each one with the same definitions as the SPITBOL child
    if scope >= 10 then {
        n := integer(opt["seed"]) + (\nbatch | 1);
        every x := 1 to 6 do
            put(l, "(OPSYN('" || "#%!/=|"[x] || "', '" || ["f", "g", "h", "SIZE", "REVERSE", "TRIM", "CHAR"][(x + n) % 7 + 1] || "', 1))");
        every x := 1 to 5 do
            put(l, "(OPSYN('" || "&@#%~"[x] || "', '" || ["REMDR", "DUPL", "LGT", "LPAD", "RPAD"][(x + n) % 5 + 1] || "', 2))");
    };
    # STEP 12, data-types (scope >= 12): three program-defined types, the design's inf_pt and two that share its field names (a field
    # function serves every type that has the field); every batch defines them, which redefines them unchanged on the Snocone side
    if scope >= 12 then
        every put(l, !["(DATA('inf_pt(inf_u,inf_v)'))", "(DATA('inf_pair(inf_u,inf_v)'))", "(DATA('inf_cell(inf_u)'))"]);
    return l;
end
procedure inf_presets(variant)
    local l, x;
    if variant = 3 then return c_presets();
    l := ["(i = 0)", "(j = 1)", "(k = -1)", "(l = 10)", "(m = -9223372036854775807 - 1)", "(n = 9223372036854775807)",
          "(b = 0.5)", "(c = -2.0)", "(d = 1.0E10)", "(r = 'b')", "(s = 'a')", "(o = '')",
          "(p = 'a' | 'b')", "(q = SPAN('abc'))", "(u = ARB 'c')", "(v = FENCE(LEN(1)))", "(w = BREAK('c') . r)",
          "(e = *(i + j))", "(x = 'f')", "(y = 'g')", "(z = 'h')"];
    if variant = 1 then {
        put(l, "(a = ARRAY(26))");
        every x := 1 to 26 do put(l, "(a[" || x || "] = '" || &lcase[x] || "')");
        put(l, "(t = TABLE())");
        every x := !&lcase do put(l, "(t['" || x || "'] = '" || x || "')");
    } else {
        put(l, "(a = ARRAY(10))");
        every x := 1 to 10 do put(l, "(a[" || x || "] = " || x || ")");
        put(l, "(t = TABLE())");
        every x := 0 to 9 do put(l, "(t[" || x || "] = " || x || ")");
    };
    return l;
end
procedure inf_integers()
    return ["0", "1", "2", "10"];
end
procedure inf_reals()
    return ["0.0", "1.5", "1.1", "2.0"];
end
procedure inf_strings()
    return ["''", "'a'", "'ab'", "'abc'", "'0'", "'1'", "'1.1'", "'x'", "'y'", "'z'", "'(matched [things])'", "'('", "')'",
            "'['", "']'", "\"b\""];
end
procedure inf_keywords()
    local l, k;
    l := [];
    every k := !["ABEND", "ABORT", "ALPHABET", "ANCHOR", "ARB", "BAL", "CASE", "CODE", "COMPARE", "DUMP", "ERRLIMIT", "ERRTEXT",
                 "ERRTYPE", "FAIL", "FENCE", "FILE", "FNCLEVEL", "FTRACE", "FULLSCAN", "INPUT", "LASTFILE", "LASTLINE", "LASTNO",
                 "LCASE", "LINE", "MAXLNGTH", "OUTPUT", "PROFILE", "REM", "RTNTYPE", "STCOUNT", "STLIMIT", "STNO", "SUCCEED",
                 "TRACE", "TRIM", "UCASE"] do put(l, "&" || k);
    return l;
end
procedure inf_patterns()
    local l, f, a;
    l := ["ARB", "BAL", "REM", "FAIL", "FENCE", "ABORT", "SUCCEED"];
    every f := !["ANY", "NOTANY", "SPAN", "BREAK", "BREAKX"] do
        every a := !["'a'", "'ab'", "''"] do put(l, f || "(" || a || ")");
    every f := !["POS", "RPOS", "LEN", "TAB", "RTAB"] do
        every a := !["0", "1", "2"] do put(l, f || "(" || a || ")");
    every f := !["ARBNO", "FENCE"] do
        every a := !["'a'", "LEN(1)", "'a' | 'b'"] do put(l, f || "(" || a || ")");
    return l;
end
procedure inf_calc_patterns()
    local l, f, a;
    l := [];
    every f := !["ANY", "NOTANY", "SPAN", "BREAK", "BREAKX"] do
        every a := !["'+-'", "'*/'", "'xyz'", "'0123456789'", "'()'"] do put(l, f || "(" || a || ")");
    every f := !["POS", "RPOS", "LEN", "TAB", "RTAB"] do put(l, f || "(3)");
    return l ||| ["'x'", "'+'", "'('", "')'", "'1'", "''"];
end
procedure inf_exclusions()
    return ["SUCCEED", " ** &STLIMIT", " ^ &STLIMIT", " ! &STLIMIT", "&LINE", "&LASTLINE", "&FILE", "&LASTFILE", "&STNO",
            "&LASTNO", "&STCOUNT", "&FNCLEVEL", "&RTNTYPE",
            "! n", "!n", "** n", "**n", "^ n", "^n"];
end
procedure inf_excluded(e)
    return find(!inf_exclusions(), e);
end
# a power and the largest integer in one test: 1 ** 9223372036854775807 multiplies 2^63 times in SPITBOL and never answers, as ** n
# (inf_exclude.tsv); the closed world spells the integer as a literal from scope 7, so there the test is not emitted at all
procedure inf_big_power(e)
    return find("9223372036854775807", e) & find(" ** " | " ^ " | " ! ", e);
end
# CONVERT to EXPRESSION of a text with an interior colon, inside EVAL: sbl, stock upstream as well as the fork, succeeds where it should
# fail and corrupts the values that follow (an oracle defect, the ceo's CEO-2010, inf_exclude.tsv); PROTOTYPE is the generator's only
# source of a colon or a semicolon in a text (from scope 9), so from scope 9 no test holds both
procedure inf_convert_prototype(e)
    return find("'EXPRESSION')", e) & find("PROTOTYPE(", e);
end
procedure r_token(s)
    tokens +:= 1;
    return s;
end
procedure r_room(n)
    return tokens + n <= limit;
end
procedure r_bin(s)
    if \closed then return r_token(" " || s || " ");
    return r_token(?[" " || s || " ", s || " ", " " || s, s]);
end
procedure r_un(s)
    if \closed then return r_token(s);
    return r_token(?[s, s || " "]);
end
procedure r_match()
    local r;
    r := ?100;
    return ( (r <= 40 | not r_room(4), r_alt())
           | (r <= 80, r_token(?subjects) || r_bin("?") || r_alt())
           | (r_alt() || r_bin("?") || r_alt())
           );
end
procedure r_alt()
    local r;
    r := ?100;
    return ( (r <= 75 | not r_room(4), r_cat())
           | (r_cat() || r_bin("|") || r_alt())
           );
end
procedure r_cat()
    local r;
    r := ?100;
    return ( (r <= 70 | not r_room(4), r_add())
           | (r_add() || r_token(" ") || r_cat())
           );
end
procedure r_add()
    local r;
    r := ?100;
    return ( (r <= 75 | not r_room(4), r_mul())
           | (r <= 88, r_mul() || r_bin("+") || r_add())
           | (r_mul() || r_bin("-") || r_add())
           );
end
procedure r_mul()
    local r;
    r := ?100;
    return ( (r <= 75 | not r_room(4), r_exp())
           | (r <= 88, r_exp() || r_bin("*") || r_mul())
           | (r_exp() || r_bin("/") || r_mul())
           );
end
procedure r_exp()
    local r;
    r := ?100;
    return ( (r <= 85 | not r_room(4), r_unary())
           | (r <= 92, r_unary() || r_bin("**") || r_exp())
           | (r <= 96, r_unary() || r_bin("^") || r_exp())
           | (r_unary() || r_bin("!") || r_exp())
           );
end
procedure r_unary()
    local r;
    r := ?100;
    return ( (r <= 85 | not r_room(3), r_primary())
           | (r_un(?"-+*") || r_unary())
           );
end
procedure r_leaf()
    local r;
    if /closed then return ?leaves;
    if scope >= 7 & ?100 <= 35 then return c_num();
    if scope >= 9 & ?100 <= 15 then return c_aggr();
    if scope >= 10 & ?100 <= 35 then return c_opsyn();
    if scope >= 12 & ?100 <= 25 then return c_data();
    r := ?100;
    return ( (r <= 60, c_value()) | (r <= 75, c_str()) | (r <= 85, c_digit()) | (r <= 92, c_prim()) | ?leaves );
end
procedure r_primary()
    local r;
    r := ?100;
    return ( (r <= 50 | not r_room(3), r_token(r_leaf()))
           | (r_token("(") || r_match() || r_token(")"))
           );
end
procedure r_element()
    local r;
    r := ?100;
    return ( (r <= 20, "x")
           | (r <= 40, "y")
           | (r <= 60, "z")
           | (r <= 80, string(?100))
           | ("(" || r_expression() || ")")
           );
end
procedure r_factor()
    local r;
    r := ?100;
    return ( (r <= 80, r_element())
           | (r <= 90, "+" || r_factor())
           | ("-" || r_factor())
           );
end
procedure r_term()
    local r;
    r := ?100;
    return ( (r <= 70, r_factor())
           | (r <= 85, r_factor() || "*" || r_term())
           | (r_factor() || "/" || r_term())
           );
end
procedure r_expression()
    local r;
    r := ?100;
    return ( (r <= 70, r_term())
           | (r <= 85, r_term() || "+" || r_expression())
           | (r_term() || "-" || r_expression())
           );
end
procedure r_subject()
    local r;
    r := ?100;
    if \closed then return r_token(c_subj());
    subj_chars := &null;
    return ( (r <= 40, r_token(?subjects))
           | r_token("'" || r_expression() || "'")
           );
end
procedure r_palt()
    local r;
    r := ?100;
    return ( (r <= 60 | not r_room(3), r_pcat())
           | (r_pcat() || r_token(" | ") || r_palt())
           );
end
procedure r_pcat()
    local r;
    r := ?100;
    return ( (r <= 55 | not r_room(3), r_pelem())
           | (r_pelem() || r_token(" ") || r_pcat())
           );
end
procedure r_pelem()
    local r;
    r := ?100;
    if \closed then {
        if scope >= 4 & ?100 <= 12 then return r_token(c_at());
        if not r_room(3) | r <= 35 then return r_token(c_prim());
        return ( (r <= 45, r_token("(") || r_palt() || r_token(")"))
               | (r <= 50, r_token("ARBNO(") || r_palt() || r_token(")"))
               | (r <= 55, r_token("FENCE(") || r_palt() || r_token(")"))
               | (r <= 75, r_pelem() || r_bin("$") || r_token(c_cap()))
               | (r <= 90, r_pelem() || r_bin(".") || r_token(c_cap()))
               | (r <= 95, r_pelem() || r_bin(".") || r_token("h(" || c_index() || ")"))
               | (r_pelem() || r_bin("$") || r_token("$g(" || c_index() || ")"))
               );
    };
    return ( (r <= 70 | not r_room(3), r_token(?pleaves))
           | (r <= 80, r_token("(") || r_palt() || r_token(")"))
           | (r <= 90, r_token("ARBNO(") || r_palt() || r_token(")"))
           | (r_token("FENCE(") || r_palt() || r_token(")"))
           );
end
procedure e_token(s)
    suspend (tokens <- tokens + 1, tokens <= limit, s);
end
procedure e_room(n)
    return tokens + n <= limit;
end
procedure e_bin(s)
    if \closed then { suspend e_token(" " || s || " "); fail; };
    suspend e_token(" " || s || " ") | e_token(s || " ") | e_token(" " || s) | e_token(s);
end
procedure e_un(s)
    if \closed then { suspend e_token(s); fail; };
    suspend e_token(s) | e_token(s || " ");
end
procedure e_match()
    suspend (e_room(3), e_token(!subjects) || e_bin("?") || e_alt());
    suspend e_alt() || ("" | (e_room(2), e_bin("?") || e_alt()));
end
procedure e_alt()
    suspend e_cat() || ("" | (e_room(2), e_bin("|") || e_alt()));
end
procedure e_cat()
    suspend e_add() || ("" | (e_room(2), e_token(" ") || e_cat()));
end
procedure e_add()
    suspend e_mul() || ("" | (e_room(2), e_bin("+" | "-") || e_add()));
end
procedure e_mul()
    suspend e_exp() || ("" | (e_room(2), e_bin("*" | "/") || e_mul()));
end
procedure e_exp()
    suspend e_unary() || ("" | (e_room(2), e_bin("**" | "^" | "!") || e_exp()));
end
procedure e_unary()
    suspend e_primary() | (e_room(2), e_un(!"-+*") || e_unary());
end
procedure e_primary()
    suspend ( e_token(!leaves)
            | (e_room(3), e_token("(") || e_match() || e_token(")"))
            );
end
procedure e_element()
    suspend ( e_token("x" | "y" | "z" | "1" | "42")
            | (e_room(3), e_token("(") || e_expression() || e_token(")"))
            );
end
procedure e_factor()
    suspend ( e_element()
            | (e_room(2), e_token("+" | "-") || e_factor())
            );
end
procedure e_term()
    suspend e_factor() || ("" | (e_room(2), e_token("*" | "/") || e_term()));
end
procedure e_expression()
    suspend e_term() || ("" | (e_room(2), e_token("+" | "-") || e_expression()));
end
procedure e_palt()
    suspend e_pcat() || ("" | (e_room(2), e_token(" | ") || e_palt()));
end
procedure e_pcat()
    suspend e_pelem() || ("" | (e_room(2), e_token(" ") || e_pcat()));
end
procedure e_pelem()
    suspend e_token(!pleaves) | (e_room(3), e_token("(" | "ARBNO(" | "FENCE(") || e_palt() || e_token(")"));
end
procedure random_walk(kind, n, lim, seed)
    local e, saved;
    &random := seed;
    saved := leaves;
    if kind == "expr" then leaves := leaves ||| inf_patterns() ||| inf_patterns();
    every 1 to n do {
        repeat {
            tokens := 0;
            limit := lim;
            e := if kind == "expr" then r_match()
                 else if kind == "stmt" then r_stmt()
                 else if \closed & scope >= 5 & ?100 <= 25 then c_replace()
                 else r_subject() || r_token(" ? ") || r_palt();
            if \closed & scope >= 6 & kind == "match" & ?100 <= 15 then e := ?["~(", "?("] || e || ")";
            if tokens <= limit & not inf_excluded(e) & (scope < 7 | not inf_big_power(e)) & (scope < 9 | not inf_convert_prototype(e)) then break;
        };
        suspend e;
    };
    leaves := saved;
end
procedure every_expr(lim)
    local e;
    limit := lim;
    tokens := 0;
    every e := e_match() do
        if not inf_excluded(e) then suspend e;
end
procedure every_match(plim, clim)
    local subj, pats, s, p, e;
    if \closed then { suspend random_walk("match", integer(opt["count"]), integer(opt["limit"]), integer(opt["seed"]) + 1); fail; };
    {
        subj := inf_strings();
        limit := clim;
        tokens := 0;
        every put(subj, "'" || e_expression() || "'");
    };
    pats := [];
    limit := plim;
    tokens := 0;
    every put(pats, e_palt());
    every s := !subj do
        every p := !pats do {
            e := s || " ? " || p;
            if not inf_excluded(e) then suspend e;
        };
end
procedure inf_defaults()
    local a;
    if /opt then {
        opt := table();
        opt["walk"] := "both";
        opt["kind"] := "both";
        opt["count"] := "50";
        opt["limit"] := "8";
        opt["seed"] := "1";
        opt["elimit"] := "1";
        opt["plimit"] := "1";
        opt["climit"] := "1";
        opt["preset"] := "3";
        opt["batches"] := "0";
        opt["scope"] := "0";
    };
    return;
end
# THE SCOPE LADDER (DESIGN-PLAN random-codegen-scope, .github ARCH-RANDOM-SNOBOL4-GENERATOR.md): scope=N emits the construct
# families of steps 1..N and no later one, each emitter guarded by scope >= its step; scope=0 is the grammar from before the
# ladder, so a batch is (scope, seed0, N) for ever. inf_scope_max is the highest step landed, bumped by each step's landing.
procedure inf_scope_max()
    return 12;
end
procedure inf_lists()
    local a;
    scope := integer(opt["scope"]);
    if \subjects then return;
    # kind=stmt, the CODE road (step 11), is the closed world's statements: it needs scope 11 and takes preset 3
    if opt["kind"] == "stmt" then {
        scope >= 11 | stop("bad option kind=stmt (the CODE road is scope 11)");
        opt["preset"] := "3";
    };
    caps := c_caps();
    /given := set();
    if opt["preset"] == "3" then {
        closed := 1;
        if not member(given, "kind") then opt["kind"] := "match";
        subjects := [];
        leaves := ["0", "1", "9"] ||| inf_keywords();
        pleaves := [];
        return;
    };
    subjects := inf_strings() ||| ["r", "s", "a[1]", "t['b']"];
    leaves := inf_integers() ||| inf_reals() ||| inf_strings() ||| inf_keywords() ||| inf_patterns() ||| inf_variables();
    pleaves := [];
    every a := !(inf_patterns() ||| inf_calc_patterns() ||| inf_pattern_variables()) do
        if not inf_excluded(a) then put(pleaves, a);
    return;
end
procedure inf_opt(k, v)
    inf_defaults();
    if /opt[k] then fail;
    if k == ("walk") then v == ("random" | "every" | "both") | fail;
    if k == ("kind") then v == ("expr" | "match" | "both" | "stmt") | fail;
    if k == ("count" | "limit" | "seed" | "elimit" | "plimit" | "climit" | "batches") then integer(v) | fail;
    if k == "preset" then (0 <= integer(v) <= 3) | fail;
    if k == "scope" then (0 <= integer(v) <= inf_scope_max()) | fail;
    opt[k] := v;
    /given := set();
    insert(given, k);
    return v;
end
procedure inf_walks()
    local w, d;
    w := opt["walk"];
    d := opt["kind"];
    if d == ("expr" | "both") then {
        if w == ("random" | "both") then suspend random_walk("expr", integer(opt["count"]), integer(opt["limit"]), integer(opt["seed"]));
        if w == ("every" | "both") then suspend every_expr(integer(opt["elimit"]));
    };
    if d == "stmt" then suspend random_walk("stmt", integer(opt["count"]), integer(opt["limit"]), integer(opt["seed"]));
    if d == ("match" | "both") then {
        if w == ("random" | "both") then suspend random_walk("match", integer(opt["count"]), integer(opt["limit"]), integer(opt["seed"]));
        if w == ("every" | "both") then suspend every_match(integer(opt["plimit"]), integer(opt["climit"]));
    };
end
procedure inf_batch(n, name)
    local f, k, e, variant, pre;
    inf_defaults();
    inf_lists();
    /gen := create inf_walks();
    /nbatch := 0;
    nbatch +:= 1;
    variant := integer(opt["preset"]);
    if variant = 0 then variant := (nbatch - 1) % 2 + 1;
    pre := inf_presets(variant);
    f := open(name, "w") | fail;
    every write(f, !pre);
    k := 0;
    while k < n & e := @gen do {
        write(f, e);
        k +:= 1;
    };
    close(f);
    if k = 0 then fail;
    return k + *pre;
end
procedure drive(bsize, sbl)
    local b, n, d, total, differ;
    b := total := differ := 0;
    while n := inf_batch(bsize, "inf_batch.txt") do {
        b +:= 1;
        d := check("inf_batch.txt", sbl, total) | stop("infinite_snobol4: batch ", b, " was not checked");
        write("batch ", b, ": ", n, " expressions, ", n - d, " agree, ", d, " differ, ", inf_moved_count(), " moved X Y Z");
        total +:= n;
        differ +:= d;
        if b = integer(opt["batches"]) then break;
    };
    write("total: ", total, " expressions in ", b, " batches of at most ", bsize, ", ", total - differ, " agree, ", differ, " differ");
    return total;
end
```

```Snocone
if (inf_readargs()) { drive(inf_bsize, inf_sbl); }
```
