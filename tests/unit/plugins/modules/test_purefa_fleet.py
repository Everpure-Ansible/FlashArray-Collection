# Copyright: (c) 2026, Everpure Ansible Team <pure-ansible-team@everpuredata.com>
# GNU General Public License v3.0+ (see COPYING.GPLv3 or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Unit tests for purefa_fleet module."""

from __future__ import absolute_import, division, print_function

__metaclass__ = type

import sys
from unittest.mock import Mock, patch, MagicMock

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
sys.modules["ansible_collections.everpure.flasharray.plugins.module_utils.common"] = (
    MagicMock()
)
sys.modules[
    "ansible_collections.everpure.flasharray.plugins.module_utils.api_helpers"
] = MagicMock()
sys.modules[
    "ansible_collections.everpure.flasharray.plugins.module_utils.error_handlers"
] = MagicMock()

# Create a mock version module with real LooseVersion
mock_version_module = MagicMock()
from packaging.version import Version as LooseVersion

mock_version_module.LooseVersion = LooseVersion
sys.modules["ansible_collections.everpure.flasharray.plugins.module_utils.version"] = (
    mock_version_module
)

from plugins.modules.purefa_fleet import (
    create_fleet,
    delete_fleet,
    rename_fleet,
)


class TestCreateFleet:
    """Test cases for create_fleet function"""

    def test_create_fleet_check_mode(self):
        """Test create_fleet in check mode"""
        mock_module = Mock()
        mock_module.check_mode = True
        mock_module.params = {"name": "test-fleet"}
        mock_array = Mock()

        create_fleet(mock_module, mock_array)

        mock_module.exit_json.assert_called_once_with(changed=True)
        mock_array.post_fleets.assert_not_called()

    @patch("plugins.modules.purefa_fleet.check_response")
    def test_create_fleet_success(self, mock_check_response):
        """Test create_fleet creates fleet"""
        mock_module = Mock()
        mock_module.check_mode = False
        mock_module.params = {"name": "test-fleet"}
        mock_array = Mock()
        mock_array.post_fleets.return_value = Mock(status_code=200)

        create_fleet(mock_module, mock_array)

        mock_array.post_fleets.assert_called_once_with(names=["test-fleet"])
        mock_module.exit_json.assert_called_once_with(changed=True)


class TestDeleteFleet:
    """Test cases for delete_fleet function"""

    def test_delete_fleet_check_mode(self):
        """Test delete_fleet in check mode"""
        mock_module = Mock()
        mock_module.check_mode = True
        mock_module.params = {"name": "test-fleet"}
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.39"

        delete_fleet(mock_module, mock_array)

        mock_module.exit_json.assert_called_once_with(changed=True)
        mock_array.delete_fleets.assert_not_called()


class TestRenameFleet:
    """Test cases for rename_fleet function"""

    def test_rename_fleet_no_change(self):
        """Test rename_fleet when name unchanged"""
        mock_module = Mock()
        mock_module.check_mode = False
        mock_module.params = {"rename": "current-fleet"}
        mock_array = Mock()
        mock_fleet = Mock()
        mock_fleet.name = "current-fleet"
        mock_array.get_fleets.return_value = Mock(items=[mock_fleet])

        rename_fleet(mock_module, mock_array, "current-fleet")

        mock_module.exit_json.assert_called_once_with(changed=False)

    def test_rename_fleet_check_mode(self):
        """Test rename_fleet in check mode"""
        mock_module = Mock()
        mock_module.check_mode = True
        mock_module.params = {"rename": "new-fleet"}
        mock_array = Mock()
        mock_fleet = Mock()
        mock_fleet.name = "old-fleet"
        mock_array.get_fleets.return_value = Mock(items=[mock_fleet])

        rename_fleet(mock_module, mock_array, "old-fleet")

        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_fleet.check_response")
    def test_rename_fleet_success(self, mock_check_response):
        """Test rename_fleet successfully renames"""
        mock_module = Mock()
        mock_module.check_mode = False
        mock_module.params = {"name": "old-fleet", "rename": "new-fleet"}
        mock_array = Mock()
        mock_fleet = Mock()
        mock_fleet.name = "old-fleet"
        mock_array.get_fleets.return_value = Mock(items=[mock_fleet])
        mock_array.patch_fleets.return_value = Mock(status_code=200)

        rename_fleet(mock_module, mock_array, "old-fleet")

        mock_array.patch_fleets.assert_called_once()
        # The fleet is addressed by the name the array reports
        assert mock_array.patch_fleets.call_args[1]["names"] == ["old-fleet"]
        mock_module.exit_json.assert_called_once_with(changed=True)


class TestDeleteFleetSuccess:
    """Test cases for delete_fleet success paths"""

    @patch("plugins.modules.purefa_fleet.check_response")
    def test_delete_fleet_success(self, mock_check_response):
        """Test delete_fleet successfully deletes"""
        mock_module = Mock()
        mock_module.check_mode = False
        mock_module.params = {"name": "test-fleet"}
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.39"
        mock_array.delete_fleets.return_value = Mock(status_code=200)

        delete_fleet(mock_module, mock_array)

        mock_array.delete_fleets.assert_called_once_with(names=["test-fleet"])
        mock_module.exit_json.assert_called_once_with(changed=True)

    def test_delete_fleet_version_too_low(self):
        """Test delete_fleet fails with old API version"""
        import pytest

        mock_module = Mock()
        mock_module.check_mode = False
        mock_module.params = {"name": "test-fleet"}
        mock_module.fail_json.side_effect = SystemExit(1)
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.30"  # Too old

        with pytest.raises(SystemExit):
            delete_fleet(mock_module, mock_array)

        mock_module.fail_json.assert_called_once()


class TestAddFleetMembers:
    """Test cases for add_fleet_members function"""

    def test_add_fleet_members_missing_args(self):
        """Test add_fleet_members fails when required args missing"""
        import pytest
        from plugins.modules.purefa_fleet import add_fleet_members

        mock_module = Mock()
        mock_module.check_mode = False
        mock_module.params = {
            "name": "test-fleet",
            "member_url": None,
            "member_api": None,
        }
        mock_module.fail_json.side_effect = SystemExit(1)
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        with pytest.raises(SystemExit):
            add_fleet_members(mock_module, mock_array)

        mock_module.fail_json.assert_called_once()
        assert "missing required arguments" in mock_module.fail_json.call_args[1]["msg"]

    @patch("plugins.modules.purefa_fleet.flasharray")
    @patch("plugins.modules.purefa_fleet.HAS_DISTRO", False)
    @patch("plugins.modules.purefa_fleet.HAS_URLLIB3", False)
    def test_add_fleet_members_key_generation_failed(self, mock_flasharray):
        """Test add_fleet_members fails when fleet key generation fails"""
        import pytest
        from plugins.modules.purefa_fleet import add_fleet_members

        mock_module = Mock()
        mock_module.check_mode = False
        mock_module.params = {
            "name": "test-fleet",
            "member_url": "https://array.example.com",
            "member_api": "fake-api-token",
            "disable_warnings": False,
        }
        mock_module.fail_json.side_effect = SystemExit(1)
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_array.get_fleets_members.return_value = Mock(items=[])
        remote = mock_flasharray.Client.return_value
        remote.get_arrays.return_value = Mock(items=[Mock()])
        mock_error = Mock()
        mock_error.message = "Key generation failed"
        mock_array.post_fleets_fleet_key.return_value = Mock(
            status_code=400, errors=[mock_error]
        )

        with pytest.raises(SystemExit):
            add_fleet_members(mock_module, mock_array)

        mock_module.fail_json.assert_called_once()
        assert (
            "Fleet key generation failed" in mock_module.fail_json.call_args[1]["msg"]
        )


class TestDeleteFleetMembers:
    """Test cases for delete_fleet_members function"""

    @patch("plugins.modules.purefa_fleet.flasharray")
    @patch("plugins.modules.purefa_fleet.HAS_DISTRO", False)
    @patch("plugins.modules.purefa_fleet.HAS_URLLIB3", False)
    def test_delete_fleet_members_not_found(self, mock_flasharray):
        """Test delete_fleet_members when member not in fleet"""
        from plugins.modules.purefa_fleet import delete_fleet_members

        mock_module = Mock()
        mock_module.check_mode = False
        mock_module.params = {
            "name": "test-fleet",
            "member_url": "https://array.example.com",
            "member_api": "fake-api-token",
            "disable_warnings": False,
        }
        mock_array = Mock()

        # Mock remote system
        mock_remote = Mock()
        mock_remote_array = Mock()
        mock_remote_array.name = "remote-array"
        mock_remote.get_arrays.return_value = Mock(items=[mock_remote_array])
        mock_flasharray.Client.return_value = mock_remote

        # Mock fleet members - member not in list
        mock_member = Mock()
        mock_member.member.name = "other-array"
        mock_array.get_fleets_members.return_value = Mock(items=[mock_member])

        delete_fleet_members(mock_module, mock_array)

        mock_module.exit_json.assert_called_once_with(changed=False)

    @patch("plugins.modules.purefa_fleet.flasharray")
    @patch("plugins.modules.purefa_fleet.HAS_DISTRO", False)
    @patch("plugins.modules.purefa_fleet.HAS_URLLIB3", False)
    def test_delete_fleet_members_check_mode(self, mock_flasharray):
        """Test delete_fleet_members in check mode"""
        from plugins.modules.purefa_fleet import delete_fleet_members

        mock_module = Mock()
        mock_module.check_mode = True
        mock_module.params = {
            "name": "test-fleet",
            "member_url": "https://array.example.com",
            "member_api": "fake-api-token",
            "disable_warnings": False,
        }
        mock_array = Mock()

        # Mock remote system
        mock_remote = Mock()
        mock_remote_array = Mock()
        mock_remote_array.name = "remote-array"
        mock_remote.get_arrays.return_value = Mock(items=[mock_remote_array])
        mock_flasharray.Client.return_value = mock_remote

        # Mock fleet members - member in list
        mock_member = Mock()
        mock_member.member.name = "remote-array"
        mock_array.get_fleets_members.return_value = Mock(items=[mock_member])

        delete_fleet_members(mock_module, mock_array)

        mock_module.exit_json.assert_called_once_with(changed=True)
        mock_array.delete_fleets_members.assert_not_called()

    def _module_and_remote(self, mock_flasharray):
        mock_module = Mock()
        mock_module.check_mode = False
        mock_module.params = {
            "name": "test-fleet",
            "member_url": "https://array.example.com",
            "member_api": "fake-api-token",
            "disable_warnings": False,
        }
        mock_remote = Mock()
        mock_remote_array = Mock()
        mock_remote_array.name = "remote-array"
        mock_remote.get_arrays.return_value = Mock(items=[mock_remote_array])
        mock_flasharray.Client.return_value = mock_remote
        return mock_module

    @patch("plugins.modules.purefa_fleet.check_response")
    @patch("plugins.modules.purefa_fleet.flasharray")
    @patch("plugins.modules.purefa_fleet.HAS_DISTRO", False)
    @patch("plugins.modules.purefa_fleet.HAS_URLLIB3", False)
    def test_delete_connected_member(self, mock_flasharray, mock_check_response):
        """A reachable member is removed normally (was TypeError on
        members[member].status)"""
        from plugins.modules.purefa_fleet import delete_fleet_members

        mock_module = self._module_and_remote(mock_flasharray)
        mock_array = Mock()
        mock_member = Mock()
        mock_member.member.name = "remote-array"
        mock_member.status = "connected"
        mock_array.get_fleets_members.return_value = Mock(items=[mock_member])
        mock_array.delete_fleets_members.return_value = Mock(status_code=200)

        delete_fleet_members(mock_module, mock_array)

        mock_array.delete_fleets_members.assert_called_once_with(
            member_names=["remote-array"]
        )
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_fleet.check_response")
    @patch("plugins.modules.purefa_fleet.flasharray")
    @patch("plugins.modules.purefa_fleet.HAS_DISTRO", False)
    @patch("plugins.modules.purefa_fleet.HAS_URLLIB3", False)
    def test_delete_unreachable_member(self, mock_flasharray, mock_check_response):
        from plugins.modules.purefa_fleet import delete_fleet_members

        mock_module = self._module_and_remote(mock_flasharray)
        mock_array = Mock()
        mock_member = Mock()
        mock_member.member.name = "remote-array"
        mock_member.status = "disconnected"
        mock_array.get_fleets_members.return_value = Mock(items=[mock_member])
        mock_array.delete_fleets_members.return_value = Mock(status_code=200)

        delete_fleet_members(mock_module, mock_array)

        mock_array.delete_fleets_members.assert_called_once_with(
            member_names=["remote-array"], unreachable=True
        )
        mock_module.exit_json.assert_called_once_with(changed=True)


class TestAddFleetMembersSuccess:
    """Test cases for add_fleet_members success paths"""

    @patch("plugins.modules.purefa_fleet.check_response")
    @patch("plugins.modules.purefa_fleet.flasharray")
    @patch("plugins.modules.purefa_fleet.HAS_DISTRO", False)
    @patch("plugins.modules.purefa_fleet.HAS_URLLIB3", False)
    def test_add_fleet_members_success(self, mock_flasharray, mock_check_response):
        """Test add_fleet_members successfully adds a member"""
        from plugins.modules.purefa_fleet import add_fleet_members

        mock_module = Mock()
        mock_module.check_mode = False
        mock_module.params = {
            "name": "test-fleet",
            "member_url": "https://array.example.com",
            "member_api": "fake-api-token",
            "disable_warnings": False,
        }
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        # Mock fleet key generation
        mock_key = Mock()
        mock_key.fleet_key = "test-fleet-key"
        mock_array.post_fleets_fleet_key.return_value = Mock(
            status_code=200, items=[mock_key]
        )

        # Mock remote system
        mock_remote = Mock()
        mock_remote_array = Mock()
        mock_remote_array.name = "new-array"
        mock_remote.get_arrays.return_value = Mock(items=[mock_remote_array])
        mock_remote.post_fleets_members.return_value = Mock(status_code=200)
        mock_flasharray.Client.return_value = mock_remote

        # Mock existing fleet members - new array not in list
        mock_member = Mock()
        mock_member.member.name = "existing-array"
        mock_array.get_fleets_members.return_value = Mock(items=[mock_member])

        add_fleet_members(mock_module, mock_array)

        mock_remote.post_fleets_members.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_fleet.check_response")
    @patch("plugins.modules.purefa_fleet.flasharray")
    @patch("plugins.modules.purefa_fleet.HAS_DISTRO", False)
    @patch("plugins.modules.purefa_fleet.HAS_URLLIB3", False)
    def test_add_fleet_members_already_exists(
        self, mock_flasharray, mock_check_response
    ):
        """Test add_fleet_members when member already in fleet"""
        from plugins.modules.purefa_fleet import add_fleet_members

        mock_module = Mock()
        mock_module.check_mode = False
        mock_module.params = {
            "name": "test-fleet",
            "member_url": "https://array.example.com",
            "member_api": "fake-api-token",
            "disable_warnings": False,
        }
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        # Mock fleet key generation
        mock_key = Mock()
        mock_key.fleet_key = "test-fleet-key"
        mock_array.post_fleets_fleet_key.return_value = Mock(
            status_code=200, items=[mock_key]
        )

        # Mock remote system
        mock_remote = Mock()
        mock_remote_array = Mock()
        mock_remote_array.name = "existing-array"
        mock_remote.get_arrays.return_value = Mock(items=[mock_remote_array])
        mock_flasharray.Client.return_value = mock_remote

        # Mock existing fleet members - array already in list
        mock_member = Mock()
        mock_member.member.name = "existing-array"
        mock_array.get_fleets_members.return_value = Mock(items=[mock_member])

        add_fleet_members(mock_module, mock_array)

        mock_remote.post_fleets_members.assert_not_called()
        mock_module.exit_json.assert_called_once_with(changed=False)

    @patch("plugins.modules.purefa_fleet.check_response")
    @patch("plugins.modules.purefa_fleet.flasharray")
    @patch("plugins.modules.purefa_fleet.HAS_DISTRO", False)
    @patch("plugins.modules.purefa_fleet.HAS_URLLIB3", False)
    def test_add_fleet_members_check_mode(self, mock_flasharray, mock_check_response):
        """Test add_fleet_members in check mode"""
        from plugins.modules.purefa_fleet import add_fleet_members

        mock_module = Mock()
        mock_module.check_mode = True
        mock_module.params = {
            "name": "test-fleet",
            "member_url": "https://array.example.com",
            "member_api": "fake-api-token",
            "disable_warnings": False,
        }
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        # Mock fleet key generation
        mock_key = Mock()
        mock_key.fleet_key = "test-fleet-key"
        mock_array.post_fleets_fleet_key.return_value = Mock(
            status_code=200, items=[mock_key]
        )

        # Mock remote system
        mock_remote = Mock()
        mock_remote_array = Mock()
        mock_remote_array.name = "existing-array"
        mock_remote.get_arrays.return_value = Mock(items=[mock_remote_array])
        mock_flasharray.Client.return_value = mock_remote

        # Mock remote system - new array not in fleet
        mock_remote = Mock()
        mock_remote_array = Mock()
        mock_remote_array.name = "new-array"
        mock_remote.get_arrays.return_value = Mock(items=[mock_remote_array])
        mock_flasharray.Client.return_value = mock_remote

        # Mock existing fleet members - new array not in list
        mock_member = Mock()
        mock_member.member.name = "existing-array"
        mock_array.get_fleets_members.return_value = Mock(items=[mock_member])

        add_fleet_members(mock_module, mock_array)

        # Check mode should not make API calls
        mock_remote.post_fleets_members.assert_not_called()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_fleet.flasharray")
    @patch("plugins.modules.purefa_fleet.flashblade")
    @patch("plugins.modules.purefa_fleet.HAS_DISTRO", False)
    @patch("plugins.modules.purefa_fleet.HAS_URLLIB3", False)
    def test_add_fleet_members_flashblade_api_version_too_old(
        self, mock_flashblade, mock_flasharray
    ):
        """Test add_fleet_members fails when adding FlashBlade to old FA version"""
        import pytest
        from plugins.modules.purefa_fleet import add_fleet_members

        mock_module = Mock()
        mock_module.check_mode = False
        mock_module.params = {
            "name": "test-fleet",
            "member_url": "https://fb.example.com",
            "member_api": "T-fake-fb-api-token",  # FlashBlade token starts with T-
            "disable_warnings": False,
        }
        mock_module.fail_json.side_effect = SystemExit(1)
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.40"  # Too old (needs 2.42)

        # Mock fleet key generation
        mock_key = Mock()
        mock_key.fleet_key = "test-fleet-key"
        mock_array.post_fleets_fleet_key.return_value = Mock(
            status_code=200, items=[mock_key]
        )

        with pytest.raises(SystemExit):
            add_fleet_members(mock_module, mock_array)

        mock_module.fail_json.assert_called_once()


class TestMain:
    """Test cases for main() function"""

    @patch("plugins.modules.purefa_fleet.LooseVersion")
    @patch("plugins.modules.purefa_fleet.get_array")
    @patch("plugins.modules.purefa_fleet.AnsibleModule")
    @patch("plugins.modules.purefa_fleet.HAS_PURESTORAGE", True)
    def test_main_no_purestorage_sdk(
        self, mock_ansible_module, mock_get_array, mock_loose_version
    ):
        """Test main() fails when purestorage SDK not available"""
        import pytest
        from plugins.modules.purefa_fleet import main

        with patch("plugins.modules.purefa_fleet.HAS_PURESTORAGE", False):
            mock_module = Mock()
            mock_module.fail_json.side_effect = SystemExit(1)
            mock_ansible_module.return_value = mock_module

            with pytest.raises(SystemExit):
                main()

            mock_module.fail_json.assert_called_once()

    @patch("plugins.modules.purefa_fleet.LooseVersion")
    @patch("plugins.modules.purefa_fleet.get_array")
    @patch("plugins.modules.purefa_fleet.AnsibleModule")
    @patch("plugins.modules.purefa_fleet.HAS_PURESTORAGE", True)
    def test_main_api_version_too_old(
        self, mock_ansible_module, mock_get_array, mock_loose_version
    ):
        """Test main() fails when API version is too old"""
        import pytest
        from plugins.modules.purefa_fleet import main

        mock_loose_version.side_effect = lambda x: float(x) if x else 0.0

        mock_module = Mock()
        mock_module.fail_json.side_effect = SystemExit(1)
        mock_ansible_module.return_value = mock_module
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.0"  # Too old (needs 2.38)
        mock_get_array.return_value = mock_array

        with pytest.raises(SystemExit):
            main()

        mock_module.fail_json.assert_called()

    @patch("plugins.modules.purefa_fleet.LooseVersion")
    @patch("plugins.modules.purefa_fleet.get_array")
    @patch("plugins.modules.purefa_fleet.AnsibleModule")
    @patch("plugins.modules.purefa_fleet.HAS_PURESTORAGE", True)
    def test_main_fusion_not_enabled(
        self, mock_ansible_module, mock_get_array, mock_loose_version
    ):
        """Test main() fails when Fusion not enabled"""
        import pytest
        from plugins.modules.purefa_fleet import main

        mock_loose_version.side_effect = lambda x: float(x) if x else 0.0

        mock_module = Mock()
        mock_module.params = {"state": "present"}
        mock_module.fail_json.side_effect = SystemExit(1)
        mock_ansible_module.return_value = mock_module
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.40"
        mock_array.get_fleets.return_value = Mock(status_code=404)
        mock_get_array.return_value = mock_array

        with pytest.raises(SystemExit):
            main()

        mock_module.fail_json.assert_called()

    @patch("plugins.modules.purefa_fleet.create_fleet")
    @patch("plugins.modules.purefa_fleet.LooseVersion")
    @patch("plugins.modules.purefa_fleet.get_array")
    @patch("plugins.modules.purefa_fleet.AnsibleModule")
    @patch("plugins.modules.purefa_fleet.HAS_PURESTORAGE", True)
    def test_main_state_create(
        self, mock_ansible_module, mock_get_array, mock_loose_version, mock_create_fleet
    ):
        """Test main() calls create_fleet when state=create"""
        from plugins.modules.purefa_fleet import main

        mock_loose_version.side_effect = lambda x: float(x) if x else 0.0

        mock_module = Mock()
        mock_module.params = {
            "state": "create",
            "name": "test-fleet",
        }
        mock_ansible_module.return_value = mock_module
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.40"
        mock_array.get_fleets.return_value = Mock(
            status_code=200, items=[]
        )  # No fleet exists
        mock_get_array.return_value = mock_array

        main()

        mock_create_fleet.assert_called_once()

    @patch("plugins.modules.purefa_fleet.delete_fleet")
    @patch("plugins.modules.purefa_fleet.LooseVersion")
    @patch("plugins.modules.purefa_fleet.get_array")
    @patch("plugins.modules.purefa_fleet.AnsibleModule")
    @patch("plugins.modules.purefa_fleet.HAS_PURESTORAGE", True)
    def test_main_state_absent(
        self, mock_ansible_module, mock_get_array, mock_loose_version, mock_delete_fleet
    ):
        """Test main() calls delete_fleet when state=absent"""
        from plugins.modules.purefa_fleet import main

        mock_loose_version.side_effect = lambda x: float(x) if x else 0.0

        mock_module = Mock()
        mock_module.params = {
            "state": "absent",
            "name": "test-fleet",
            "member_url": None,
        }
        mock_ansible_module.return_value = mock_module
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.40"
        mock_fleet = Mock()
        mock_array.get_fleets.return_value = Mock(status_code=200, items=[mock_fleet])
        mock_get_array.return_value = mock_array

        main()

        mock_delete_fleet.assert_called_once()

    @patch("plugins.modules.purefa_fleet.LooseVersion")
    @patch("plugins.modules.purefa_fleet.get_array")
    @patch("plugins.modules.purefa_fleet.AnsibleModule")
    @patch("plugins.modules.purefa_fleet.HAS_PURESTORAGE", True)
    def test_main_no_change(
        self, mock_ansible_module, mock_get_array, mock_loose_version
    ):
        """Test main() exits with no change when no action needed"""
        from plugins.modules.purefa_fleet import main

        mock_loose_version.side_effect = lambda x: float(x) if x else 0.0

        mock_module = Mock()
        mock_module.params = {
            "state": "create",
            "name": "test-fleet",
            "rename": None,
            "member_url": None,
        }
        mock_ansible_module.return_value = mock_module
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.40"
        # Fleet already exists, so create does nothing
        mock_fleet = Mock()
        mock_array.get_fleets.return_value = Mock(status_code=200, items=[mock_fleet])
        mock_get_array.return_value = mock_array

        main()

        mock_module.exit_json.assert_called_once_with(changed=False)


class TestSecretOptions:
    """Options that carry a secret are never logged"""

    @patch("plugins.modules.purefa_fleet.purefa_argument_spec")
    @patch("plugins.modules.purefa_fleet.AnsibleModule")
    def test_member_api_is_no_log(self, mock_ansible_module, mock_argument_spec):
        """member_api is declared no_log in the argument spec"""
        import pytest
        from plugins.modules.purefa_fleet import main

        mock_argument_spec.return_value = {}
        mock_ansible_module.side_effect = SystemExit(0)

        with pytest.raises(SystemExit):
            main()

        argument_spec = mock_ansible_module.call_args[0][0]
        assert argument_spec["member_api"]["no_log"] is True

    @patch("plugins.modules.purefa_fleet.get_tls_arguments")
    @patch("plugins.modules.purefa_fleet.flasharray")
    @patch("plugins.modules.purefa_fleet.HAS_DISTRO", False)
    @patch("plugins.modules.purefa_fleet.HAS_URLLIB3", False)
    def test_member_login_carries_the_tls_settings(self, mock_flasharray, mock_tls):
        """The member array token is sent over the connection the task asked for"""
        from plugins.modules.purefa_fleet import delete_fleet_members

        mock_tls.return_value = {"configuration": "verified"}
        mock_module = Mock()
        mock_module.check_mode = False
        mock_module.params = {
            "name": "test-fleet",
            "member_url": "array.example.com",
            "member_api": "fake-api-token",
            "disable_warnings": False,
        }
        mock_array = Mock()
        mock_remote = Mock()
        mock_remote_array = Mock()
        mock_remote_array.name = "remote-array"
        mock_remote.get_arrays.return_value = Mock(items=[mock_remote_array])
        mock_flasharray.Client.return_value = mock_remote
        mock_member = Mock()
        mock_member.member.name = "other-array"
        mock_array.get_fleets_members.return_value = Mock(items=[mock_member])

        delete_fleet_members(mock_module, mock_array)

        mock_tls.assert_called_once_with(mock_module)
        assert mock_flasharray.Client.call_args[1]["configuration"] == "verified"


# wave 2 crash tests
class TestFleetDispatch:
    """What main() does with the state, the options and the fleet it finds"""

    def _run(self, params, fleets, status=200, check_response=None):
        from plugins.modules.purefa_fleet import main

        module = Mock()
        module.params = {
            "state": "present",
            "name": None,
            "rename": None,
            "member_url": None,
            "member_api": None,
        }
        module.params.update(params)
        module.fail_json.side_effect = SystemExit(1)
        module.exit_json.side_effect = SystemExit(0)
        array = Mock()
        array.get_rest_version.return_value = "2.40"
        array.get_fleets.return_value = Mock(status_code=status, items=fleets)
        patches = [
            patch("plugins.modules.purefa_fleet.AnsibleModule", return_value=module),
            patch("plugins.modules.purefa_fleet.get_array", return_value=array),
            patch("plugins.modules.purefa_fleet.HAS_PURESTORAGE", True),
            patch(
                "plugins.modules.purefa_fleet.LooseVersion",
                side_effect=lambda x: float(x) if x else 0.0,
            ),
            patch(
                "plugins.modules.purefa_fleet.check_response",
                side_effect=check_response,
            ),
            patch("plugins.modules.purefa_fleet.add_fleet_members"),
            patch("plugins.modules.purefa_fleet.rename_fleet"),
        ]
        started = [item.start() for item in patches]
        try:
            main()
        except SystemExit:
            pass
        finally:
            for item in patches:
                item.stop()
        return module, started

    @staticmethod
    def _fleet(name="fleet1"):
        fleet = Mock()
        fleet.name = name
        return fleet

    def test_rename_on_an_array_in_no_fleet_fails_cleanly(self):
        """It was an IndexError"""
        module, started = self._run({"rename": "new-name"}, [])

        assert "not in a fleet" in module.fail_json.call_args[1]["msg"]
        started[6].assert_not_called()

    def test_rename_uses_the_fleet_the_array_is_in(self):
        module, started = self._run({"rename": "new-name"}, [self._fleet("fleet1")])

        assert started[6].call_args[0][2] == "fleet1"

    def test_adding_a_member_on_an_array_in_no_fleet_fails(self):
        """It reported ok and did nothing"""
        module, started = self._run(
            {"name": "fleet1", "member_url": "array2", "member_api": "token"}, []
        )

        assert "state: create" in module.fail_json.call_args[1]["msg"]
        started[5].assert_not_called()

    def test_present_with_only_the_name_of_the_existing_fleet(self):
        """It failed with missing required arguments"""
        for name in ("fleet1", None):
            module, started = self._run({"name": name}, [self._fleet("fleet1")])

            module.exit_json.assert_called_once_with(changed=False)
            module.fail_json.assert_not_called()
            started[5].assert_not_called()

    def test_member_is_added_when_given(self):
        module, started = self._run(
            {"name": "fleet1", "member_url": "array2", "member_api": "token"},
            [self._fleet("fleet1")],
        )

        started[5].assert_called_once()

    def test_refused_fleet_read_is_reported(self):
        """Any answer but 200 or 404 was an AttributeError"""
        module, started = self._run(
            {"name": "fleet1"}, None, status=403, check_response=SystemExit(1)
        )

        assert started[4].call_args[0][0].status_code == 403
        module.exit_json.assert_not_called()

    def test_rename_and_member_are_mutually_exclusive(self):
        module, started = self._run({"name": "fleet1"}, [self._fleet("fleet1")])

        assert started[0].call_args[1]["mutually_exclusive"] == [
            ["rename", "member_url"]
        ]


class TestAddFleetMembersKey:
    """A fleet key is made only when a member is about to join"""

    def _run(self, check_mode, already_member):
        from plugins.modules.purefa_fleet import add_fleet_members

        mock_module = Mock()
        mock_module.check_mode = check_mode
        mock_module.params = {
            "name": "test-fleet",
            "member_url": "https://array.example.com",
            "member_api": "fake-api-token",
            "disable_warnings": False,
        }
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        joined = Mock()
        joined.member.name = "member1"
        mock_array.get_fleets_members.return_value = Mock(
            items=[joined] if already_member else []
        )
        mock_array.post_fleets_fleet_key.return_value = Mock(
            status_code=200, items=[Mock(fleet_key="key")]
        )
        remote_array = Mock()
        remote_array.name = "member1"
        with patch("plugins.modules.purefa_fleet.flasharray") as mock_flasharray, patch(
            "plugins.modules.purefa_fleet.HAS_DISTRO", False
        ), patch("plugins.modules.purefa_fleet.HAS_URLLIB3", False), patch(
            "plugins.modules.purefa_fleet.check_response"
        ):
            remote = mock_flasharray.Client.return_value
            remote.get_arrays.return_value = Mock(items=[remote_array])
            add_fleet_members(mock_module, mock_array)
        return mock_module, mock_array, remote

    def test_check_mode_makes_no_key(self):
        module, array, remote = self._run(True, False)

        array.post_fleets_fleet_key.assert_not_called()
        remote.post_fleets_members.assert_not_called()
        module.exit_json.assert_called_once_with(changed=True)

    def test_existing_member_makes_no_key(self):
        module, array, remote = self._run(False, True)

        array.post_fleets_fleet_key.assert_not_called()
        remote.post_fleets_members.assert_not_called()
        module.exit_json.assert_called_once_with(changed=False)

    def test_new_member_gets_a_key_then_joins(self):
        module, array, remote = self._run(False, False)

        array.post_fleets_fleet_key.assert_called_once()
        remote.post_fleets_members.assert_called_once()
        module.exit_json.assert_called_once_with(changed=True)
