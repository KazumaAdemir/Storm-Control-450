#!/bin/bash
set -e
ACPI_CALL="/proc/acpi/call"
WMBB='\_SB.WMI.WMBB'

acpi_call() {
    echo "$1" > "$ACPI_CALL"
    sleep 0.3
    cat "$ACPI_CALL"
}

case "$1" in
    status)
        val=$(acpi_call "$WMBB 0x00 0x63 0x00")
        if [[ "$val" =~ ^0x[0-9a-fA-F]+$ ]]; then
            n=$((val))
            echo "$(( (n >> 16) & 0xFF )) $(( (n >> 8) & 0xFF )) $(( n & 0xFF ))"
        else
            echo "ERROR $val"
            exit 1
        fi
        ;;
    set_duty)
        duty="$2"
        if ! [[ "$duty" =~ ^[0-9]+$ ]] || [ "$duty" -lt 0 ] || [ "$duty" -gt 100 ]; then
            echo "ERROR: duty 0-100"
            exit 1
        fi
        hex=$(printf "0x%02x" "$duty")
        acpi_call "$WMBB 0x00 0x68 $hex" > /dev/null
        echo "OK"
        ;;
    set_auto)
        acpi_call "$WMBB 0x00 0x69 0x03" > /dev/null
        echo "OK"
        ;;
    set_profile)
        echo "$2" > /sys/firmware/acpi/platform_profile
        echo "OK"
        ;;
    *)
        echo "Uso: $0 {status|set_duty <0-100>|set_auto|set_profile <p>}"
        exit 1
        ;;
esac
