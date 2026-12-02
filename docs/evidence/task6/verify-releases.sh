#!/usr/bin/env bash
set -euo pipefail
evidence=/home/sbse/lab1-d-evidence
cd "$evidence/repo"
echo "Verification time (UTC): $(date -u +%FT%TZ)"
echo 'Expected original v1.0.0 SHA-256: aeb05ee8c3a27ba4f191bb4e4d05e41c1d2ece3bacb01daa58192c2d5dcbe4df'
printf '%s  %s\n' aeb05ee8c3a27ba4f191bb4e4d05e41c1d2ece3bacb01daa58192c2d5dcbe4df "$evidence/enroll-conflict_1.0.0_linux_amd64.tar.gz" | sha256sum -c -
for version in 1.0.0 1.0.1; do
  asset="$evidence/enroll-conflict_${version}_linux_amd64.tar.gz"
  echo "TRACE v$version"
  bash scripts/trace.sh "$asset" . origin/main | tee "$evidence/trace-v$version.txt"
  sha256sum "$asset"
  tar -xzf "$asset" -C "$evidence"
done
if ss -ltn '( sport = :18080 )' | grep -q LISTEN; then
  echo 'Port 18080 is occupied; stopping before starting the demonstration.' >&2
  exit 1
fi
pid=
cleanup() {
  if [ -n "$pid" ]; then
    kill "$pid" 2>/dev/null || true
    wait "$pid" 2>/dev/null || true
    pid=
  fi
}
trap cleanup EXIT
for version in 1.0.1 1.0.0; do
  "$evidence/enroll-conflict_${version}_linux_amd64/enroll-conflict" -addr 127.0.0.1:18080 > "$evidence/service-v$version.log" 2>&1 &
  pid=$!
  response=
  for attempt in {1..20}; do
    kill -0 "$pid"
    if response=$(curl -fsS http://127.0.0.1:18080/version 2>/dev/null); then
      break
    fi
    sleep 0.2
  done
  printf '%s\n' "$response" | grep -F "\"version\":\"$version\""
  echo "GET /version (v$version): $response"
  curl -fsS http://127.0.0.1:18080/healthz
  cleanup
done
echo 'Both demonstration processes have stopped.'
