#!/usr/bin/python3
import sys
import argparse
from test_instrument_control_library.mso5000 import *
#
# Snap a screenshot from the MSO5000
#


def app_exit(msg):
    print(msg)
    sys.exit(1)


print("Start")

parser = argparse.ArgumentParser(description='Process command line arguments.')
parser.add_argument("action", type=str, help="Specify reset, identify or snap")
parser.add_argument("--host", type=str, help="specify a host name or IP address for the mso5000",default='RIGOL_MSO5000')
parser.add_argument("--file", type=str, help="specify an output file name for the image file", default='mso5000.bmp')
args = parser.parse_args()

# instantiate an mso5000 object

scope_id = None
scope = None
try:
    scope = mso5000(args.host)
    scope.set_debug_level(LOG_DEBUG)
    scope_id = scope.identify()
    if not scope_id:
        app_exit(f"Cannot ID scope: {args.host}")



except OSError:
    app_exit(f"Cannot connect to: {args.host}")

# Set debug level to log debug messages
if args.action == 'identify':
    print(f"Manufacturer: {scope_id['Manufactuer']}")
    print(f"Model: {scope_id['Model']}")
    print(f"Serial: {scope_id['Serial']}")
    print(f"Firmware Version: {scope_id['Firmware Version']}")

elif args.action == 'snap':
    if scope.identify():
        print("Saving screen snapshot...")
        scope.save_screendump(args.file)
elif args.action == 'reset':
    for i in range(1, 5):
        scope.set_channel_bandwidth("OFF", i)
        scope.set_channel_probe_atten(10, i)
        scope.set_channel_volts_perdiv(1, i)
        scope.set_channel_coup("DC", i)
        scope.set_channel_invert(False,1)
        scope.set_channel_display(False, i)
        scope.set_channel_invert(False,i)
        scope.set_channel_offset(0.0, i)
    scope.set_channel_display(True, 1)

    scope.set_time_perdiv(1e-3)
    scope.set_trigger_coup("DC")
    scope.set_trigger_mode("EDGE")
    scope.set_trigger_slope("POS")
    scope.set_trigger_source("CHAN1")
    scope.set_trigger_level(1.0)
    scope.set_acquire_mem_depth("AUTO")
    scope.run()
else:
    exit("Invalid action command")





