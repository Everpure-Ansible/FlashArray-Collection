# Copyright: (c) 2026, Everpure Ansible Team <pure-ansible-team@everpuredata.com>
# GNU General Public License v3.0+ (see COPYING.GPLv3 or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Unit tests for purefa_nvme module."""

from __future__ import absolute_import, division, print_function

__metaclass__ = type

import sys
from unittest.mock import Mock, patch, MagicMock

import pytest
from packaging.version import Version

# Mock external dependencies before importing module
sys.modules["grp"] = MagicMock()
sys.modules["pwd"] = MagicMock()
sys.modules["fcntl"] = MagicMock()
sys.modules["ansible"] = MagicMock()
sys.modules["ansible.module_utils"] = MagicMock()
sys.modules["ansible.module_utils.basic"] = MagicMock()
sys.modules["pypureclient"] = MagicMock()
sys.modules["pypureclient.flasharray"] = MagicMock()
sys.modules["ansible_collections"] = MagicMock()
sys.modules["ansible_collections.everpure"] = MagicMock()
sys.modules["ansible_collections.everpure.flasharray"] = MagicMock()
sys.modules["ansible_collections.everpure.flasharray.plugins"] = MagicMock()
sys.modules["ansible_collections.everpure.flasharray.plugins.module_utils"] = (
    MagicMock()
)
sys.modules["ansible_collections.everpure.flasharray.plugins.module_utils.purefa"] = (
    MagicMock()
)
sys.modules["ansible_collections.everpure.flasharray.plugins.module_utils.version"] = (
    MagicMock()
)
sys.modules[
    "ansible_collections.everpure.flasharray.plugins.module_utils.api_helpers"
] = MagicMock()

from plugins.modules import purefa_nvme
from plugins.modules.purefa_nvme import main, update_nvme


class _Refused(Exception):
    """Raised in place of the exit that fail_json makes"""


def _module(state="enabled", check_mode=False):
    module = Mock()
    module.check_mode = check_mode
    module.params = {"state": state, "context": ""}
    module.fail_json.side_effect = _Refused
    return module


def _config(status, details=""):
    stretch = Mock(status=status, status_details=details)
    return Mock(
        status_code=200,
        items=[Mock(nvme_stretch_allow_only_with_fleet=stretch)],
    )


def _facts(status, details=""):
    return {
        "stretch_allow_only_with_fleet": {
            "status": status,
            "status_details": details,
        }
    }


class TestUpdateNvme:
    """update_nvme against each status the array can report"""

    @pytest.mark.parametrize(
        "state, status, request_sent",
        [
            ("enabled", "disabled", "enable"),
            ("enabled", "disabling", "enable"),
            ("disabled", "enabled", "disable"),
            ("disabled", "enabling", "disable"),
        ],
    )
    @patch("plugins.modules.purefa_nvme.check_response")
    @patch("plugins.modules.purefa_nvme.NvmeConfigPatch")
    @patch("plugins.modules.purefa_nvme.get_with_context")
    def test_change_is_requested(
        self, mock_get, mock_patch, mock_check, state, status, request_sent
    ):
        module = _module(state)
        array = Mock()
        after = "enabling" if state == "enabled" else "disabling"
        mock_get.side_effect = [_config(status), _config(after, "In progress")]

        update_nvme(module, array)

        mock_patch.assert_called_once_with(
            requested_nvme_stretch_allow_only_with_fleet_state=request_sent
        )
        assert mock_get.call_args_list[0].args == (
            array,
            "get_arrays_nvme_config",
            "2.60",
            module,
        )
        assert mock_get.call_args_list[1].args == (
            array,
            "patch_arrays_nvme_config",
            "2.60",
            module,
        )
        assert mock_get.call_args_list[1].kwargs == {
            "nvme_config": mock_patch.return_value
        }
        assert mock_check.call_count == 2
        module.exit_json.assert_called_once_with(
            changed=True, nvme_config=_facts(after, "In progress")
        )

    @pytest.mark.parametrize(
        "state, status",
        [
            ("enabled", "enabled"),
            ("enabled", "enabling"),
            ("disabled", "disabled"),
            ("disabled", "disabling"),
        ],
    )
    @patch("plugins.modules.purefa_nvme.check_response")
    @patch("plugins.modules.purefa_nvme.NvmeConfigPatch")
    @patch("plugins.modules.purefa_nvme.get_with_context")
    def test_settled_or_in_progress_is_not_a_change(
        self, mock_get, mock_patch, mock_check, state, status
    ):
        module = _module(state)
        mock_get.return_value = _config(status)

        update_nvme(module, Mock())

        mock_get.assert_called_once()
        mock_patch.assert_not_called()
        module.exit_json.assert_called_once_with(
            changed=False, nvme_config=_facts(status)
        )

    @patch("plugins.modules.purefa_nvme.check_response")
    @patch("plugins.modules.purefa_nvme.NvmeConfigPatch")
    @patch("plugins.modules.purefa_nvme.get_with_context")
    def test_check_mode_reports_the_change_without_patching(
        self, mock_get, mock_patch, mock_check
    ):
        module = _module("enabled", check_mode=True)
        mock_get.return_value = _config("disabled")

        update_nvme(module, Mock())

        mock_get.assert_called_once()
        mock_patch.assert_not_called()
        module.exit_json.assert_called_once_with(
            changed=True, nvme_config=_facts("disabled")
        )

    @patch("plugins.modules.purefa_nvme.check_response")
    @patch("plugins.modules.purefa_nvme.NvmeConfigPatch")
    @patch("plugins.modules.purefa_nvme.get_with_context")
    def test_patch_without_items_reports_the_state_read_before(
        self, mock_get, mock_patch, mock_check
    ):
        module = _module("enabled")
        mock_get.side_effect = [_config("disabled"), Mock(status_code=200, items=[])]

        update_nvme(module, Mock())

        module.exit_json.assert_called_once_with(
            changed=True, nvme_config=_facts("disabled")
        )

    @patch("plugins.modules.purefa_nvme.check_response")
    @patch("plugins.modules.purefa_nvme.get_with_context")
    def test_no_configuration_reported_fails(self, mock_get, mock_check):
        module = _module("enabled")
        mock_get.return_value = Mock(status_code=200, items=[])

        with pytest.raises(_Refused):
            update_nvme(module, Mock())

        assert "did not report an NVMe configuration" in (
            module.fail_json.call_args.kwargs["msg"]
        )
        module.exit_json.assert_not_called()


class TestMain:
    """Version and SDK requirements"""

    def _run(self, rest_version, has_sdk=True):
        module = _module()
        with patch.object(
            purefa_nvme, "AnsibleModule", return_value=module
        ), patch.object(purefa_nvme, "get_array"), patch.object(
            purefa_nvme, "get_cached_api_version", return_value=rest_version
        ), patch.object(
            purefa_nvme, "LooseVersion", side_effect=Version
        ), patch.object(
            purefa_nvme, "HAS_PYPURECLIENT", has_sdk
        ), patch.object(
            purefa_nvme, "update_nvme"
        ) as update:
            try:
                main()
            except _Refused:
                pass
        return module, update

    def test_rest_2_60_runs(self):
        module, update = self._run("2.60")

        module.fail_json.assert_not_called()
        update.assert_called_once()

    def test_older_rest_fails_and_names_the_version_in_use(self):
        module, update = self._run("2.59")

        message = module.fail_json.call_args.kwargs["msg"]
        assert "needs REST API 2.60 or higher" in message
        assert "REST API 2.59 is in use" in message
        update.assert_not_called()

    def test_sdk_without_the_model_fails(self):
        module, update = self._run("2.60", has_sdk=False)

        assert "py-pure-client 1.101.0 or higher" in (
            module.fail_json.call_args.kwargs["msg"]
        )
        update.assert_not_called()
