# test_interface_control_library

test_interface_control_library is  a set of classes used to communicate with specific pieces of electronics test equipment. It uses VXI, and SCPI to communicate with test equipment
and is designed to be easily extended to other pieces of test equipment using class hierarchy.

## Supported test equipment

- Rigol DSA815 Spectrum Analyzer
- Rigol DP832 Power Supply
- Siglent SDG1032X Arbitrary Waveform Generator
- Siglent SDM3055 5 1/2 digit DMM
- Rigol MSO5000 Digital Storage Scope

vxi11 is a install prerequisite for this project.



## Example

Example implementation to grab a screenshot from a Rigol DAS815 Spectrum Analyzer:

```
#!/usr/bin/python3
import sys
import argparse
from test_interface_control_library.dsa815 import *
#
# Snap a screenshot from the DSA815
#
parser = argparse.ArgumentParser(description='Process command line arguments.')
parser.add_argument("action", type=str, help="Specify identify or snap")
parser.add_argument("--host", type=str, help="specify a host name or IP address for the dsa815",default='dsa815')
parser.add_argument("--file", type=str, help="specify an output file name for the image file", default='dsa815.bmp')
args = parser.parse_args()

# instantiate a the spectrum analyzer object
sa = dsa815(args.host)

if(args.action == 'identify'):
    print(sa.identify())
elif(args.action == 'snap'):
    print("Saving screen snapshot...")
    sa.save_screendump(args.file)
```
