#!/usr/bin/python3
import argparse
import sys
import math
import csv
import time
import tkinter as tk
from tkinter.filedialog import asksaveasfile
from tkinter.messagebox import showerror
from test_instrument_control_library import dsa815, sdg1032x, helpers


#
# Full screen App Class. Sets up TK to use full screen
#


class FullScreenApp(object):
    def __init__(self, master, **kwargs):
        self.master = master
        pad = 3
        self._geom = '200x200+0+0'
        master.geometry("{0}x{1}+0+0".format(
            master.winfo_screenwidth()-pad, master.winfo_screenheight()-pad))
        master.bind('<Escape>', self.toggle_geom)

    def toggle_geom(self, event):
        geom = self.master.winfo_geometry()
        print(geom, self._geom)
        self.master.geometry(self._geom)
        self._geom = geom

class ResultsText(object):
    def __init__(self, master):
        self.master = master
        self.top = None

    def present(self, data):

        self.top = tk.Toplevel()
        self.top.title("IMD Test Results")
        self.top.transient(self.master)
        self.top.minsize(700, 300)
        self.top.grid()


        tk.Label(self.top, text="Parameter", font='TkHeadingFont').grid(column=0, row=0, ipadx=100, sticky='e')
        tk.Label(self.top, text="Value", font='TkHeadingFont').grid(column=1, row=0, ipadx=100, sticky='e')
        tk.Label(self.top, text="Unit", font='TkHeadingFont').grid(column=2, row=0, ipadx=100, sticky='e')

        row = 1
        for i, l in enumerate(data):
            row = i + 1  # Account for header
            parameter = l[0]
            value = l[1]
            unit = l[2]
            tk.Label(self.top, text=parameter).grid(column=0, row=row, ipadx=100, sticky='e')
            tk.Label(self.top, text=value).grid(column=1, row=row, ipadx=100, sticky='e')
            tk.Label(self.top, text=unit).grid(column=2, row=row, ipadx=100, sticky='e')


#
# Validate a float field
#

def validate_pos_float(new):
    return True

#
# Validate a float field
#

def validate_int(new):
    return True




def init_config(tone_levels, f1, f2, ref_offset, span, dline):
    sa.rst()
    sa.set_ref_level(float(0))
    sa.set_ref_offset(float(ref_offset))
    sa.set_center_freq(float(f1))
    sa.set_span(float(span))
    sa.set_rbw(100)
    sa.set_vbw(100)
    sa.set_display_line(float(dline))
    sa.set_peak_table_sort("FREQ")
    sa.set_peak_table_threshold("DLM")
    sa.set_peak_table_state(True)

    f1f2level = float(tone_levels)
    vpp = helpers.dbm_to_vpp(f1f2level)
    sg.rst()
    sg.output_sourcez(1, 50)
    sg.output_sourcez(2, 50)
    sg.sine(1, float(f1), vpp)
    sg.sine(2, float(f2), vpp)
    sg.output_on(2)
    sg.output_on(1)
    sg.channel_combine(True, 1)

#
# Button to send configuration
#
def button_init_config():
    global tone_levels, f1, f2, span, ref_offset, dline
    #
    # Get the field values to use for initialization
    #
    tone_levels = tle.get()
    f1 = str(float(f1e.get())*1E6)
    f2 = str(float(f2e.get())*1E6)
    ref_offset = roe.get()
    span = str(float(spe.get())*1000.0)
    dline = dle.get()
    init_config(tone_levels, f1, f2, ref_offset, span, dline)
    # Enable the get data button
    get_data_b['state'] = tk.NORMAL
    #get_image_b['state'] = tk.NORMAL
    time.sleep(1)

def get_data():
    #
    # Get spectrum analyzer data and present it on the screen
    #

    # Go into single sweep mode to acquire the data
    # so that we can synchronize the start of the sweep at the beginning of the span
    sa.set_single_sweep()
    sa.trigger_single_sweep()
    # Wait for acquisition
    wait_time = (float(span)/10000.0)+0.5
    time.sleep(wait_time)
    # Save a screendump if one was requested
    if screendump_file is not None:
        sa.save_screendump(screendump_file)
    # Retrieve the data
    points = int(sa.get_peak_points())
    if points > 0:
        datastr = sa.get_peak_data()
    else:
        tk.messagebox.showerror(title="No Peaks Reported",
                                message="Are you providing the correct stimulus? Check your setup")
        return

    # go back into continuous mode
    sa.set_continuous_sweep()

    # Process received data
    rawdata = datastr.split(",")
    rawdata = [float(x) for x in rawdata]
    freqs = rawdata[0::][::2]
    amplitudes = rawdata[1::][::2]
    # Get fundamentals
    fund_f1 = float(f1)
    fund_f2 = float(f2)
    # Calculate IMD products
    third_order_left = 2*fund_f1 - fund_f2
    third_order_right = 2*fund_f2 - fund_f1
    fifth_order_left = 3*fund_f1 - 2*fund_f2
    fifth_order_right = 3*fund_f2 - 2*fund_f1
    seventh_order_left = 4*fund_f1 - 3*fund_f2
    seventh_order_right = 4*fund_f2 - 3*fund_f1
    ninth_order_left = 5*fund_f1 - 4*fund_f2
    ninth_order_right = 5*fund_f2 - 4*fund_f1

    # Create dictionary
    tol = 500
    imd_dict = dict()
    for i,f in enumerate(freqs):
        af = {"amplitude": amplitudes[i], "freq": f}
        if math.isclose(f, fund_f1, abs_tol=tol):
            imd_dict['fund_left'] = af
        if math.isclose(f, fund_f2, abs_tol=tol):
            imd_dict['fund_right'] = af
        if math.isclose(f, third_order_left, abs_tol=tol):
            imd_dict['3rd_left'] = af
        if math.isclose(f, third_order_right, abs_tol=tol):
            imd_dict['3rd_right'] = af
        if math.isclose(f, fifth_order_left, abs_tol=tol):
            imd_dict['5th_left'] = af
        if math.isclose(f, fifth_order_right, abs_tol=tol):
            imd_dict['5th_right'] = af
        if math.isclose(f, seventh_order_left, abs_tol=tol):
            imd_dict['7th_left'] = af
        if math.isclose(f, seventh_order_right, abs_tol=tol):
            imd_dict['7th_right'] = af
        if math.isclose(f, ninth_order_left, abs_tol=tol):
            imd_dict['9th_left'] = af
        if math.isclose(f, ninth_order_right, abs_tol=tol):
            imd_dict['9th_right'] = af

    # Calculate absolute amplitudes from fundamentals

    absolute_amplitudes = dict()
    if '3rd_left' in imd_dict:
        absolute_amplitudes['Third order left'] = -abs(
            imd_dict['fund_left']['amplitude']-imd_dict['3rd_left']['amplitude'])
    if '3rd_right' in imd_dict:
        absolute_amplitudes['Third order right'] = -abs(
            imd_dict['fund_right']['amplitude'] - imd_dict['3rd_right']['amplitude'])
    if '5th_left' in imd_dict:
        absolute_amplitudes['Fifth order left'] = -abs(
            imd_dict['fund_left']['amplitude'] - imd_dict['5th_left']['amplitude'])
    if '5th_right' in imd_dict:
        absolute_amplitudes['Fifth order right'] = -abs(
            imd_dict['fund_right']['amplitude'] - imd_dict['5th_right']['amplitude'])
    if '7th_left' in imd_dict:
        absolute_amplitudes['Seventh order left'] = -abs(
            imd_dict['fund_left']['amplitude'] - imd_dict['7th_left']['amplitude'])
    if '7th_right' in imd_dict:
        absolute_amplitudes['Seventh order right'] = -abs(
            imd_dict['fund_right']['amplitude'] - imd_dict['7th_right']['amplitude'])
    if '9th_left' in imd_dict:
        absolute_amplitudes['Ninth order left'] = -abs(
            imd_dict['fund_left']['amplitude'] - imd_dict['9th_left']['amplitude'])
    if '9th_right' in imd_dict:
        absolute_amplitudes['Ninth order right'] = -abs(
            imd_dict['fund_right']['amplitude'] - imd_dict['9th_right']['amplitude'])

    if csv_file is not None:
        with open(csv_file, 'w',newline='') as thefile:
            csv_writer = csv.writer(thefile, delimiter=',')
            csv_writer.writerow(["Parameter","Value","Units"])
            csv_writer.writerow(["Signal Generator brand",sg_info['brand'],""])
            csv_writer.writerow(["Signal Generator model",sg_info['model'],""])
            csv_writer.writerow(["Signal Generator serial", sg_info['serial number'], ""])
            csv_writer.writerow(["Spectrum Analyzer brand", sa_info['brand'], ""])
            csv_writer.writerow(["Spectrum Analyzer model", sa_info['model'], ""])
            csv_writer.writerow(["Spectrum Analyzer serial", sa_info['serial number'], ""])
            csv_writer.writerow(["F1",str(fund_f1/1E6),"MHz"])
            csv_writer.writerow(["F2",str(fund_f2 / 1E6), "MHz"])
            csv_writer.writerow(["Drive Tone Levels", str(tone_levels), "dBm"])
            csv_writer.writerow(["Span", str(float(span)/1000), "KHz"])
            csv_writer.writerow(["Reference offset", ref_offset, "dB"])
            csv_writer.writerow(["Display Line", dline, "dB"])
            csv_writer.writerow(["Screendump file", screendump_file, ""])
            csv_writer.writerow(["Left fundamental", imd_dict['fund_left']['amplitude'],"dBm"])
            csv_writer.writerow(["Right fundamental", imd_dict['fund_right']['amplitude'], "dBm"])
            for k, v in absolute_amplitudes.items():
                csv_writer.writerow([k, v, "dBf"])

    results_data = []
    results_data.append(["Fundamental left", "{:.2f}".format(imd_dict['fund_left']['amplitude']), "dBm"])
    results_data.append(["Fundamental right", "{:.2f}".format(imd_dict['fund_right']['amplitude']), "dBm"])
    results_data.append(["Fundamental left", "{:.4f}".format(helpers.dbm_to_watts(imd_dict['fund_left']['amplitude'])), "W"])
    results_data.append(["Fundamental right", "{:.4f}".format(helpers.dbm_to_watts(imd_dict['fund_right']['amplitude'])), "W"])
    for k, v in absolute_amplitudes.items():
        results_data.append([k, "{:.2f}".format(v), "dBf"])

    results.present(results_data)


    print()
    print("*** SETUP ***")
    print("F1               : {:.4f} MHz".format(fund_f1/1E6))
    print("F2               : {:.4f} MHz".format(fund_f2/1E6))
    print("Drive Tone Levels: {} dBm".format(tone_levels))
    print("Span             : {} KHz".format(float(span)/1000))
    print("Reference Offset : {} dB".format(ref_offset))
    print("Display Line     : {} dB".format(dline))
    print("Screendump file  : {}".format(screendump_file))
    print()
    print("Left_fundamental : {} dBm".format(imd_dict['fund_left']['amplitude']))
    print("Right_fundamental : {} dBm".format(imd_dict['fund_right']['amplitude']))
    print()

    print("*** IMD products***")
    for k, v in absolute_amplitudes.items():
        print("The {} product is {:.2f} dB from the fundamental".format(k.lower(), v))


def specify_screendump():
    global screendump_file, get_image_l
    saveas_obj = asksaveasfile(parent=root, initialdir=home_dir, defaultextension=".bmp",title="Specify screendump file")
    if saveas_obj is not None:
        screendump_file = saveas_obj.name
    value = screendump_file if screendump_file is not None else "Not Specified"
    get_image_l.configure(text=value)



def specify_csv():
    global csv_file, get_csv_l
    saveas_obj = asksaveasfile(parent=root, initialdir=home_dir, defaultextension=".csv", title="Specify csv file")
    if saveas_obj is not None:
        csv_file = saveas_obj.name
    value = csv_file if csv_file is not None else "Not Specified"
    get_csv_l.configure(text=value)



def parse_identity(identity):
    res = dict()
    data = identity.split(",")
    res['brand'] = data[0]
    res['model'] = data[1]
    res['serial number'] = data[2]
    return res



parser = argparse.ArgumentParser(description='Process command line arguments.')
parser.add_argument("--sahost", type=str, help="specify a host name or IP address for the spectrum analyzer", default="DSA-815")
parser.add_argument("--tghost", type=str, help="specify a host name or IP address for the 2tone generator source", default="SDG-1032X")
parser.add_argument("--f1", type=str, help="Specify first tone ", default='7.2E6')
parser.add_argument("--f2", type=str, help="Specify second tone", default='7.2011E6')
parser.add_argument("--tone_levels", type=str, help="Specify the input peak envelope power in dBm", default='-4')
parser.add_argument("--span", type=str, help="Specify the spectrum analyzer span", default='10E3')
parser.add_argument("--ref_offset", type=str, help="Specify spectrum analyzer reference offset", default='40')
parser.add_argument("--dline", type=str, help="Specify the spectrum display_line", default='-10')
parser.add_argument("--screendump", type=str, help="Specify the location to place the screendump file", default=None)
parser.add_argument("--csv", type=str, help="Specify a location to place the csv file", default=None)
args = parser.parse_args()

# Copy args to global variables where they can be modified
f1 = args.f1
f2 = args.f2
tone_levels = args.tone_levels
span = args.span
ref_offset = args.ref_offset
dline = args.dline
screendump_file = args.screendump
csv_file = args.csv
home_dir = "\home\srodgers"



# instantiate a sds2000 object
try:
    sa = dsa815.dsa815(args.sahost)
    vxiinstrclasses_version = sa.get_package_version()
    # instantiate a sdg1032 object
    sg = sdg1032x.sdg1032x(args.tghost)
except OSError:
    print("Communication error with instrumentation")
    sys.exit(1)

root = tk.Tk()
root.title("IMD Test")
results = ResultsText(root)
pos_float_reg = root.register(validate_pos_float)
int_reg = root.register(validate_int)
app = FullScreenApp(root)
sg_identity = sg.identify()
sa_identity = sa.identify()

sa_info = parse_identity(sa_identity)
sg_info = parse_identity(sg_identity)


menubar = tk.Menu(root, tearoff=0)
filemenu = tk.Menu(menubar, tearoff=0)
filemenu.add_command(label="Quit", command=root.quit)
menubar.add_cascade(label="File", menu=filemenu)
root.config(menu=menubar)

# Equipment
tk.Label(root,text="Signal Generator:").place(x=20, y=20, anchor='w')
tk.Label(root,text=sg_info['brand']).place(x=200, y=20, anchor='w')
tk.Label(root,text=sg_info['model']).place(x=400, y=20, anchor='w')
tk.Label(root,text=sg_info['serial number']).place(x=600, y=20, anchor='w')

tk.Label(root,text="Spectrum Analyzer:").place(x=20, y=40, anchor='w')
tk.Label(root,text=sa_info['brand']).place(x=200, y=40, anchor='w')
tk.Label(root,text=sa_info['model']).place(x=400, y=40, anchor='w')
tk.Label(root,text=sa_info['serial number']).place(x=600, y=40, anchor='w')

# Tone Level
tk.Label(root,text="Drive Tone Levels:").place(x=20, y=100, anchor='w')
tle = tk.Entry(root,width=4, textvariable=tone_levels, validate='key', validatecommand=(int_reg, "%P"))
tle.insert(0,tone_levels)
tle.place(x=200, y=100, anchor='w')
tk.Label(root,text='dBm').place(x=280, y=100, anchor='w')

# Ref Offset
tk.Label(root, text="Ref Offset:").place(x=600, y=120, anchor='w')
roe = tk.Entry(root, width=4, textvariable=ref_offset, validate='key', validatecommand=(int_reg, "%P"))
roe.insert(0, ref_offset)
roe.place(x=800, y=120, anchor='w')
tk.Label(root,text='dBm').place(x=880, y=120, anchor='w')

# Display line
tk.Label(root, text = "Display Line:").place(x=600, y=140, anchor='w')
dle = tk.Entry(root, width=4, textvariable=dline, validate='key', validatecommand=(int_reg, "%P"))
dle.insert(0, dline)
dle.place(x=800, y=140, anchor='w')
tk.Label(root,text='dBm').place(x=880, y=140, anchor='w')

# F1 Tone
tk.Label(root,text="F1:").place(x=20, y=120, anchor='w')
f1e = tk.Entry(root,width=8, textvariable=f1, validate='key', validatecommand=(pos_float_reg, "%P"))
f1e.insert(0,str(float(f1)/1E6))
f1e.place(x=200, y=120, anchor='w')
tk.Label(root,text='MHz').place(x=280, y=120, anchor='w')

# F2 Tone
tk.Label(root, text="F2:").place(x=20, y=140, anchor='w')
f2e = tk.Entry(root,width=8, textvariable=f2, validate='key', validatecommand=(pos_float_reg, "%P"))
f2e.insert(0,str(float(f2)/1E6))
f2e.place(x=200, y=140, anchor='w')
tk.Label(root, text='MHz').place(x=280, y=140, anchor='w')

# Span
tk.Label(root,text="Span:").place(x=600, y=100, anchor='w')
spe = tk.Entry(root, width=8, textvariable=span, validate='key', validatecommand=(pos_float_reg, "%P"))
spe.insert(0,str(float(span)/1000.0))
spe.place(x=800, y=100, anchor='w')
tk.Label(root, text='KHz').place(x=880, y=100, anchor='w')

#Files
get_image_b = tk.Button(root, text="Specify screendump file", command=specify_screendump)
get_image_b.place(x=20, y=200)
tk.Label(root, text="Screendump file: ").place(x=250, y=205)
value = screendump_file if screendump_file is not None else "Not Specified"
get_image_l = tk.Label(root, text=value)
get_image_l.place(x=400, y=205)

get_csv_b = tk.Button(root, text="Specify csv file", command=specify_csv)
get_csv_b.place(x=20, y=240)
tk.Label(root, text="CSV file: ").place(x=250, y=245)
value = csv_file if csv_file is not None else "Not Specified"
get_csv_l = tk.Label(root, text=value)
get_csv_l.place(x=400, y=245)

# Init config button
init_config_b = tk.Button(root, text="Init Config", command=button_init_config)
init_config_b.place(x=20, y=280)
# Get data button
get_data_b = tk.Button(root, text="Get Data", command=get_data, state=tk.DISABLED)
get_data_b.place(x=20, y=320)


root.mainloop()


sys.exit(0)




