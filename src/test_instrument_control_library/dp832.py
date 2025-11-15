from  test_instrument_control_library.instrument import *
from enum import Enum

class Channels(Enum):
    CH_1 = 1
    CH_2 = 2
    CH_3 = 3

class dp832(instrument):
    "This class controls a Rigol DP832 lab power supply"

    def rst(self):
        self._write("*RST")

    def __init__(self, resource_host):

        instrument.__init__(self, resource_host)

        iid = self.identify()
        if not (iid["Manufacturer"].startswith("RIGOL TECHNOLOGIES") and iid["Model"] == "DP832"):
            raise InstrumentError("Instrument Manufacturer/Model Number Mismatch, " + iid["Manufacturer"])
        self.rst()

    def channel_setup(self, chan=Channels.CH_1, voltage=0.5, current=0.1, enabled = False, protection_state = False, protection_current=0.1):
        "Set up the commonly used parameters"
        self.channel_off(chan)
        self.set_voltage(voltage, chan)
        self.set_current(current)
        self.set_protection_current(protection_current)
        if protection_state:
            self.set_current_protect_on()
        else:
            self.set_current_protect_off()
        if enabled:
            self.channel_on(chan)

    def channel_select(self, chan=Channels.CH_1):
        "Select a channel"
        self._write(f':INST CH{chan.value}')

    def set_voltage(self, voltage=0.5, chan=Channels.CH_1):
        "Set voltage"
        self.channel_select(chan)
        self._write(f':VOLT {voltage}')

    def set_current(self, current=0.1, chan=Channels.CH_1):
        "Set Current"
        if chan:
            self.channel_select(chan=Channels.CH_1)
        self._write(f':CURR {current}')

    def set_protection_current(self, current=0.5, chan=Channels.CH_1):
        "Set Protection Current"
        self.channel_select(chan)
        self._write(f':CURR:PROT {current}')

    def set_current_protect_off(self, chan=Channels.CH_1):
        "Disable current protection feature"

        self.channel_select(chan)
        self._write(':CURR:PROT:STAT OFF')

    def set_current_protect_on(self, chan=Channels.CH_1):
        "Enable current protection feature"

        self.channel_select(chan)
        self._write(':CURR:PROT:STAT ON')

    def channel_off(self, chan=Channels.CH_1):
        "Turn a channel off"
        self._write(f':OUTP CH{chan.value},OFF')

    def channel_on(self, chan=Channels.CH_1):
        "Turn a channel on"
        self._write(f':OUTP CH{chan.value},ON')

    def all_channels_off(self):
        "Turn off all channels"
        for chan in range(1,4):
            self._write(':OUTP CH'+str(chan))

    def get_power(self, chan=Channels.CH_1):
        "Return power measurement"
        self.channel_select(chan)
        return self._ask(":MEAS:POWE?")

    def get_current(self, chan=Channels.CH_1):
        "Return current measurement"
        self.channel_select(chan)
        return self._ask(":MEAS:CURR?")

    def get_voltage(self, chan=Channels.CH_1):
        "Return current measurement"
        self.channel_select(chan)
        return self._ask(":MEAS:VOLT?")


if __name__ == "__main__":
    # Test code

    powersupply = dp832("dp832")
    powersupply.channel_setup(Channels.CH_1, 15, 0.5)
    powersupply.channel_setup(Channels.CH_2, 15, 0.5)
    powersupply.channel_setup(Channels.CH_3, 3.3, 1, False, True, 1.1)

    powersupply.close()
