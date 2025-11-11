import time
import datetime
from vxi11 import *
import test_instrument_control_library.__version__ as pkgvers

LOG_VERY_VERBOSE_DEBUG = 6
LOG_VERBOSE_DEBUG = 5
LOG_DEBUG = 4
LOG_INFO = 3
LOG_WARN = 2
LOG_CRITICAL = 1
LOG_ERROR = 0
#
# This is an error class used by all of the instrument modules to throw an exception
#

class InstrumentError(Exception):
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return repr(self.value)

#
# This is a base class to be used by all of the specific instrument classes
#

class instrument():
    def __init__(self, resourcehost):
        self.s = vxi11.Instrument(resourcehost)
        self._debug_level = LOG_ERROR
        self._id = None

    def set_debug_level(self, level):
        """Print debug messages to console"""
        self._debug_level = level

    def debug_log(self, log_message, level = 4):
        if level <= self._debug_level:
            now = time.time()
            millis = repr(now).split('.')[1][:3]
            time_string = time.strftime(f"%Y-%m-%d %H:%M:%S.{millis}", time.localtime(now))
            log_entry = f"{time_string} Debug: {log_message}"
            print(log_entry)

    def get_package_version(self):
        """Return major, minor and patch version levels as list of ints"""
        return [int(i) for i in pkgvers.__version__.split('.')]


    def _write(self, message):
        """Send a message to an instrument"""
        try:
            self.s.write(message)
        except vxi11.Vxi11Exception:
            return False
        return True

    def write(self, message):
        """Send a message to an instrument"""
        return self._write(message)

    def _write_raw(self, message):
        """Send a binary message to an instrument"""
        try:
            self.s.write_raw(message)
        except vxi11.Vxi11Exception:
            return False
        return True


    def _read_raw(self, num=-1):
        """Read a binary response from an instrument"""
        try:
            return self.s.read_raw(num)
        except vxi11.Vxi11Exception:
            return None

    def _ask(self, message):
        """Send a command and wait for a response"""
        try:
            return self.s.ask(message)
        except vxi11.Vxi11Exception:
            return None

    def ask(self, message):
        """Send a command and wait for a response"""
        return self._ask(message)

    def _ask_read_raw(self, message, length=-1):
        """Send a command and wait for a binary response"""
        try:
            self._write(message)
            return self.s.read_raw(length)
        except vxi11.Vxi11Exception:
            return None

    def ask_read_raw(self, message, length=-1):
        """Send a command and wait for a binary response"""
        return self._ask_read_raw(message, length)

    def _console(self, ident):
        """Debugging aid: opens a console to send commands. See the commands in the user manual"""
        cmd = ''
        while cmd != 'exit()':
            cmd = input(ident+' console, Type exit() to leave> ')
            if cmd.find('?') >= 0:
                answer = self._ask(cmd)
                print(answer)
            elif cmd.find('?') < 0 and cmd != 'exit()':
                self._write(cmd)
        else:
            print('Exiting the '+ident+' console')

    def reset(self):
        """resets the instrument, registers,buffers"""
        self._write("*RST")
        time.sleep(0.2)

    def wait(self):
        """waits for the previous command to complete"""
        self._write("*WAI")
        time.sleep(0.2)

    def get_status_byte(self):
        return self._ask("*STB?")

    def identify(self):
        """Return instrument identity information"""
        if self._id is None:
            res = self._ask("*IDN?").split(',')
            if res is not None:
                self._id = {"Manufacturer": res[0], "Model": res[1], "Serial": res[2], "Firmware Version": res[3]}
                return self._id
            else:
                return res
        else:
            return self._id

    def on_off(self, state):
        if state:
            return("ON")
        else:
            return("OFF")


    def close(self):
        """Close the connection to the instrument"""
        self.s.close()



