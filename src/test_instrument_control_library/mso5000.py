from test_instrument_control_library.instrument import *
from enum import Enum


class MemDepth(Enum):
    MD_AUTO = "AUTO"
    MD_1K = "1k"
    MD_10K = "10k"
    MD_100K = "100k"
    MD_1M = "1M"
    MD_25M = "25M"
    MD_50M = "50M"
    MD_100M = "100M"
    MD_200M = "200M"

class Coupling(Enum):
    CP_AC = "AC"
    CP_DC = "DC"
    CP_GND = "GND"

class ChannelBandwidths(Enum):
    CB_20M = "20M"
    CB_100M = "100M"
    CB_200M = "200M"
    CB_OFF = "OFF"

class ChannelUnits(Enum):
    CU_VOLT = "VOLT"
    CU_WATT = "WATT"
    CU_AMP = "AMP"
    CU_UNKNOWN = "UNKNOWN"

class TriggerMode(Enum):
    TM_EDGE = "EDGE"
    TM_PULSE = "PULSE"
    TM_SLOPE = "SLOPE"
    TM_VIDEO = "VIDEO"
    TM_PATTERN = "PATTERN"
    TM_DURATION = "DURATION"
    TM_TIMEOUT = "TIMEOUT"
    TM_RUNT = "RUNT"
    TM_WINDOW = "WINDOW"
    TM_DELAY = "DELAY"
    TM_SETUP = "SETUP"
    TM_NEDGE = "NEDGE"
    TM_RS232 = "RS232"
    TM_IIC = "IIC"
    TM_SPI = "SPI"
    TM_CAN = "CAN"
    TM_FLEXRAY = "FLEXRAY"
    TM_LIN = "LIN"
    TM_IIS = "IIS"
    TM_M1553 = "M1553"


class TriggerCoupling(Enum):
    TC_AC = "AC"
    TC_DC = "DC"
    TC_LFREJECT = "LFREJECT"
    TC_HFREJECT = "HFREJECT"


class TriggerSweep(Enum):
    TW_AUTO = "AUTO"
    TW_NORMAL = "NORM"
    TW_SINGLE = "SING"

class TriggerSource(Enum):
    TS_D0 = "D0"
    TS_D1 = "D1"
    TS_D2 = "D2"
    TS_D3 = "D3"
    TS_D4 = "D4"
    TS_D5 = "D5"
    TS_D6 = "D6"
    TS_D7 = "D7"
    TS_D8 = "D8"
    TS_D9 = "D9"
    TS_D10 = "D10"
    TS_D11 = "D11"
    TS_D12 = "D12"
    TS_D13 = "D13"
    TS_D14 = "D14"
    TS_D15 = "D15"
    TS_CH1 = "CHAN1"
    TS_CH2 = "CHAN2"
    TS_CH3 = "CHAN3"
    TS_CH4 = "CHAN4"
    TS_ACLINE = "ACL"

class TriggerSlope(Enum):
    TL_POSITIVE = "POS"
    TL_NEGATIVE = "NEG"
    TL_RISE_FALL = "RFAL"

class MeasurementItem(Enum):
    MI_VMAX = "VMAX"
    MI_VMIN = "VMIN"
    MI_VPP = "VPP"
    MI_VTOP = "VTOP"
    MI_VBAS = "VBAS"
    MI_VAMP = "VAMP"
    MI_VAVG = "VAVG"
    MI_VRMS = "VRMS"
    MI_OVER = "OVER"
    MI_PRES = "PRES"
    MI_MAR = "MAR"
    MI_MPAR = "MPAR"
    MI_PER = "PER"
    MI_FREQ = "FREQ"
    MI_RTIM = "RTIM"
    MI_FTIM = "FTIM"
    MI_PWID = "PWID"
    MI_NWID = "NWID"
    MI_PDUT = "PDUT"
    MI_TVMAX = "TVMAX"
    MI_TVMIN = "TVMIN"
    MI_PSL = "PSL"
    MI_NSL = "NSL"
    MI_VUPP = "VUPP"
    MI_VMID = "VMID"
    MI_VLOW = "VLOW"
    MI_VAR = "VAR"
    MI_PVRM = "PVRM"
    MI_PPUL = "PPUL"
    MI_NPUL = "NPUL"
    MI_PEDG = "PEDG"
    MI_NEDS = "NEDS"
    MI_RRD = "RRD"
    MI_RFD = "RFD"
    MI_FRD = "FRD"
    MI_FFD = "FFD"
    MI_RRPH = "RRPH"
    MI_RFPH = "RFPH"
    MI_FFPH = "FFPH"
    MI_ALL = "ALL"

class BodePlotSweepAmplitude(Enum):
   BP_ALL = "ALL"
   BP_F10HZ = "F10HZ"
   BP_F100HZ = "F100HZ"
   BP_F1KHZ = "F1KHZ"
   BP_F10KHZ = "F10KHZ"
   BP_F100KHZ = "F100KHZ"
   BP_F1MHZ = "F1MHZ"
   BP_F10MHZ = "F10MHZ"
   BP_F25MHZ = "F25MHZ"


class MeasurementCategory(Enum):
    MC_HORIZ = 0
    MC_VERT = 1
    MC_OTHER = 2

class MeasurementMode(Enum):
    MM_NORM = "NORM"
    MM_PREC = "PREC"

class Channels(Enum):
    CH_1 = 1
    CH_2 = 2
    CH_3 = 3
    CH_4 = 4

class mso5000(instrument):
    """This class controls a RIGOL MSO5000 Scope"""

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

    def set_acquire_mem_depth(self, size=MemDepth.MD_AUTO):
        return self.write(f":ACQ:MDEP {size.value}")

    def set_channel_display(self, state=True, chan=Channels.CH_1):
        st = "ON" if state is True else "OFF"
        return self.write(f":CHAN{chan.value}:DISP {st}")

    def set_time_perdiv(self, val=1E-3):
        return self.write(f":TIM:MAIN:SCAL {val}")

    def set_channel_position_calib(self, position=0.0, chan=Channels.CH_1):
        return self.write(f":CHAN{chan.value}:POS {position}")

    def set_channel_offset(self, offset=0.0, chan=Channels.CH_1):
        return self.write(f":CHAN{chan.value}:OFFS {offset}")

    def set_channel_volts_perdiv(self, val=1.0, chan=Channels.CH_1):
        if val not in [0.0005, 0.001, 0.002, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1.0, 2.0, 5.0, 10.0, 20.0, 50.0, 100.0]:
            raise InstrumentError("Invalid vertical scale value")
        return self.write(f":CHAN{chan.value}:SCAL {val}")

    def set_channel_invert(self, state=False, chan=Channels.CH_1):
        st = "ON" if state is True else "OFF"
        return self.write(f":CHAN{chan.value}:INV {st}")

    def set_channel_probe_atten(self, atten=10, chan=Channels.CH_1):
        """ Set the probe attenuation"""
        if atten not in [0.0001, 0.0002, 0.0005, 0.001, 0.002, 0.005, 0.1,
                         0.2, 0.5, 1.0, 2.0, 5.0, 10.0, 20.0, 50.0, 100.0,
                         200.0, 500.0, 1000.0, 2000.0, 5000.0, 10000.0, 20000.0, 50000.0]:
            raise InstrumentError("Invalid probe attenuation value")
        return self.write(f":CHAN{chan.value}:PROB {atten}")

    def set_channel_coup(self, coupling=Coupling.CP_DC, chan=1):
        return self.write(f":CHAN{chan}:COUP {coupling.value}")

    def set_channel_bandwidth(self, bandwidth=ChannelBandwidths.CB_20M , chan=1):
        return self.write(f":CHAN{chan}:{bandwidth.value}")

    def set_channel_units(self, units=ChannelUnits.CU_VOLT, chan=1):
        return self.write(f":CHAN{chan}:UNIT {units.value}")

    def run(self):
        return self.write(":RUN")

    def stop(self):
        return self.write(":STOP")

    def single(self):
        return self.write(":SING")

    def set_trigger_mode(self, mode=TriggerMode.TM_EDGE):
        return self.write(f":TRIG:MODE {mode.value}")

    def set_trigger_coup(self, coupling=TriggerCoupling.TC_DC):
        return self.write(f":TRIG:COUP {coupling.value}")

    def get_trigger_status(self):
        return self._ask(":TRIG:STAT")

    def set_trigger_sweep(self, sweep=TriggerSweep.TW_AUTO):
        return self.write(f":TRIG:SWE {sweep.value}")

    def set_trigger_source(self, source=TriggerSource.TS_CH1):
        return self.write(f":TRIG:EDGE:SOUR {source.value}")

    def set_trigger_slope(self, slope=TriggerSlope.TL_POSITIVE):
        return self.write(f":TRIG:EDGE:SLOPE {slope.value}")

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

    def set_bode_plot_ref_in(self, chan=Channels.CH_1):
        return self.write(f":BOD:REFIN CHANNEL{chan.value}")

    def set_bode_plot_ref_out(self, chan=Channels.CH_1):
        return self.write(f":BOD:REFOUT CHANNEL{chan.value}")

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

    def set_bode_plot_sweep_amplitude(self, volts, sweep_range=BodePlotSweepAmplitude.BP_ALL):
        return self.write(f":BOD:VOLT {volts}, {sweep_range.value}")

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

    def set_measurement_analog_channel(self, chan=Channels.CH_1):
        return self.write(f":MEAS:SOUR CHAN{chan.value}")

    def measurement_clear(self, item=MeasurementItem.MI_ALL):
        return self.write(f":MEAS:CLEAR {item.value}")

    def set_measurement_mode(self, mode=MeasurementMode.MM_NORM):
        return self.write(f":MEAS:MODE {mode.value}")

    def set_measurement_category(self,category=MeasurementCategory.MC_VERT):
        return self.write(f":MEAS:CAT {category.value}")

    def measure_item(self, chan=Channels.CH_1, item=MeasurementItem.MI_VRMS):
        if item == MeasurementItem.MI_ALL:
            raise InstrumentError("Invalid Measurement Item")
        return self.ask(f":MEAS:ITEM? {item.value},CHAN{chan.value}")













