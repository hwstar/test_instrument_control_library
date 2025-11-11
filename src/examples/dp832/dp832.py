#!/usr/bin/python3
import sys
import time
import argparse
from test_instrument_control_library.dp832 import *
#
# Snap a screenshot from the SDS2000
#

parser = argparse.ArgumentParser(description='Process command line arguments.')
parser.add_argument("action", type=str, help="Specify identify or snap")
parser.add_argument("--host", type=str, help="specify a host name or IP address for the dp832",default='DP-832')
args = parser.parse_args()

# instantiate the object
psu = dp832(args.host)

if(args.action == 'identify'):
    print(psu.identify())

psu.channel_on(1)
psu.set_voltage(9.0)
time.sleep(1)
print(psu.get_voltage(1))
psu.channel_off(1)
