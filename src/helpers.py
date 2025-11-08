import math


def dbm_to_vpp(dbm, r=50):
    """ convert dbm to volts peak to peak"""
    pmw = 10 ** (dbm / 10)
    vrms = math.sqrt(pmw * (r / 1000))
    return 2 * (math.sqrt(2) * vrms)


def dbm_to_milliwatts(dbm):
    """ convert dbm to milliwatts"""
    return 10 ** (dbm / 10)


def dbm_to_watts(dbm):
    """ convert dbm to watts """
    pmw = dbm_to_milliwatts(dbm)
    return pmw/1000.0

def format_float_as_string(value, precision):
    f_string = "{value:." + str(precision) + "f}"
    return f_string.format(value)
