import time
import math
import struct
from test_instrument_control_library.instrument import *
from enum import Enum


class Channels(Enum):
    CH_1 = 1
    CH_2 = 2


class OnOff(Enum):
    OO_ON = "ON"
    OO_OFF = "OFF"


class sdg1032x(instrument):
    """This class controls a Siglent 1032X arbitrary waveform generator"""

    def rst(self):
        self._write("*RST")
        self.output_on_off(OnOff.OO_OFF, Channels.CH_1)
        self.output_on_off(OnOff.OO_OFF, Channels.CH_2)

    def __init__(self, resourcehost):

        instrument.__init__(self, resourcehost)

        iid = self.identify()
        if not (iid["Manufacturer"].startswith("Siglent Technologies") and iid["Model"].startswith("SDG1032X")):
            raise InstrumentError("Instrument Manufacturer/Model Number Mismatch, " + iid["Manufacturer"])
        self.rst()

    def _output(self, param, channel=Channels.CH_1):
        """Set output parameters"""
        self._write(f"C{channel.value}:OUTP {param} ")

    def console(self):
        """Enter debugging console"""
        self._console("Siglent SDG1032X")

    def output_on_off(self, state=OnOff.OO_OFF, channel=Channels.CH_1):
        self._output(state.value, channel)

    def output_source_z(self, channel=Channels.CH_1, load=50000):
        """Set output source impedance"""
        self._output(f"LOAD, {load}", channel)

    def output_polarity_normal(self, channel=Channels.CH_1):
        """Set output polarity to normal"""
        self._output("PLRT, NOR", channel)

    def output_polarity_invert(self, channel=Channels.CH_1):
        """Set output polarity to inverted"""
        self._output("PLRT, INVT", channel)

    def output_set_defaults(self, channel=Channels.CH_1):
        """Set the output defaults"""
        self._output("OFF, LOAD, HZ, PLRT, NOR", channel)

    def basic_wave(self, wave_type, channel=Channels.CH_1, freq=1000, amplitude=1.0, offset=0.0, phase=0.0, sym=float('nan'), duty=float('nan')):
        """Output a basic waveform"""
        if not math.isnan(sym):
            self._write(f"C{channel.value}:BSWV WVTP, {wave_type},FRQ, {freq}HZ,AMP, {amplitude}V,OFST, {offset}V,PHSE, {phase},SYM, {sym}")
        elif not math.isnan(duty):
            self._write(f"C{channel.value}:BSWV WVTP, {wave_type},FRQ, {freq}HZ,AMP, {amplitude}V,OFST, {offset}V,PHSE, {phase},DUTY, {duty}")
        else:
            self._write(f"C{channel.value}:BSWV WVTP, {wave_type},FRQ, {freq}HZ,AMP, {amplitude}V,OFST, {offset}V,PHSE, {phase}")

    def sine(self, channel=Channels.CH_1, freq=1000, amplitude=1.0, offset=0.0, phase=0.0):
        """Output a sine wave"""
        self.basic_wave(wave_type="SINE", channel=channel, freq=freq, amplitude=amplitude, offset=offset, phase=phase)

    def ramp(self, channel=Channels.CH_1, freq=1000, amplitude=1.0, offset=0.0, phase=0.0, sym=50):
        """Output a ramp wave"""
        self.basic_wave(wave_type="RAMP", channel=channel, freq=freq, amplitude=amplitude, offset=offset, phase=phase, sym=sym)

    def square(self, channel=Channels.CH_1, freq=1000, amplitude=1.0, offset=0.0, phase=0.0, duty=50):
        """Output a square wave"""
        self.basic_wave(wave_type="SQUARE", channel=channel, freq=freq, amplitude=amplitude, offset=offset, phase=phase, duty=duty)

    def noise(self, channel=Channels.CH_1, st_dev=0.200, mean=0):
        """Output noise"""
        self._write(f"C{channel.value}:BSWV WVTP,NOISE,STDEV,{st_dev}V,MEAN,{mean}V")

    def sweep_off(self, channel=Channels.CH_1):
        """Turn sweep mode off"""
        self._write(f"C{channel.value}:SWWV STATE,OFF")

    def sine_sweep(self, channel=Channels.CH_1, sweep_time=1.0, amplitude=1.0, mode="LIN", start=300.0, stop=3000.0):
        """Basic sine sweep"""
        sstr = f"C{channel.value}:SWWV STATE,ON,TYPE,SINE,"
        sstr = sstr+f"TIME,{sweep_time}S,AMP,MODE,{mode},START,{start}HZ,STOP,{stop}HZ"
        self._write(sstr)

    def wave_select_by_name(self, name, channel=Channels.CH_1):
        """Select an user waveform by name"""
        self._write(f"C{channel.value}:ARWV NAME,{name}")

    def wave_select_by_index(self, index, channel=Channels.CH_1):
        """Select builtin arbitrary wave by index"""
        self._write(f"C{channel.value}:ARWV INDEX,{index}")

    def wave_get_builtin(self):
        """Return a dict with built-in wave names and indexes"""
        sstr = "STL? BUILDIN"
        res = self._ask(sstr)
        res = res[4:]
        res = res.replace(' ', '')
        alist = res.split(',')
        alist_len = len(alist)
        # Get rid of leading 'M'on index
        for i in range(alist_len):
            if i % 2 == 0:
                alist[i] = int(alist[i][1:])
        # Convert the list to a dictionary
        return dict(zip(alist[1::2], alist[::2]))

    def wave_set(self, setup, channel=Channels.CH_1):
        """Send a waveform setup to the arbitrary waveform generator
        Pass in a dict with the following items
        NAME: Name of user waveform e.g. 'test' (mandatory)
        WAVEDATA: List of signed short integers (mandatory)
        FREQ: frequency in hz (optional, default = 1000)
        TYPE: waveform type (optional, default = 5)"""

        # Mandatory parameters
        if type(setup) is not dict or 'WAVEDATA' not in setup or 'NAME' not in setup:
            return

        # Optional parameters

        if 'TYPE' not in setup:
            setup['TYPE'] = 5

        if 'FREQ' not in setup:
            setup['FREQ'] = 1000

        # Convert wave data to bytearray
        wave_data = setup['WAVEDATA']
        wd_len = len(wavedata)
        block = bytearray(wd_len*2)
        for x in range(wd_len):
            struct.pack_into('<h', block, x*2, wave_data[i])

        # assemble the block to send to the generator
        length = int(len(setup['WAVEDATA'])*2)
        # print(channel)
        ws_str = f"C{channel.value}:WVDT WVNM,{setup['NAME']},TYPE,{setup['TYPE']},LENGTH,{length}B,FREQ,{setup['FREQ']},WAVEDATA,"
        bws_str = bytearray(ws_str.encode('utf-8'))
        block = bws_str + block
        # print(bws_str)
        # Send the command
        self._write_raw(block)

    def wave_get(self, memory_id='M2'):
        """Retrieve a waveform setup from the arbitrary waveform generator"""
        # Send the command
        wg_str = 'WVDT? '+ memory_id
        # Get the response
        res = self._ask_read_raw(wg_str)
        # print(res)
        # Find the binary data demarcation
        binary_data_index = res.find(b'WAVEDATA')
        # Extract the attributes and convert to utf-8
        attributes = res[5:binary_data_index - 2].decode('utf-8')
        # Strip all spaces
        attributes = attributes.replace(' ','')
        # Put the attributes in a list
        alist = attributes.split(',')
        # Convert the list to a dictionary
        adict = dict(zip(alist[::2], alist[1::2]))
        # Separate the returned binary data
        binary_data = res[binary_data_index + 9:]
        # Get rid of the newline on the end of the returned data
        binary_data = binary_data[:-1]
        # Calculate the number of short ints to unpack
        short_count = int(len(binary_data)/2)
        # if something was returned, convert the return from bytes to short integers
        if len(adict):
            # Convert returned length to short integer length
            if 'LENGTH' in adict:
                adict['LENGTH'] = short_count
            # Convert type from string to int
            if 'TYPE' in adict:
                adict['TYPE'] = int(adict['TYPE'])
            if 'WVNM' in adict: # Rename WVNM to name, and delete POS
                name = adict['WVNM']
                adict.pop('POS', None)
                adict.pop('WVNM', None)
                adict['NAME']=name

            wave_data = []
            # Unpack the short integers
            for i in range(short_count):
                # Generate index
                short_index = int(i*2)
                # Retrieve the short integer
                word = binary_data[short_index:short_index+2]
                # Append it to the short integer array
                wave_data.append(struct.unpack('<h', word)[0])
            # print(wave_data)
            # Add the array of short integers to the return dictionary
            adict['WAVEDATA'] = wave_data
        return adict

    def channel_combine(self, on_off=OnOff.OO_OFF, channel=Channels.CH_1):
        """Combine waveforms"""
        self._write(f"C{channel.value}:CoMBiNe {on_off.value}")

    def channel_num_to_enum(self, chan_num):
        try:
            channel_enum = Channels(int(chan_num))
        except ValueError:
            return None
        return channel_enum

if __name__ == "__main__":

    arb = sdg1032x("SIGLENT_SDG1032X")
    arb.output_set_defaults(Channels.CH_1)
    arb.output_set_defaults(Channels.CH_2)
    setup = dict()
    setup['NAME'] = 'wave1'
    points = 16384
    wavedata = [int(0)]*points
    for i in range(points):
        m = (i*360)/points
        wavedata[i] = int(32767*math.sin(math.radians(m)))

    setup['WAVEDATA'] = wavedata
    setup['FREQ'] = 10000
    arb.wave_set(setup)
    arb.wave_select_by_index('16')
    arb.output_on_off(OnOff.OO_ON)
    print(arb.wave_get_builtin())
    arb.close()
