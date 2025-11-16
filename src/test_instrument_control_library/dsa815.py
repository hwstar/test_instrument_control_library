from  test_instrument_control_library.instrument import *
from enum import Enum
import time


class Presets(Enum):
    PS_FACTORY = "FACTORY"
    PS_USER1 = "USER1"
    PS_USER2 = "USER2"
    PS_USER3 = "USER3"
    PS_USER4 = "USER4"
    PS_USER5 = "USER5"
    PS_USER6 = "USER6"


class Accuracy(Enum):
    AC_NORM = "NORM"
    AC_ACC = "ACC"


class Peak_Table_Threshold(Enum):
    PT_NORMAL = "NORM"
    PT_DL_MORE = "DLM"
    PT_DL_LESS = "DLL"

class Amp_Freq(Enum):
    PT_AMPLITUDE = "AMP"
    PT_FREQUENCY = "FREQ"

class On_Off(Enum):
    OO_ON = "ON"
    OO_OFF = "OFF"



class dsa815(instrument):
    """This class controls a Rigol DSA815 spectrum analyzer"""

    def rst(self):
        self._write("*RST")

    def __init__(self, resourcehost):
        instrument.__init__(self, resourcehost)

        iid = self.identify()
        instrument.__init__(self, resourcehost)

        iid = self.identify()
        if not (iid["Manufacturer"].startswith("Rigol Technologies") and iid["Model"].startswith("DSA8")):
            raise InstrumentError("Instrument Manufacturer/Model Number Mismatch, " + iid["Manufacturer"])
        self.rst()


    def write(self, message):
        """ Write a command to the DSA815 """
        # DSA815 quirk: Override write method to wait for command completion after every write command
        super().write(message)
        self.wait()


    def console(self):
        """Debugging console"""
        self._console("Rigol Dsa815")

    def sys_preset(self, p_type=Presets.PS_FACTORY):
        """Execute a System preset"""
        self.write(":SYST:PRES:TYP: {type}".format(type=p_type.value))

    def set_single_sweep(self):
        self.write(":INIT:CONT OFF")

    def set_continuous_sweep(self):
        self.write(":INIT:CONT ON")

    def sweep_restart(self):
        self.write("INIT:REST")

    def trigger_single_sweep(self):
        self.write(":INIT:IMM")

    def set_sweep_accuracy(self, accuracy=Accuracy.AC_NORM):
        """Set the sweep accuracy"""
        self.write(f":SENS:SWE:TIME:AUTO:RUL:{accuracy.value}")

    def set_span_hz(self, span):
        """Set the frequency span"""
        if span > 1.5E9 or span < 0:
            raise InstrumentError("Span value out of range")
        self.write(f":SENS:FREQ:SPAN {span}")

    def set_start_freq_hz(self, start):
        if start > 1.5E9 or start < 0:
            raise InstrumentError("Start frequency value out of range")
        self.write(f":SENS:FREQ:START {start}")

    def set_stop_freq_hz(self, stop):
        if stop > 1.5E9 or stop < 0:
            raise InstrumentError("Stop frequency value out of range")
        self.write(f":SENS:FREQ:STOP {stop}")

    def set_center_freq_hz(self, center):
        """Set the center frequency"""
        if center > 1.5E9 or center < 0:
            raise InstrumentError("Center frequency value out of range")
        self.write(f":SENS:FREQ:CENT {center}")

    def set_atten_db(self, atten):
        """Set the input attenuator"""
        if atten == "AUTO":
            self.write(":SENS:POW:RF:ATT:AUTO ON")
        else:
            if int(atten) < 0 or int(atten) > 30:
                raise InstrumentError("Attenuation value out of range")
            self.write(f":SENS:POW:RF:ATT {atten}")

    def set_ref_level_db(self, ref_level):
        """ Set the reference level"""
        if int(ref_level) < -100  or int(ref_level > 20):
            raise InstrumentError("Reference level value out of range")
        self.write(f":DISP:WIN:TRAC:Y:SCAL:RLEV {ref_level}")

    def set_ref_offset_db(self, ref_offset):
        """ Set the reference offset"""
        if int(ref_offset) < -300 or int(ref_offset) > 300:
            raise InstrumentError("Reference offset value out of range")
        self.write(f":DISP:WIN:TRAC:Y:SCAL:RLEV:OFFS {ref_offset}")


    def set_rbw_hz(self, bw):
        """Set Resolution Bandwidth"""
        allowable_bandwidths = [10, 30, 100, 300, 1000, 3000, 10000, 30000, 100000, 300000, 1000000]
        error_string = "Invalid bandwidth value"
        if bw != "AUTO":
            if not isinstance(bw, int):
                if not bw.isdigit():
                    raise InstrumentError(error_string)
                bw = int(bw)
            if bw not in allowable_bandwidths:
                raise InstrumentError(error_string)
        self.write(f":SENS:BAND:RES {bw}")

    def set_vbw_hz(self, bw):
        """Set Video Bandwidth"""
        allowable_bandwidths = [10, 30, 100, 300, 1000, 3000, 10000, 30000, 100000, 300000, 1000000]
        error_string = "Invalid bandwidth value"
        if bw != "AUTO":
            if not isinstance(bw, int):
                if not bw.isdigit():
                    raise InstrumentError(error_string)
                bw = int(bw)
            if bw not in allowable_bandwidths:
                raise InstrumentError(error_string)
        self.write(f":SENS:BAND:VID {bw}")

    def get_peak_data(self):
        """Get the peak data from the peak table"""
        return self.ask(":TRAC:MATH:PEAK:DATA?")

    def get_peak_points(self):
        """ Get the number of points in the peak table"""
        return self.ask(":TRAC:MATH:PEAK:POIN?")

    def set_peak_table_state(self, state=On_Off.OO_OFF):
        """ Enable or disable the peak table state"""
        self.write(f":TRAC:MATH:PEAK:TABL:STAT {state.value}")

    def set_peak_table_threshold(self, method=Peak_Table_Threshold.PT_NORMAL):
        """ Set the peak table sorting method"""
        self.write(f":TRAC:MATH:PEAK:THR {method.value}")

    def set_peak_table_sorting_method(self, method=Amp_Freq.PT_FREQUENCY):
        """ Set the peak table sorting method"""
        self.write(f":TRAC:MATH:PEAK:TABL:SORT {method.value}")

    def set_display_line_dbm(self, level=0):
        """ Set the display line"""
        self.write(f":DISP:WIN:TRAC:Y:DLIN {level}")

    def set_preamp_on_off(self, state=On_Off.OO_OFF):
        """Disable the built in preamp"""
        self.write(f":SENS:POW:RF:GAIN {state}")

    def save_screendump(self, file, advanced_mode=False):
        """Save a .bmp screenshot to a file"""
        cont_mode = True
        if not advanced_mode:
            # Get cont mode
            cont_mode = self.ask(":INIT:CONT?")
            # Set cont mode off
            self.write(":INIT:CONT 0")
            # Wait for cont mode to get switched off
            time.sleep(1)
        # Retrieve the header and data for the snapshot
        # Note: This can take 10's of seconds to complete
        res = self._ask_read_raw(":PRIV:SNAP?")
        # Split the header and data into separate arrays
        header = res[0:11]
        data = res[11:]
        # Get size from header
        size = int(header[2:])
        # Open the file to write the bitmap info into
        f = open(file, "wb")
        # Write the bitmap info into the file
        f.write(data)
        # Set the file size to what was sent in the header
        f.truncate(size)
        # Close the file
        f.close()
        if not advanced_mode:
            # Restore the previous cont mode state
            self._write(f':INIT:CONT {cont_mode}')
            # Set local mode
            self._write(":SYST:COMM:BRMT 0")
        return


if __name__ == "__main__":
    spec_an = dsa815("dsa815")
    spec_an.set_atten_db(0)
    spec_an.set_preamp_on_off()
    spec_an.set_center_freq_hz(440E6)
    spec_an.set_span_hz(20E6)
    spec_an.save_screendump("/tmp/dsa815.bmp")

    spec_an.close()

