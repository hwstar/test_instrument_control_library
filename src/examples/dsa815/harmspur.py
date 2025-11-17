#!/usr/bin/python3
import argparse
import sys
import math
import csv
import time
import tkinter as tk
from tkinter import font
from tkinter.filedialog import asksaveasfile
from tkinter.messagebox import showerror
from test_instrument_control_library import dsa815
from pathlib import Path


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
        self.top.title("Harmonics and Spurs Test Results")
        self.top.transient(self.master)
        self.top.minsize(700, 300)
        self.top.grid()

        tk.Label(self.top, text="Parameter", font='TkHeadingFont').grid(column=0, row=0, ipadx=100, sticky='e')
        tk.Label(self.top, text="Frequency (MHz)", font='TkHeadingFont').grid(column=1, row=0, ipadx=100, sticky='e')
        tk.Label(self.top, text="Power (dBc)", font='TkHeadingFont').grid(column=2, row=0, ipadx=100, sticky='e')

        row = 1
        # Print the spurs
        for i, spur in enumerate(data['spurs']):
            row = i + 1  # Account for header
            parameter = "Spur {}".format(i)
            freq = float(spur[0])
            power = float(spur[1])
            tk.Label(self.top, text=parameter).grid(column=0, row=row, ipadx=100, sticky='e')
            tk.Label(self.top, text="{:.4f}".format(freq/1E6)).grid(column=1, row=row, ipadx=100, sticky='e')
            tk.Label(self.top, text="{:.2f}".format(power)).grid(column=2, row=row, ipadx=100, sticky='e')
        # Print the harmonics
        for harm in data['harmonics']:
            parameter = harm[2]
            freq = float(harm[0])
            power = float(harm[1])
            tk.Label(self.top, text=parameter+" harmonic").grid(column=0, row=row, ipadx=100, sticky='e')
            tk.Label(self.top, text="{:.4f}".format(freq/1E6)).grid(column=1, row=row, ipadx=100, sticky='e')
            tk.Label(self.top, text="{:.2f}".format(power)).grid(column=2, row=row, ipadx=100, sticky='e')
            row = row + 1


#
# Validate a float field
#

def validate_pos_float(new):
    return True

#
# Validate a int field
#

def validate_int(new):
    return True


def make_measurement(fund_freq, span=100E6, rbw=10000, reference_offset=40, display_line=-10, wait_time = 1.0, screen_dump_file=None):

    # Measurement setup
    sa.rst()
    sa.set_single_sweep()
    sa.set_center_freq_hz(float(fund_freq))
    sa.set_span_hz(float(span))
    sa.set_ref_level_db(float(0))
    sa.set_ref_offset_db(float(reference_offset))
    sa.set_rbw_hz(int(rbw))
    sa.set_vbw_hz(int(rbw))
    sa.set_display_line_dbm(float(display_line))
    sa.set_sweep_accuracy(dsa815.Accuracy.AC_NORM)
    sa.set_peak_table_sorting_method(dsa815.Amp_Freq.PT_FREQUENCY)
    sa.set_peak_table_threshold(dsa815.Peak_Table_Threshold.PT_NORMAL)
    sa.set_peak_table_state(dsa815.OnOff.OO_ON)
    sa.trigger_single_sweep()
    # Retrieve the data
    datastr = None
    points = int(sa.get_peak_points())
    if points > 0: # Only get the data if there's one or more peaks present
        datastr = sa.get_peak_data()
    # Save a screendump if one was requested
    if screen_dump_file is not None:
        sa.save_screendump(screen_dump_file)
    # reset
    #sa.rst()


    if datastr is None:
        return None, None


    # Process received data
    rawdata = datastr.split(",")
    rawdata = [float(x) for x in rawdata]
    freqs = rawdata[0::][::2]
    amplitudes = rawdata[1::][::2]

    return [freqs, amplitudes]

def get_spurs(fund_and_harm_table, peaks):
    res = set()
    for peak in peaks:
        if peak not in fund_and_harm_table:
            res.add(peak)
    return res


def get_data():
    #
    # Get spectrum analyzer data and present it on the screen
    #
    global f1, ref_offset, dline, highest_harmonic
    #
    # Get the field values to use for initialization
    #

    f1 = str(float(f1e.get()) * 1E6)
    ref_offset = roe.get()
    dline = dle.get()
    highest_harmonic = hhe.get()
    highest_harmonic_int = int(highest_harmonic)

    # Calculate the highest harmonic frequency given the fundamental F1 and the highest harmonic
    highest_freq = float(highest_harmonic) * float(f1)

    # Calculate high span
    high_span = highest_freq + 1E6

    # Calculate high center frequency
    high_center_freq = high_span / 2.0

    # Calculate the harmonics
    harmonic_table = []
    for i in range(2, int(highest_harmonic)+1):
        harmonic_table.append(i*float(f1))

    # Create a combined table of the fundamental and its harmonics
    fund_and_harm_table = []
    fund_and_harm_table = [float(f1)] + harmonic_table

    # Make a measurement to check for close-in spurs +/- 250 KHz
    freqs_5e5, amplitudes_5e5 = make_measurement(f1, span=5E5, rbw=1000,
                                                 reference_offset=int(ref_offset), display_line=int(dline))

    # Find the power of the fundamental
    fund_power = None
    if freqs_5e5 is not None:
        for result in freqs_5e5:
            i = freqs_5e5.index(result)
            if result == fund_and_harm_table[0]:
                fund_power = amplitudes_5e5[i]
                break
    # We can't proceed if we don't have power at the fundamental frequency
    if fund_power is None:
        tk.messagebox.showerror(title="No fundamental Peak",
                                message="Did not see the fundamental frequency in the 5E5 peak data. Check your setup")
        return

    # Make a measurement to check for spurs in a span of 2 MHz
    freqs_2m, amplitudes_2m = make_measurement(f1, span=2E6, rbw=1000, reference_offset=int(ref_offset), display_line=int(dline))
    # Must be at least one frequency in freqs_2m
    if freqs_2m is None:
        tk.messagebox.showerror(title="No fundamental Peak",
                                message="Did not see the fundamental frequency in the 2M peak data")
        return



    # For best accuracy, measure each of the harmonics one by one
    harmonic_results = []
    for i, harmonic in enumerate(harmonic_table):
        freqs_harm, ampl_harm = make_measurement(harmonic_table[i], span=5E5, rbw=1000, reference_offset=int(ref_offset), display_line=int(dline))
        if freqs_harm is not None:
            for freq_harm in freqs_harm:
                i = freqs_harm.index(freq_harm)
                if freq_harm in harmonic_table:
                    harmonic_results.append([freq_harm, ampl_harm[i]])

    # If screendump is specified, get a full screen dump using the high_span and high_center_frequency calculated above
    if screendump_file is not None:
        make_measurement(high_center_freq, high_span, rbw=10000, reference_offset=int(ref_offset), display_line=int(dline))
        sa.save_screendump(screendump_file)
    # Reset spectrum analyzer to defaults
    sa.rst()

    # Process the spur data
    spur_set_5e5 = get_spurs(fund_and_harm_table, freqs_5e5)
    spur_set_all = get_spurs(fund_and_harm_table, freqs_2m).union(spur_set_5e5)
    spur_list_freqs = list(spur_set_all)
    spur_peaks_and_rel_amplitudes = []
    for freq in spur_list_freqs:
        if freq in freqs_5e5:
            index = freqs_5e5.index(freq)
            spur_peaks_and_rel_amplitudes.append([freq, -abs(amplitudes_5e5[index]-fund_power)])
        elif freq in freqs_2m:
            index = freqs_2m.index(freq)
            spur_peaks_and_rel_amplitudes.append([freq, -abs(amplitudes_2m[index]-fund_power)])

    # Process the harmonic data
    harmonic_names = ["Second", "Third", "Fourth", "Fifth", "Sixth", "Seventh", "Eighth", "Ninth", "Tenth", "Eleventh",
                      "Twelfth", "Thirteenth", "Fourteenth"]
    harmonic_peaks_and_rel_amplitudes = []
    for i, result in enumerate(harmonic_results):
        if result[0] in harmonic_table:
            i = int(float(result[0])/float(f1))
        harmonic_peaks_and_rel_amplitudes.append([result[0], -abs(result[1]-fund_power), harmonic_names[i-2]])

    # Write CSV file
    if csv_file is not None:
        with open(csv_file, 'w',newline='') as thefile:
            csv_writer = csv.writer(thefile, delimiter=',')
            sa_info = sa.identify()
            csv_writer.writerow(["Spectrum Analyzer brand", sa_info['brand'], ""])
            csv_writer.writerow(["Spectrum Analyzer model", sa_info['model'], ""])
            csv_writer.writerow(["Spectrum Analyzer serial", sa_info['serial number'], ""])
            csv_writer.writerow(["F1",str(float(f1)/1E6),"MHz"])
            csv_writer.writerow(["Reference offset", ref_offset, "dB"])
            csv_writer.writerow(["Display Line", dline, "dB"])
            csv_writer.writerow(["Screendump file", screendump_file, ""])
            csv_writer.writerow(["Parameter", "Frequency (Hz)", "Value (dBc)",])
            for i in range(0, len(spur_peaks_and_rel_amplitudes)):
                csv_writer.writerow(["Spur {}".format(i),
                                     str(spur_peaks_and_rel_amplitudes[i][0]),
                                     str(spur_peaks_and_rel_amplitudes[i][1])])
            for i in range(0, len(harmonic_peaks_and_rel_amplitudes)):
                csv_writer.writerow(["{} harmonic".format(harmonic_peaks_and_rel_amplitudes[i][2]),
                                     str(harmonic_peaks_and_rel_amplitudes[i][0]),
                                     str(harmonic_peaks_and_rel_amplitudes[i][1])])
    # Present Data
    data = {"spurs": spur_peaks_and_rel_amplitudes, "harmonics": harmonic_peaks_and_rel_amplitudes}
    results_window.present(data)



def specify_screendump():
    global screendump_file, get_image_l
    saveas_obj = asksaveasfile(parent=root, initialdir=preferred_dirs[0], defaultextension=".bmp",title="Specify screendump file")
    if saveas_obj is not None:
        screendump_file = saveas_obj.name
    value = screendump_file if screendump_file is not None else "Not Specified"
    get_image_l.configure(text=value)



def specify_csv():
    global csv_file, get_csv_l
    saveas_obj = asksaveasfile(parent=root, initialdir=preferred_dirs[0], defaultextension=".csv", title="Specify csv file")
    if saveas_obj is not None:
        csv_file = saveas_obj.name
    value = csv_file if csv_file is not None else "Not Specified"
    get_csv_l.configure(text=value)


parser = argparse.ArgumentParser(description='Process command line arguments.')
parser.add_argument("--sahost", type=str, help="specify a host name or IP address for the spectrum analyzer", default="RIGOL_DSA815")
parser.add_argument("--f1", type=str, help="Specify the fundamental frequency ", default='7.2E6')
parser.add_argument("--ref_offset", type=str, help="Specify spectrum analyzer reference offset", default='40')
parser.add_argument("--highest_harm", type=str, help="Specify spectrum analyzer reference offset", default='7')
parser.add_argument("--dline", type=str, help="Specify the spectrum display_line", default='-10')
parser.add_argument("--csv", type=str, help="Specify a location to place the csv file", default=None)
args = parser.parse_args()

# Copy args to global variables where they can be modified
f1 = args.f1
ref_offset = args.ref_offset
dline = args.dline
highest_harmonic = args.highest_harm
screendump_file = None
csv_file = args.csv
home_dir = str(Path.home())
preferred_dirs = ["/tmp", home_dir]

# instantiate a dsa815 object
try:
    sa = dsa815.dsa815(args.sahost)
    vxiinstrclasses_version = sa.get_package_version()

except OSError:
    print("Communication error with instrumentation")
    sys.exit(1)

# Reset to clear out any unusual setup
sa.rst()


root = tk.Tk()
root.title("Harmonics and Spurs Test")
results_window = ResultsText(root)
pos_float_reg = root.register(validate_pos_float)
int_reg = root.register(validate_int)
app = FullScreenApp(root)
sa_identity = sa.identify()



menubar = tk.Menu(root, tearoff=0)
filemenu = tk.Menu(menubar, tearoff=0)
filemenu.add_command(label="Quit", command=root.quit)
menubar.add_cascade(label="File", menu=filemenu)
root.config(menu=menubar)

# Equipment

tk.Label(root,text="Spectrum Analyzer:").place(x=20, y=40, anchor='w')
tk.Label(root,text=sa_identity['Manufacturer']).place(x=200, y=40, anchor='w')
tk.Label(root,text=sa_identity['Model']).place(x=400, y=40, anchor='w')
tk.Label(root,text=sa_identity['Serial']).place(x=600, y=40, anchor='w')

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
tk.Label(root,text="Fundamental:").place(x=20, y=120, anchor='w')
f1e = tk.Entry(root,width=8, textvariable=f1, validate='key', validatecommand=(pos_float_reg, "%P"))
f1e.insert(0,str(float(f1)/1E6))
f1e.place(x=200, y=120, anchor='w')
tk.Label(root,text='MHz').place(x=280, y=120, anchor='w')

# Highest Harmonic
tk.Label(root,text="Highest Harmonic:").place(x=20, y=160, anchor='w')
hhe = tk.Entry(root,width=8, textvariable=highest_harmonic, validate='key', validatecommand=(pos_float_reg, "%P"))
hhe.insert(0, highest_harmonic)
hhe.place(x=200, y=160, anchor='w')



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

# Get data button
get_data_b = tk.Button(root, text="Get Data", command=get_data)
get_data_b.place(x=20, y=320)


root.mainloop()


sys.exit(0)




