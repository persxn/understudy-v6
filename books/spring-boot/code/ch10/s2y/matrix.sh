#!/bin/bash
# Three kinds of caller, three requests, one status code each.
BASE=http://localhost:8080

status() {
  curl -s -w "\n%{http_code}" "$@" | tail -1
}

row() {
  who=$1
  shift
  menu=$(status "$@" "$BASE/menu")
  orders=$(status "$@" "$BASE/orders")
  price=$(status "$@" -X PUT -H "Content-Type: application/json" -d '{"price":35}' "$BASE/menu/Idli")
  printf "%-7s %-10s %-12s %s\n" "$who" "$menu" "$orders" "$price"
}

printf "%-7s %-10s %-12s %s\n" who "GET /menu" "GET /orders" "PUT /menu/Idli"
row nobody
row Asha -u Asha:idli123
row Meera -u Meera:chai-at-noon-9
