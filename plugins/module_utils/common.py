# -*- coding: utf-8 -*-

# Copyright (c) 2024 Simon Dodsley, <simon@everpuredata.com>
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function

__metaclass__ = type

"""
This module adds shared functions for the FlashArray modules
"""

import platform
import os
import re

from ansible.module_utils.common.process import get_bin_path
from ansible.module_utils.facts.utils import get_file_content


def _findstr(text, match):
    """Find first line containing match string.

    Args:
        text: Multi-line string to search
        match: String to find in lines

    Returns:
        First line containing match, or None if not found
    """
    for line in text.splitlines():
        if match in line:
            return line
    return None


def human_to_bytes(size):
    """Given a human-readable byte string (e.g. 2G, 30M),
    return the number of bytes.  A string of digits with no unit
    is already a byte count and is returned as an int.  Will return
    0 if the argument has unexpected form.
    """
    if not size:
        return 0
    if size.isdigit():
        return int(size)
    bytes = size[:-1]
    unit = size[-1].upper()
    if bytes.isdigit():
        bytes = int(bytes)
        if unit == "P":
            bytes *= 1125899906842624
        elif unit == "T":
            bytes *= 1099511627776
        elif unit == "G":
            bytes *= 1073741824
        elif unit == "M":
            bytes *= 1048576
        elif unit == "K":
            bytes *= 1024
        else:
            bytes = 0
    else:
        bytes = 0
    return bytes


def parse_size(module, option, minimum=None, multiple=None):
    """Return the bytes of a size option, failing with its name when unreadable

    human_to_bytes returns 0 for a value it cannot read ("1.5T", "10GB",
    " 1G"), which callers took for "not given" or passed on to the array.
    """
    value = module.params[option]
    text = str(value)
    if not (
        text.isdigit() or (text[:-1].isdigit() and text[-1:].upper() in tuple("KMGTP"))
    ):
        module.fail_json(
            msg="{0} '{1}' is not a number of bytes, or a whole number followed "
            "by K, M, G, T or P".format(option, value)
        )
    size = human_to_bytes(text)
    if minimum is not None and size < minimum:
        module.fail_json(
            msg="{0} '{1}' is below the minimum of {2} bytes".format(
                option, value, minimum
            )
        )
    if multiple is not None and size % multiple:
        module.fail_json(
            msg="{0} '{1}' is not a multiple of {2} bytes".format(
                option, value, multiple
            )
        )
    return size


def _container_prefix(name):
    """The pod, realm and volume group part of a name, with its separator"""
    return name[: max(name.rfind("/") + 1, name.rfind("::") + 2 if "::" in name else 0)]


def rename_target(module, name, rename):
    """Return the full name that ``rename`` gives the volume or volume group ``name``

    The array takes the new name with its container and refuses a bare one
    ("Cannot move volume through rename"), so the pod, realm or volume group
    of ``name`` is kept. ``rename`` may be given bare or with that same
    container; another container is a move, which a rename cannot do.
    """
    prefix = _container_prefix(name)
    given = _container_prefix(rename)
    if given and given != prefix:
        module.fail_json(
            msg="rename '{0}' names another pod, realm or volume group than "
            "'{1}'. A rename cannot move an object.".format(rename, name)
        )
    return prefix + rename[len(given) :]


def human_to_real(iops):
    """Given a human-readable string (e.g. 2K, 30M IOPs),
    return the real number.  Will return 0 if the argument has
    unexpected form.
    """
    if not iops:
        return 0
    digit = iops[:-1]
    unit = iops[-1].upper()
    if unit.isdigit():
        digit = iops
    elif digit.isdigit():
        digit = int(digit)
        if unit == "M":
            digit *= 1000000
        elif unit == "K":
            digit *= 1000
        else:
            digit = 0
    else:
        digit = 0
    return digit


def convert_to_millisecs(hour):
    """Convert a 12-hour clock to milliseconds from
    midnight"""
    if hour[-2:].upper() == "AM" and hour[:2] == "12":
        return 0
    elif hour[-2:].upper() == "AM":
        return int(hour[:-2]) * 3600000
    elif hour[-2:].upper() == "PM" and hour[:2] == "12":
        return 43200000
    return (int(hour[:-2]) + 12) * 3600000


def convert_time_to_millisecs(time):
    """Convert a time period in milliseconds"""
    if time[-1:].lower() not in ["w", "d", "h", "m", "s"]:
        return 0
    try:
        if time[-1:].lower() == "w":
            return int(time[:-1]) * 7 * 86400000
        elif time[-1:].lower() == "d":
            return int(time[:-1]) * 86400000
        elif time[-1:].lower() == "h":
            return int(time[:-1]) * 3600000
        elif time[-1:].lower() == "m":
            return int(time[:-1]) * 60000
        elif time[-1:].lower() == "s":
            return int(time[:-1]) * 1000
    except Exception:
        return 0


def get_local_tz(module, timezone="UTC"):
    """
    We will attempt to get the local timezone of the server running the module and use that.
    If we can't get the timezone then we will set the default to be UTC

    Linux has been tested and other operating systems should be OK.
    Failures cause assumption of UTC

    Windows is not supported and will assume UTC
    """
    if platform.system() == "Linux":
        timedatectl = get_bin_path("timedatectl")
        if timedatectl is not None:
            rcode, stdout, stderr = module.run_command(timedatectl)
            if rcode == 0 and stdout:
                line = _findstr(stdout, "Time zone")
                full_tz = line.split(":", 1)[1].rstrip()
                timezone = full_tz.split()[0]
                return timezone
            else:
                module.warn("Incorrect timedatectl output. Timezone will be set to UTC")
        else:
            if os.path.exists("/etc/timezone"):
                timezone = get_file_content("/etc/timezone")
            else:
                module.warn("Could not find /etc/timezone. Assuming UTC")

    elif platform.system() == "SunOS":
        if os.path.exists("/etc/default/init"):
            for line in get_file_content("/etc/default/init", "").splitlines():
                if line.startswith("TZ="):
                    timezone = line.split("=", 1)[1]
                    return timezone
        else:
            module.warn("Could not find /etc/default/init. Assuming UTC")

    elif re.match("^Darwin", platform.platform()):
        systemsetup = get_bin_path("systemsetup")
        if systemsetup is not None:
            rcode, stdout, stderr = module.execute(systemsetup, "-gettimezone")
            if rcode == 0 and stdout:
                timezone = stdout.split(":", 1)[1].lstrip()
            else:
                module.warn("Could not run systemsetup. Assuming UTC")
        else:
            module.warn("Could not find systemsetup. Assuming UTC")

    elif re.match("^(Free|Net|Open)BSD", platform.platform()):
        if os.path.exists("/etc/timezone"):
            timezone = get_file_content("/etc/timezone")
        else:
            module.warn("Could not find /etc/timezone. Assuming UTC")

    elif platform.system() == "AIX":
        aix_oslevel = int(platform.version() + platform.release())
        if aix_oslevel >= 61:
            if os.path.exists("/etc/environment"):
                for line in get_file_content("/etc/environment", "").splitlines():
                    if line.startswith("TZ="):
                        timezone = line.split("=", 1)[1]
                        return timezone
            else:
                module.warn("Could not find /etc/environment. Assuming UTC")
        else:
            module.warn(
                "Cannot determine timezone when AIX os level < 61. Assuming UTC"
            )
    else:
        module.warn("Could not find /etc/timezone. Assuming UTC")
    return timezone
