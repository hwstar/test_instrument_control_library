#!/usr/bin/python3
import sys
import argparse
import test_instrument_control_library.mso5000 as mso5000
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
    scope = mso5000.mso5000(args.host)
    scope.set_debug_level(mso5000.LOG_DEBUG)
    scope_id = scope.identify()
    if not scope_id:
        app_exit(f"Cannot ID scope: {args.host}")

except OSError:
    app_exit(f"Cannot connect to: {args.host}")

# Set debug level to log debug messages
if args.action == 'identify':
    print(f"Manufacturer: {scope_id['Manufacturer']}")
    print(f"Model: {scope_id['Model']}")
    print(f"Serial: {scope_id['Serial']}")
    print(f"Firmware Version: {scope_id['Firmware Version']}")

elif args.action == 'snap':
    if scope.identify():
        print("Saving screen snapshot...")
        scope.save_screendump(args.file)

elif args.action == 'reset':
    for i in range(1, 5):
        scope.set_channel_bandwidth(mso5000.ChannelBandwidths.CB_OFF, mso5000.Channels(i))
        scope.set_channel_probe_atten(10, mso5000.Channels(i))
        scope.set_channel_volts_perdiv(1, mso5000.Channels(i))
        scope.set_channel_coup(mso5000.Coupling.CP_DC, mso5000.Channels(i))
        scope.set_channel_invert(False, mso5000.Channels(i))
        scope.set_channel_display(False, mso5000.Channels(i))
        scope.set_channel_invert(False,mso5000.Channels(i))
        scope.set_channel_offset(0.0, mso5000.Channels(i))
    scope.set_channel_display(True, mso5000.Channels(1))

    scope.set_time_perdiv(1e-3)
    scope.set_trigger_coup(mso5000.TriggerCoupling.TC_DC)
    scope.set_trigger_mode(mso5000.TriggerMode.TM_EDGE)
    scope.set_trigger_slope(mso5000.TriggerSlope.TL_POSITIVE)
    scope.set_trigger_source(mso5000.TriggerSource.TS_CH1)
    scope.set_trigger_level(1.0)
    scope.set_acquire_mem_depth(mso5000.MemDepth.MD_AUTO)
    scope.run()
else:
    exit("Invalid action command")





