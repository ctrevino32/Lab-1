#!/bin/sh
# Runs the lexer on every test file and compares with tests/expected/<name>.out
pass=0; fail=0
for f in tests/*.sg; do
  name=$(basename "$f" .sg)
  if python3 lexer.py "$f" 2>&1 | diff -q - "tests/expected/$name.out" > /dev/null; then
    echo "PASS $name"; pass=$((pass+1))
  else
    echo "FAIL $name"; fail=$((fail+1))
  fi
done
echo "$pass passed, $fail failed"
