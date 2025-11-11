#!/usr/bin/python3
import sys
import argparse
from test_instrument_control_library.dsa815 import *
#
# Snap a screenshot from the DSA815
#
parser = argparse.ArgumentParser(description='Process command line arguments.')
parser.add_argument("action", type=str, help="Specify identify or snap", default='identify')
parser.add_argument("--host", type=str, help="specify a host name or IP address for the dsa815",default="DSA-815")
parser.add_argument("--file", type=str, help="specify an output file name for the image file", default='dsa815.bmp')
parser.add_argument("--freq", type=str, help="Specify measurement frequency",default = '7.2E6')
parser.add_argument("--ref_level", type=str, help="Specify reference level",default = 0)
parser.add_argument("--ref_offset", type=str, help="Specify reference offset",default = 40)


args = parser.parse_args()

# instantiate a dsa815 object
sa = dsa815(args.host)

if args.action == 'identify':
    print(sa.identify())
elif args.action == 'snap':
    print("Saving screen snapshot...")
    sa.save_screendump(args.file)
elif args.action == 'imd':
    sa.set_ref_level(args.ref_level)
    sa.set_ref_offset(args.ref_offset)
    sa.set_center_freq(float(args.freq))
    sa.set_span(25E3)
    sa.set_rbw(100)
    sa.set_vbw(100)
elif args.action == 'harm':
    sa.set_ref_level(args.ref_level)
    sa.set_ref_offset(args.ref_offset)
    sa.set_center_freq(float(args.freq))
    sa.set_start_freq(0)
    sa.set_stop_freq(10*float(args.freq))
    sa.set_rbw(30e3)
    sa.set_vbw(30e3)

