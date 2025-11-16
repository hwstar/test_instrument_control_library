#!/usr/bin/python3
import sys
import argparse
from test_instrument_control_library.dsa815 import *
#
# Snap a screenshot from the DSA815
#
parser = argparse.ArgumentParser(description='Process command line arguments.')
parser.add_argument("action", type=str, help="Specify identify or snap", default='identify')
parser.add_argument("--host", type=str, help="specify a host name or IP address for the dsa815", default="RIGOL_DSA815")
parser.add_argument("--file", type=str, help="specify an output file name for the image file", default='dsa815.bmp')
parser.add_argument("--freq", type=float, help="Specify measurement frequency", default=7.2E6)
parser.add_argument("--span", type=float, help="Specify measurement span", default=25E6)
parser.add_argument("--vbw",type=str, help="Specify video bandwidth", default="AUTO")
parser.add_argument("--rbw",type=str, help="Specify resolution bandwidth", default="AUTO")
parser.add_argument("--ref_level", type=int, help="Specify reference level", default=0)
parser.add_argument("--ref_offset", type=int, help="Specify reference offset", default=40)


args = parser.parse_args()

# instantiate a dsa815 object
sa = dsa815(args.host)

if args.action == 'identify':
    print(sa.identify())
elif args.action == 'snap':
    print("Saving screen snapshot...")
    sa.save_screendump(args.file)
elif args.action == 'setup':
    sa.set_ref_level_db(args.ref_level)
    sa.set_ref_offset_db(args.ref_offset)
    sa.set_center_freq_hz(args.freq)
    sa.set_span_hz(args.span)
    sa.set_rbw_hz(args.vbw)
    sa.set_vbw_hz(args.rbw)


