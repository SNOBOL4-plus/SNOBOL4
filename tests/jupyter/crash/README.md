# The crash witnesses of SCRIP's kernel, debugger and language server

The goal (Lon 2026-12-15, verbatim): "poke and prod and get the Jupyter Lab/notebook interface to NOT crash. You find and fix bugs, but the goal is to force a crash, find a crash, and fix the crash. We want the SCRIP kernel to never crash even if it has many many bugs. Try to fool it by stressing the debug interface and the IDE edit interface and protocols."

Each file here is one attack that once killed, hung or broke a process a client talks to, and the check that it no longer does.

## Run them

```bash
tests/jupyter/crash/run.sh ROOT                 # every witness, on ROOT/scrip (a SCRIP root, built)
tests/jupyter/crash/run.sh ROOT NAME1 NAME2     # the witnesses named (with or without .py)
```

It prints one line per witness: `PASS NAME`, `FAIL NAME: rc N: the witness's line` or `TIMEOUT NAME`, then the totals. It exits 0 when all passed, 1 when one failed, and 3 when none failed but one timed out, as `/home/harness/t` does. A timeout is never a failure. The witnesses run one at a time. Each runs in its own systemd user scope (`MemoryMax=1G`, no swap) and is killed at 150 s. The scope is stopped afterwards, so a kernel, session host or server it left behind dies with it. `ulimit -v` cannot stand in for the scope: scrip reserves its address space at start and aborts under a 1 GB `ulimit -v`.

## What a crash is

The scrip process a client talks to is one of `scrip --kernel` with its session host, `scrip --lsp` or `scrip --dap`. That process has crashed when it:

- **dies**: a signal, an exit or an abort;
- **hangs**: no reply within 30 s to a request it must answer, a heartbeat that stops, or a cell busy for ever after an interrupt;
- **is left unusable**: after the attack, a `kernel_info` and a one-line cell (for the kernel), or the next request (for `--lsp` and `--dap`), get no right answer.

A wrong answer from a process that stays alive and answering is not a crash. Write it as one line in the record and go on.

A crash that a Raku cell or Raku source causes is ignored (Lon 2026-12-15: "since Raku is broken, just ignore its crashes"). Leave Raku out of the attacks.

## The form of a witness

- **One Python file** here, named `AREA__what_it_does.py`. AREA is the seat's task name without `jupyter-crash-`, in lower case with underscores: `kernel_core`, `wire`, `lifecycle`, `cells`, `output`, `resources`, `complete`, `comm`, `lab`, `debugger`, `dap_kernel`, `dap_standalone`, `dap_variables`, `ide`, `lsp_protocol`, `lsp_content`, `lsp_edits`. What it does is said in words, as a test's name is.
- **Run as `python3 -P FILE ROOT`**, where ROOT is a SCRIP root. Never use `-I`: the user site holds `jupyter_client`. `-P` puts no folder of the witness on the path, so a witness imports nothing from here and stands alone.
- **It starts `ROOT/scrip` itself.** A kernel is started through `jupyter_client` from a spec that `ROOT/scrip --kernel-install DIR/kernels` writes under a scratch folder named by `JUPYTER_PATH`. Never install into `~/.local/share/jupyter`. `--lsp` and `--dap` are started over pipes.
- **It prints one line and exits 0** when the process lived and still answers. For the kernel that means a `kernel_info` and a one-line cell after the attack; for `--lsp` and `--dap`, the next request. **It exits 1** when the process died or hung. The line starts with PASS or FAIL, then the name and what was seen.
- **It kills every process it started, by pid**: the kernel and its descendants, read from `/proc/PID/task/*/children`. Never `pkill`, and never a box-wide `pgrep`: every seat is the same user. It keeps its scratch files under `ROOT/.scratch` and removes them.
- **It stays under 120 s and 1 GB.**
- **It fails on the parent commit and passes on the commit that cures it.** Push it here first, then the SCRIP commit that names it.
- A notebook (`.ipynb`) or SCRIPtix document (`.md`) that a witness uses lives here beside it. It may be carved from any demo or test of corpus. A notebook is checked in with its outputs empty and `execution_count` null.

`kernel_core__a_fresh_kernel_answers_info_and_a_cell.py` is the control and the template. It starts a kernel, checks that it answers, runs a cell and shuts it down. Copy it to start a witness, and use its `start()`, never one of your own: it installs the specs in the scratch folder, reads them from there alone, and stops with WRONG KERNEL unless `/proc/PID/exe` of the kernel is `ROOT/scrip`. Its helpers are `start(spec)`, `run(kc, code)`, `alive(km, kc, when)` (the check after an attack), `verdict(ok, why)` (prints the line, kills by pid, exits) and `tree(pid)` (a process and its descendants). Put the attack between `start()` and the last `alive()`.

## The record

One line per crash found is appended with `>>` to `/home/resources/progress/jupyter-crash/FOUND.tsv`. The fields are tab separated: time (HH:MM), seat, area, witness name, a one-line cause, and the state (`found`, `cured COMMIT`, `lowerer`, or `dropped WHY`). The line is written when the crash is found and again when it is cured.
