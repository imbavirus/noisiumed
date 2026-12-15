set -e
for pair in 1.21.11:21.11.48 26.2:26.2.0.95 26.1.2:26.1.2.130 26.3:26.3.0.119 1.21.8:21.8.57 1.21.10:21.10.64 26.4:26.4.0.33-beta; do
(
v=${pair%:*}
n=${pair#*:}
mkdir -p $v/neo
cd $v/neo
j=$JAVA_25_HOME
[[ $v = 1.* ]] && j=$JAVA_21_HOME
curl -fLsS --retry 3 https://maven.neoforged.net/releases/net/neoforged/neoforge/$n/neoforge-$n-installer.jar -o installer.jar
"$j/bin/java" -XX:ActiveProcessorCount=2 -jar installer.jar --installServer >install.log 2>&1
printf '%s\n' '-XX:ActiveProcessorCount=3' '-Xmx2600m' '-Dmixin.debug.verbose=true' >user_jvm_args.txt
echo ready $v
) || echo failed $pair
done
