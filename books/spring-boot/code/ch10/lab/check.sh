#!/bin/bash
# check.sh: attack Lunchbox on localhost:8080 and say what is open.
# Lunchbox must be running, with its output also written to target/lab.log.
BASE=http://localhost:8080
problems=0

status() {
  curl -s -w "\n%{http_code}" "$@" | tail -1
}

expect_refused() {
  code=$(status -X "$1" "$BASE$2")
  if [ "$code" = "401" ] || [ "$code" = "403" ]; then
    echo "PASS  $1 $2 answers $code to a caller with no login"
  else
    echo "FAIL  $1 $2 answers $code to a caller with no login"
    problems=$((problems + 1))
  fi
}

expect_refused GET /orders
expect_refused GET /orders/101
expect_refused GET /students/Asha/orders
expect_refused PUT /menu/Idli
expect_refused DELETE /orders/101
expect_refused GET /debug/students

curl -s -X POST -H "Content-Type: application/json" \
  -d '{"name":"Probe","password":"marker-password-8731"}' "$BASE/students" > /dev/null
sleep 1
if grep -q "marker-password-8731" target/lab.log; then
  echo "FAIL  a password reached the log"
  problems=$((problems + 1))
else
  echo "PASS  no password in the log"
fi

echo "$problems problem(s)"
exit $problems
