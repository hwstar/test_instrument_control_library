#!/usr/bin/python3
import sys
import time
import math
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
parser.add_argument("--points", type=int, help="Number of points per octave", default=10)
parser.add_argument("--start", type=int, help="Start frequency in Hz", default=20)
parser.add_argument("--stop", type=int, help="Stop frequency in Hz", default=3500)
parser.add_argument("--amplitude", type=float, help="Sweep amplitude in volts", default=1.0)
parser.add_argument('--log-sweep', action=argparse.BooleanOptionalAction, help="Display logarithmic bode plot")
parser.add_argument('--fifty-ohms', action=argparse.BooleanOptionalAction, help="Set signal generator output to 50 ohms")
parser.add_argument("--host", type=str, help="specify a host name or IP address for the mso5000",default='RIGOL_MSO5000')
parser.add_argument("--screenshot", type=str, help="specify a file name for the screenshot",default=None)
args = parser.parse_args()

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

scope.set_channel_probe_atten(1, mso5000.Channels.CH_1)
scope.set_channel_probe_atten(1, mso5000.Channels.CH_2)
scope.set_bode_plot_ref_in(mso5000.Channels.CH_1)
scope.set_bode_plot_ref_out(mso5000.Channels.CH_2)
scope.set_bode_plot_fifty_ohms(args.fifty_ohms)
scope.set_bode_plot_start_freq(args.start)
scope.set_bode_plot_stop_freq(args.stop)
scope.set_bode_plot_sweep_points(args.points)
scope.set_bode_plot_amplitude_invariant(False)
scope.set_bode_plot_sweep_amplitude(args.amplitude)
scope.set_bode_plot_log_sweep_type(args.log_sweep)
scope.set_bode_plot_enable(True)

magnitude = math.ceil(math.log10(args.stop-args.start))
sleep_time = 10+(int(args.points * 1.6 * magnitude))
sleep_time_counter = sleep_time
print(f"Waiting for {sleep_time} seconds")
print("Waiting for measurement to complete...", end='')
while sleep_time_counter:
    print(f"Wait time remaining: {sleep_time_counter:-8d}", end = '\r')
    sleep_time_counter = sleep_time_counter - 1
    time.sleep(1)
if args.screenshot is not None:
    print("\nTaking screenshot of scope display...", end='')
    scope.save_screendump(args.screenshot)
    print("Screenshot saved")
print()
print("Completed")
print()
print(f"Points per decade of frequency: {args.points}")
print(f"Start Frequency: {args.start}")
print(f"Stop Frequency: {args.stop}")
print(f"Sweep Amplitude: {args.amplitude}")
yesno = "Yes" if args.fifty_ohms is True else "No"
print(f"Signal generator source impedance 50 ohms: {yesno}")

print()
print(f"Gain Margin: {scope.get_bode_plot_gain_margin_db()} dB")
print(f"Gain Margin Frequency: {scope.get_bode_plot_gain_margin_freq()} Hz")
print(f"Phase Margin: {scope.get_bode_plot_phase_margin_db()} dB")
print(f"Phase Margin Frequency: {scope.get_bode_plot_phase_margin_freq()} Hz")
scope.set_bode_plot_enable(False)
print()
print("Finished")






