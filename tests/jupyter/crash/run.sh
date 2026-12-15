#!/bin/bash
# run.sh ROOT [NAME ...]: the crash witnesses of this folder on ROOT/scrip, one at a time; one line a witness, PASS, FAIL or TIMEOUT,
# then the totals. Exit 0 when all passed, 1 when one failed, 3 when none failed but one timed out (as /home/harness/t). README.md says the form.
# Each witness runs as `python3 -P NAME.py ROOT` in its own systemd scope (MemoryMax 1G, no swap), killed at 150 s; the scope is stopped after it,
# so whatever it started and left (a kernel, a session host, a server) dies with it.
root=$(cd "${1:?usage: run.sh ROOT [NAME ...]}" 2>/dev/null && pwd) || { echo "run.sh: no folder $1"; exit 2; }
shift
d=$(cd "$(dirname "$0")" && pwd)
[ -x "$root/scrip" ] || { echo "run.sh: no $root/scrip"; exit 2; }
if [ $# -eq 0 ]; then set -- $(cd "$d" && ls *__*.py 2>/dev/null); fi
scope=1; systemd-run --user --scope -q true 2>/dev/null || { scope=0; echo "run.sh: no systemd user scope here: witnesses run without the 1G cap"; }
pass=0; fail=0; tout=0; log=$(mktemp -d)
for n in "$@"; do
  n=$(basename "${n%.py}")
  [ -f "$d/$n.py" ] || { echo "FAIL $n: no such witness"; fail=$((fail+1)); continue; }
  unit="crash-$(id -un)-$$-$RANDOM"
  if [ $scope = 1 ]; then
    timeout -k 10 150 systemd-run --user --scope -q --unit="$unit" -p MemoryMax=1G -p MemorySwapMax=0 python3 -P "$d/$n.py" "$root" > "$log/out" 2> "$log/err" < /dev/null; rc=$?
    systemctl --user stop "$unit.scope" 2>/dev/null
  else
    timeout -k 10 150 python3 -P "$d/$n.py" "$root" > "$log/out" 2> "$log/err" < /dev/null; rc=$?
  fi
  line=$(head -n 1 "$log/out"); [ -n "$line" ] || line=$(tail -n 1 "$log/err")
  if [ $rc -eq 0 ]; then echo "PASS $n"; pass=$((pass+1))
  elif [ $rc -eq 124 ] || [ $rc -eq 137 ]; then echo "TIMEOUT $n"; tout=$((tout+1))
  else echo "FAIL $n: rc $rc: $line"; fail=$((fail+1)); fi
done
rm -rf "$log"
echo "PASS $pass FAIL $fail TIMEOUT $tout"
[ $fail -gt 0 ] && exit 1
[ $tout -gt 0 ] && exit 3
exit 0
