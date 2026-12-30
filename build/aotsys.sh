#!/bin/bash
# the system server's files: aotsys.sh services.jar OUTDIR
F=/system/framework; J=$1; export AOT=$2; A=/home/claude/zerda-q/aotmod.sh
bash $A speed $J $F/services.jar; export BIND=$J=$F/services.jar
CLC="PCL[$F/services.jar]" bash $A speed - $F/ethernet-service.jar
CLC="PCL[$F/services.jar:$F/ethernet-service.jar]" bash $A speed - $F/wifi-service.jar
CLC="PCL[$F/services.jar:$F/ethernet-service.jar:$F/wifi-service.jar]" bash $A speed - $F/com.android.location.provider.jar
CLC="PCL[$F/services.jar:$F/ethernet-service.jar:$F/wifi-service.jar:$F/com.android.location.provider.jar]" bash $A speed - $F/uibc_java.jar
CLC="PCL[$F/services.jar:$F/ethernet-service.jar:$F/wifi-service.jar:$F/com.android.location.provider.jar:$F/uibc_java.jar]" bash $A speed - $F/ssrm.jar
