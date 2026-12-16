#!/bin/sh
# Installed in /usr/lib/systemd/system-shutdown/: systemd runs it as the last step before power off
# or reboot, so the red LED going out means the shutdown has finished.
/usr/bin/pinctrl set 22 op dl
