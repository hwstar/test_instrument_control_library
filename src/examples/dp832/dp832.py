#!/usr/bin/python3
import sys
import time
import argparse
import test_instrument_control_library.dp832 as dp832
#
# Snap a screenshot from the SDS2000
#

parser = argparse.ArgumentParser(description='Process command line arguments.')
parser.add_argument("action", type=str, help="Specify identify or snap")
parser.add_argument("--host", type=str, help="specify a host name or IP address for the dp832",default='DP-832')
args = parser.parse_args()

# instantiate the object
psu = dp832.dp832(args.host)

if args.action == 'identify':
    psu_id = psu.identify()
    print(f"Manufacturer: {psu_id['Manufacturer']}")
    print(f"Model: {psu_id['Model']}")
    print(f"Serial: {psu_id['Serial']}")
    print(f"Firmware Version: {psu_id['Firmware Version']}")

elif args.action == "defaults":
    psu.channel_enable(dp832.On_Off.OO_OFF, dp832.Channels.CH_1)
    psu.channel_enable(dp832.On_Off.OO_OFF, dp832.Channels.CH_2)
    psu.channel_enable(dp832.On_Off.OO_OFF, dp832.Channels.CH_3)
    psu.set_voltage(13.8, dp832.Channels.CH_1)
    psu.set_current(0.1, dp832.Channels.CH_1)
    psu.set_voltage(5.0, dp832.Channels.CH_2)
    psu.set_current(0.1, dp832.Channels.CH_2)
    psu.set_voltage(3.3, dp832.Channels.CH_3)
    psu.set_current(0.1, dp832.Channels.CH_3)



