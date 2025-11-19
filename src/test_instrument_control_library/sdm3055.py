from  test_instrument_control_library.instrument import *
from enum import Enum

class Ac_Dc(Enum):
    AC = "AC"
    DC = "DC"

class Mrange_Voltage(Enum):
    AUTO = "AUTO"
    MV200 = "0.2"
    V2 = "2"
    V20 = "20"
    V200 = "200"
    V1000 = "1000"

class Mrange_Capacitance(Enum):
    AUTO = "AUTO"
    NF2 = "2E-9"
    NF20 = "20E-9"
    UF2 = "2E-6"
    UF20 = "20E-6"
    UF200 = "200E-6"
    UF2000 = "2E-3"
    UF20000 = "20E-3"
    UF100000 = "100E-3"

class Mrange_Current(Enum):
    AUTO = "AUTO"
    UA600 = "600E-6"
    MA60 = "60E-3"
    MA600 = "600E-3"
    A6 = "6"
    A10 = "10"

class Mrange_Resistance(Enum):
    AUTO = "AUTO"
    OHM200 = "200"
    KOHM2 = "2000"
    KOHM20 = "20000"
    KOHM200 = "200000"
    MOHM1 = "1000000"
    MOHM10 = "10000000"
    MOHM100 = "100000000"


class sdm3055(instrument):
    """This class controls a Siglent SDM3055 bench DVM"""
    def __init__(self, resourcehost):

        instrument.__init__(self,resourcehost)

        iid = self.identify()
        if not (iid["Manufacturer"].startswith("Siglent Technologies") and iid["Serial"].startswith("SDM3")):
            raise InstrumentError("Instrument Manufacturer/Model Number Mismatch, " + iid["Manufacturer"])

    def measure_voltage(self, acdc=Ac_Dc.DC, mrange=Mrange_Voltage.AUTO):
        """Measure voltage"""
        return self._ask(f'MEAS:VOLT:{acdc.value}? {mrange.value}')

    def measure_current(self, acdc=Ac_Dc.DC, mrange=Mrange_Current.AUTO):
        """Measure current"""
        return self._ask(f'MEAS:CURR:{acdc.value}? {mrange.value}')

    def measure_2wire_resistance(self, mrange=Mrange_Resistance.AUTO):
        """Measure 2 wire resistance"""
        return self._ask(f'MEAS:RES? {mrange.value}')

    def measure_4wire_resistance(self, mrange=Mrange_Resistance.AUTO):
        """Measure 4 wire resistance"""
        return self._ask(f'MEAS:FRES? {mrange.value}')

    def measure_capacitance(self, mrange=Mrange_Capacitance.AUTO):
        """Measure capacitance"""
        return self._ask(f'MEAS:CAP? {mrange.value}')

    def measure_diode(self):
        """Measure diode"""
        return self._ask('MEAS:DIOD?')

    def measure_frequency(self):
        """Measure frequency"""
        return self._ask('MEAS:FREQ?')

    def console(self):
        """Enter text console"""
        self._console("Siglent SDM3055")



if __name__ == "__main__":


    dvm = sdm3055("SIGLENT_SDM3055")

    print(dvm.measure_voltage())

    dvm.close()