from test_instrument_control_library.instrument import *

class mso5000(instrument):

    """This class controls a RIGOL MSO5000 Scope"""

    def _valid_measurement_item(self,item):
        if item not in {"VMAX","VMIN","VPP","VTOP","VBAS","VAMP","VAVG",
                        "VRMS","OVER","PRES","MAR","MPAR",
                        "PER","FREQ","RTIM","FTIM","PWID",
                        "NWID","PDUT","TVMAX","TVMIN","PSL",
                        "NSL","VUPP","VMID","VLOW","VAR",
                        "PVRM","PPUL","NPUL","PEDG","NEDS",
                        "RRD","RFD","FRD","FFD","RRPH","RFPH","FFPH"}:
            return False
        return True

    def rst(self):
        return self.write("*RST")

    def __init__(self, resourcehost):

        instrument.__init__(self, resourcehost)

        iid = self.identify()
        if not (iid["Manufacturer"].startswith("RIGOL TECHNOLOGIES") and iid["Model"].startswith("MSO50")):
            raise InstrumentError("Instrument Manufacturer/Model Number Mismatch, " + iid["Manufacturer"])
        self.rst()


    def lock(self, state=False):
        val = 1 if state is True else 0
        return self.write(f":SYST:LOCK {val}")

    def set_acquire_mem_depth(self, size='AUTO'):
        if size not in ["AUTO","1k","10k,100k","1M","10M","25M","50M","100M","200M"]:
            raise InstrumentError("Invalid acquire memory depth")
        return self.write(f":ACQ:MDEP {size}")
        pass

    def set_channel_display(self, state=True, channel=1):
        st = "ON" if state is True else "OFF"
        return self.write(f":CHAN{channel}:DISP {st}")

    def set_time_perdiv(self, val=1E-3):
        return self.write(f":TIM:MAIN:SCAL {val}")

    def set_channel_position_calib(self, position=0.0, channel=1):
        return self.write(f":CHAN{channel}:POS {position}")

    def set_channel_offset(self, offset=0.0, channel=1):
        return self.write(f":CHAN{channel}:OFFS {offset}")

    def set_channel_volts_perdiv(self, val=1.0, chan=1):
        if val not in [0.0005, 0.001, 0.002, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1, 2, 5, 10, 20, 50, 100]:
            raise InstrumentError("Invalid vertical scale value")
        return self.write(f":CHAN{chan}:SCAL {val}")

    def set_channel_invert(self, state=False, channel=1):
        st = "ON" if state is True else "OFF"
        return self.write(f":CHAN{channel}:INV {st}")

    def set_channel_probe_atten(self, atten=10, chan=1):
        """ Set the probe attenuation"""
        if atten not in [0.0001, 0.0002, 0.0005, 0.001, 0.002, 0.005, 0.1,0.2,0.5,1,2,5,10,20,50,100,200,500,1000,2000,5000,10000, 20000, 50000]:
            raise InstrumentError("Invalid probe attenuation value")
        return self.write(f":CHAN{chan}:PROB {atten}")

    def set_channel_coup(self, coupling="DC", chan=1):
        if coupling not in ["AC","DC","GND"]:
            raise InstrumentError("Invalid channel coupling value")
        return self.write(f":CHAN{chan}:COUP {coupling}")

    def set_channel_bandwidth(self, bw , chan=1):
        if bw not in ["20M", "100M", "200M", "OFF"]:
            raise InstrumentError("Invalid channel bandwidth")
        return self.write(f":CHAN{chan}:{bw}")

    def set_channel_units(self, units="VOLT", chan=1):
        if units not in ["VOLT","VOLTAGE","WATT","AMPERE","AMP","UNKNOWN","UNKN"]:
            raise InstrumentError("Invalid channel unit")
        return self.write(f":CHAN{chan}:UNIT {units}")

    def run(self):
        return self.write(":RUN")

    def stop(self):
        return self.write(":STOP")

    def single(self):
        return self.write(":SING")

    def set_trigger_mode(self, mode):
        if mode not in ["EDGE","PULSE","PULS","SLOPE","SLOP","VIDEO","VID","PATTERN","PAT",
                        "DURATION","DUR","TIMEOUT","TIM","RUNT","WINDOW","WIND","DELAY",
                        "DEL","SETUP","SET","NEDGE","RS232","IIC","SPI","CAN","FLEXRAY",
                        "FLEX","LIN","IIS","M1553"]:
            raise InstrumentError("Invalid trigger mode")
        return self.write(f":TRIG:MODE {mode}")

    def set_trigger_coup(self, coup):
        if coup not in ["AC","DC","LFREJECT","LFR","HFREJECT","HFR"]:
            raise InstrumentError("Invalid trigger coupling")
        return self.write(f":TRIG:COUP {coup}")

    def get_trigger_status(self):
        return self._ask(":TRIG:STAT")

    def set_trigger_sweep(self, sweep):
        if sweep not in ["AUTO","NORMAL","NORM","SINGLE","SING"]:
            raise InstrumentError("Invalid trigger sweep")
        return self.write(f":TRIG:SWE {sweep}")

    def set_trigger_source(self, source):
        if source not in ["D0","D1","D2","D3","D4","D5","D6","D7",
                          "D8","D9","D10","D11","D12","D13","D14","D15",
                          "CHANNEL1","CHAN1","CHANNEL2","CHAN2",
                          "CHANNEL3","CHAN3","CHANNEL4","CHAN4","ACLINE","ACL"]:
            raise InstrumentError("Invalid trigger source")
        return self.write(f":TRIG:EDGE:SOUR {source}")

    def set_trigger_slope(self,slope):
        if slope not in ["POSITIVE","POS","NEGATIVE","NEG","RFALI","RFAL"]:
            raise InstrumentError("Invalid trigger slope")
        return self.write(f":TRIG:EDGE:SLOPE {slope}")

    def set_trigger_level(self, level=0.0):
        return self.write(f":TRIG:EDGE:LEV {level}")

    def arm_trigger(self):
        pass

    def save_screendump(self, filename):
        """Save a screendump to a file. Screendump file is in .bmp format"""

        f = open(filename, "wb")
        max_tries = 6
        len_res = 0
        tries = 0
        res = None
        while len_res <= 12 and tries < max_tries:
            res = self._ask_read_raw(':DISP:DATA?')
            len_res = len(res)
            tries = tries + 1

        if tries >= max_tries:
            self.debug_log("Screendump download retries exceeded")
            return False
        self.debug_log(f"Tries: {tries}")
        self.debug_log(f"Length = {len_res}")
        # Split the header and data into separate arrays
        header = res[0:11]
        self.debug_log(f"Header: {header}") # Debug
        data = res[11:]
        # Get size from header
        size = int(header[2:])
        self.debug_log(f"Size: {size}")
        # Open the file to write the bitmap info into
        f = open(filename, "wb")
        # Write the bitmap info into the file
        f.write(data)
        # Set the file size to what was sent in the header
        f.truncate(size)
        # Close the file
        f.close()
        return True

    def console(self):
        self._console("RIGOL MSO5000")

    #
    # Bode plot methods
    #

    def set_bode_plot_enable(self, enable=False):
        return self.write(f":BOD:ENAB {self.on_off(enable)}")

    def set_bode_plot_disp_type(self, chart=False):
        chart_type = "DISP_WAVE"
        if chart:
            chart_type = "DISP_CHART"
        return self.write(f":BOD:DISP {chart_type}")

    def set_bode_plot_log_sweep_type(self, log_sweep=False):
        log_sweep = "LINE_SWEEP"
        if log_sweep:
            log_sweep = "LOG_SWEEP"
        return self.write(f":BOD:SWE {log_sweep}")

    def set_bode_plot_ref_in(self, channel):
        return self.write(f":BOD:REFIN CHANNEL{channel}")

    def set_bode_plot_ref_out(self, channel):
        return self.write(f":BOD:REFOUT CHANNEL{channel}")

    def set_bode_plot_fifty_ohms(self, fifty_ohms=False):
        param = "OMEG"
        if fifty_ohms:
            param = "FIFT"
        return self.write(f":BOD:IMP {param}")

    def set_bode_plot_start_freq(self, freq):
        return self.write(f":BOD:STAR {freq}")

    def set_bode_plot_stop_freq(self, freq):
        return self.write(f":BOD:STOP {freq}")

    def set_bode_plot_sweep_points(self, points):
        return self.write(f":BOD:POINT {points}")

    def set_bode_plot_amplitude_invariant(self, invariant=False):
        # Enable this to set different voltage amplitudes for ranges
        return self.write(f":BOD:VOLT:PROF {self.on_off(invariant)}")

    def set_bode_plot_sweep_amplitude(self, volts, range="ALL"):
        if range not in {"ALL", "F10HZ", "F100HZ", "F1KHZ", "F10KHZ", "F100KHZ", "F1MHZ", "F10MHZ", "F25MHZ"}:
            raise InstrumentError("Invalid bode plot frequency range")
        return self.write(f":BOD:VOLT {volts},  {range}")

    def get_bode_plot_gain_margin_db(self):
        return self._ask("BOD:GMAR?")

    def get_bode_plot_gain_margin_freq(self):
        return self._ask("BOD:GMAR:FREQ?")

    def get_bode_plot_phase_margin_db(self):
        return self._ask("BOD:PMAR?")

    def get_bode_plot_phase_margin_freq(self):
        return self._ask("BOD:PMAR:FREQ?")

#
# Measure commands
#

    def set_measurement_analog_channel(self, channel):
        if (not isinstance(channel, int)) or channel < 0:
            raise InstrumentError(f"Invalid analog channel: {channel}")
        return self.write(f":MEAS:SOUR CHAN{channel}")

    def measurement_clear(self, item = "ALL"):
        if (not self._valid_measurement_item(item)) and item != "ALL":
            raise InstrumentError(f"Invalid measurement item: {item}")
        return self.write(f":MEAS:CLEAR {item}")

    def set_measurement_mode(self, mode="NORM"):
        if mode != "NORM" and mode != "PREC":
            raise InstrumentError("Invalid measurement mode")
        return self.write(f":MEAS:MODE {mode}")

    def set_measurement_category(self,category="VERT"):
        index = -1
        for i, t_category in enumerate({"HORIZ", "VERT", "OTHER"}):
            if category == t_category:
                index = i
        return self.write(f":MEAS:CAT {index}")

    def measure_item(self, channel, item_name="VRMS"):
        return self.ask(f":MEAS:ITEM? {item_name},CHAN{channel}")













