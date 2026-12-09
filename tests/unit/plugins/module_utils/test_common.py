# Copyright: (c) 2026, Everpure Ansible Team <pure-ansible-team@everpuredata.com>
# GNU General Public License v3.0+ (see COPYING.GPLv3 or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Unit tests for common module utilities."""

from __future__ import absolute_import, division, print_function

__metaclass__ = type

import sys
from unittest.mock import MagicMock

# Mock external dependencies before importing common
# Note: common.py imports from ansible.module_utils which has platform-specific code
sys.modules["ansible"] = MagicMock()
sys.modules["ansible.module_utils"] = MagicMock()
sys.modules["ansible.module_utils.common"] = MagicMock()
sys.modules["ansible.module_utils.common.process"] = MagicMock()
sys.modules["ansible.module_utils.facts"] = MagicMock()
sys.modules["ansible.module_utils.facts.utils"] = MagicMock()

from plugins.module_utils.common import (
    _findstr,
    human_to_bytes,
    human_to_real,
    parse_size,
    rename_target,
    convert_to_millisecs,
    convert_time_to_millisecs,
)


class TestFindstr:
    """Tests for _findstr function."""

    def test_match_found_single_line(self):
        """Test finding match in single line."""
        text = "this is a test line"
        assert _findstr(text, "test") == "this is a test line"

    def test_match_found_multiline(self):
        """Test finding match in multiline text."""
        text = "line1\nline2 target\nline3"
        assert _findstr(text, "target") == "line2 target"

    def test_match_found_first_occurrence(self):
        """Test that first occurrence is returned."""
        text = "line1 match\nline2 match\nline3"
        assert _findstr(text, "match") == "line1 match"

    def test_match_not_found(self):
        """Test that None is returned when match not found."""
        text = "line1\nline2\nline3"
        assert _findstr(text, "missing") is None

    def test_empty_text(self):
        """Test with empty text."""
        assert _findstr("", "test") is None

    def test_empty_match(self):
        """Test with empty match string."""
        text = "line1\nline2"
        # Empty string matches every line, should return first line
        assert _findstr(text, "") == "line1"

    def test_partial_match(self):
        """Test partial string matching."""
        text = "prefix_target_suffix"
        assert _findstr(text, "target") == "prefix_target_suffix"

    def test_case_sensitive(self):
        """Test that matching is case-sensitive."""
        text = "line1 TEST\nline2 test"
        assert _findstr(text, "test") == "line2 test"
        assert _findstr(text, "TEST") == "line1 TEST"


class TestHumanToBytes:
    """Tests for human_to_bytes function."""

    def test_kilobytes(self):
        """Test kilobyte conversion."""
        assert human_to_bytes("1K") == 1024
        assert human_to_bytes("10K") == 10240

    def test_megabytes(self):
        """Test megabyte conversion."""
        assert human_to_bytes("1M") == 1048576
        assert human_to_bytes("100M") == 104857600

    def test_gigabytes(self):
        """Test gigabyte conversion."""
        assert human_to_bytes("1G") == 1073741824
        assert human_to_bytes("100G") == 107374182400

    def test_terabytes(self):
        """Test terabyte conversion."""
        assert human_to_bytes("1T") == 1099511627776
        assert human_to_bytes("10T") == 10995116277760

    def test_petabytes(self):
        """Test petabyte conversion."""
        assert human_to_bytes("1P") == 1125899906842624

    def test_case_insensitive(self):
        """Test that units are case-insensitive."""
        assert human_to_bytes("1g") == 1073741824
        assert human_to_bytes("1G") == 1073741824

    def test_invalid_unit_returns_zero(self):
        """Test that invalid unit returns 0."""
        assert human_to_bytes("100X") == 0
        assert human_to_bytes("1X") == 0

    def test_non_numeric_returns_zero(self):
        """Test that non-numeric value returns 0."""
        assert human_to_bytes("abcG") == 0
        assert human_to_bytes("abc") == 0

    def test_plain_digits_are_bytes(self):
        """Test that a unit-less digit string is taken as a byte count."""
        assert human_to_bytes("1073741824") == 1073741824
        assert human_to_bytes("1048576") == 1048576
        assert human_to_bytes("512") == 512

    def test_zero_returns_zero(self):
        """Test that "0" (the clear-limit value) is still 0."""
        assert human_to_bytes("0") == 0

    def test_empty_string_returns_zero(self):
        """Test that an empty string returns 0 rather than raising."""
        assert human_to_bytes("") == 0

    def test_digits_with_unit_unchanged(self):
        """Test that a digit string followed by a unit is still scaled."""
        assert human_to_bytes("1024K") == 1048576
        assert human_to_bytes("1024k") == 1048576


class TestHumanToReal:
    """Tests for human_to_real function."""

    def test_plain_number(self):
        """Test plain number without suffix."""
        assert human_to_real("1000") == "1000"
        assert human_to_real("5000") == "5000"

    def test_thousands(self):
        """Test K (thousands) suffix."""
        assert human_to_real("1K") == 1000
        assert human_to_real("10K") == 10000
        assert human_to_real("100K") == 100000

    def test_millions(self):
        """Test M (millions) suffix."""
        assert human_to_real("1M") == 1000000
        assert human_to_real("10M") == 10000000

    def test_case_insensitive(self):
        """Test that units are case-insensitive."""
        assert human_to_real("5k") == 5000
        assert human_to_real("5K") == 5000
        assert human_to_real("2m") == 2000000
        assert human_to_real("2M") == 2000000

    def test_invalid_unit_returns_zero(self):
        """Test that invalid unit returns 0."""
        assert human_to_real("100X") == 0

    def test_non_numeric_digit_returns_zero(self):
        """Test that non-numeric digit part returns 0."""
        assert human_to_real("abcM") == 0
        assert human_to_real("x.yK") == 0


class TestConvertToMillisecs:
    """Tests for convert_to_millisecs function (12-hour clock)."""

    def test_midnight(self):
        """Test 12AM (midnight)."""
        assert convert_to_millisecs("12AM") == 0

    def test_noon(self):
        """Test 12PM (noon)."""
        assert convert_to_millisecs("12PM") == 43200000

    def test_am_hours(self):
        """Test AM hours."""
        assert convert_to_millisecs("1AM") == 3600000
        assert convert_to_millisecs("6AM") == 21600000
        assert convert_to_millisecs("11AM") == 39600000

    def test_pm_hours(self):
        """Test PM hours."""
        assert convert_to_millisecs("1PM") == 46800000
        assert convert_to_millisecs("6PM") == 64800000
        assert convert_to_millisecs("11PM") == 82800000


class TestConvertTimeToMillisecs:
    """Tests for convert_time_to_millisecs function (duration)."""

    def test_weeks(self):
        """Test week conversion."""
        assert convert_time_to_millisecs("1w") == 604800000
        assert convert_time_to_millisecs("2w") == 1209600000

    def test_days(self):
        """Test day conversion."""
        assert convert_time_to_millisecs("1d") == 86400000
        assert convert_time_to_millisecs("7d") == 604800000

    def test_hours(self):
        """Test hour conversion."""
        assert convert_time_to_millisecs("1h") == 3600000
        assert convert_time_to_millisecs("24h") == 86400000

    def test_minutes(self):
        """Test minute conversion."""
        assert convert_time_to_millisecs("1m") == 60000
        assert convert_time_to_millisecs("60m") == 3600000

    def test_seconds(self):
        """Test second conversion."""
        assert convert_time_to_millisecs("1s") == 1000
        assert convert_time_to_millisecs("60s") == 60000

    def test_invalid_unit_returns_zero(self):
        """Test that invalid unit returns 0."""
        assert convert_time_to_millisecs("100x") == 0

    def test_case_insensitive(self):
        """Test that units are case-insensitive."""
        assert convert_time_to_millisecs("1D") == 86400000
        assert convert_time_to_millisecs("1d") == 86400000

    def test_non_numeric_value_returns_zero(self):
        """Test that non-numeric value causes exception and returns 0."""
        assert convert_time_to_millisecs("abcd") == 0
        assert convert_time_to_millisecs("x.yw") == 0


# wave 2 size tests
class _SizeModule:
    """The two things parse_size uses from a module"""

    def __init__(self, **params):
        self.params = params
        self.failure = None

    def fail_json(self, msg):
        self.failure = msg
        raise SystemExit(1)


class TestParseSize:
    """A size that cannot be read is a failure that names the option

    human_to_bytes returns 0 for it, which the modules took for "not given"
    or sent on to the array.
    """

    def test_readable_sizes(self):
        for text, expected in (
            ("512", 512),
            ("10G", 10737418240),
            ("1p", 1125899906842624),
            ("1024K", 1048576),
        ):
            assert parse_size(_SizeModule(size=text), "size") == expected

    def test_unreadable_sizes_fail(self):
        for text in ("1.5T", "10GB", "1TB", " 1G", "", "abc", "G", "-1G"):
            module = _SizeModule(quota=text)
            try:
                parse_size(module, "quota")
            except SystemExit:
                pass
            assert module.failure is not None, text
            assert module.failure.startswith("quota '%s' is not a number" % text)

    def test_minimum(self):
        module = _SizeModule(quota="512K")
        try:
            parse_size(module, "quota", minimum=1048576)
        except SystemExit:
            pass
        assert "below the minimum of 1048576 bytes" in module.failure
        assert parse_size(_SizeModule(quota="1M"), "quota", minimum=1048576) == 1048576

    def test_multiple(self):
        module = _SizeModule(quota="1048577")
        try:
            parse_size(module, "quota", multiple=512)
        except SystemExit:
            pass
        assert "not a multiple of 512 bytes" in module.failure
        assert parse_size(_SizeModule(quota="2M"), "quota", multiple=512) == 2097152


class TestHumanToRealEmpty:
    """An empty string was an IndexError: iops_qos "" asks to clear the limit"""

    def test_empty_string(self):
        assert human_to_real("") == 0


class TestRenameTarget:
    """Tests for rename_target function."""

    def _target(self, name, rename):
        from unittest.mock import Mock

        module = Mock()
        module.fail_json.side_effect = SystemExit(1)
        return rename_target(module, name, rename), module

    def test_array_level_name(self):
        assert self._target("vol1", "vol2")[0] == "vol2"

    def test_pod_member(self):
        assert self._target("pod1::vol1", "vol2")[0] == "pod1::vol2"

    def test_realm_pod_member(self):
        assert self._target("realm1::pod1::vol1", "vol2")[0] == "realm1::pod1::vol2"

    def test_volume_group_member(self):
        assert self._target("vg1/vol1", "vol2")[0] == "vg1/vol2"

    def test_pod_volume_group_member(self):
        assert self._target("pod1::vg1/vol1", "vol2")[0] == "pod1::vg1/vol2"

    def test_rename_given_with_the_same_container(self):
        assert self._target("pod1::vg1/vol1", "pod1::vg1/vol2")[0] == "pod1::vg1/vol2"
        assert self._target("pod1::vol1", "pod1::vol2")[0] == "pod1::vol2"

    def test_rename_into_another_container_fails(self):
        import pytest
        from unittest.mock import Mock

        for name, rename in (
            ("pod1::vol1", "pod2::vol2"),
            ("vol1", "pod1::vol2"),
            ("vg1/vol1", "vg2/vol2"),
            ("pod1::vg1/vol1", "pod1::vol2"),
        ):
            module = Mock()
            module.fail_json.side_effect = SystemExit(1)
            with pytest.raises(SystemExit):
                rename_target(module, name, rename)
            assert "cannot move" in module.fail_json.call_args[1]["msg"]
