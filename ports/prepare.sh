#!/usr/bin/env bash
set -euo pipefail
: "${JAVA_21_HOME:?}" "${JAVA_25_HOME:?}"
python3 prep.py
curl -fsSL https://maven.fabricmc.net/net/fabricmc/mapping-io/0.8.0/mapping-io-0.8.0.jar -o mio.jar
curl -fsSL https://maven.fabricmc.net/net/fabricmc/tiny-remapper/0.15.0/tiny-remapper-0.15.0-fat.jar -o tiny.jar
"$JAVA_25_HOME/bin/javac" -cp mio.jar Map.java
for v in 1.21.8 1.21.10 1.21.11; do
  (
    cd "$v"
    "$JAVA_25_HOME/bin/java" -cp ..:../mio.jar Map
    "$JAVA_25_HOME/bin/java" -jar ../tiny.jar "server-$v.jar" named.jar moj.tiny target source
  )
done
bash neo.sh
