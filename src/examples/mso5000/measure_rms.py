#!/usr/bin/python3
import sys
import time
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
parser.add_argument("--channel", type=int, help="Scope Channel", default=1)
parser.add_argument("--host", type=str, help="specify a host name or IP address for the mso5000",default='RIGOL_MSO5000')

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

scope.set_channel_volts_perdiv(1.0, mso5000.Channels.CH_1)
scope.set_channel_coup()
scope.set_channel_probe_atten(1, mso5000.Channels.CH_1)
scope.set_channel_bandwidth(mso5000.ChannelBandwidths.CB_20M)
scope.set_trigger_sweep(mso5000.TriggerSweep.TW_AUTO)
scope.set_time_perdiv(10E-3)
scope.measurement_clear()

while True:
    volts_rms = scope.measure_item(mso5000.Channels.CH_1, mso5000.MeasurementItem.MI_VRMS)
    if volts_rms is None:
        break
    print(f"Channel {args.channel} reads {volts_rms} volts RMS")
    time.sleep(0.5)
app_exit("Measurement read error")



