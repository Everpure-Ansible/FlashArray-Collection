# Copyright: (c) 2026, Everpure Ansible Team <pure-ansible-team@everpuredata.com>
# GNU General Public License v3.0+ (see COPYING.GPLv3 or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Unit tests for purefa_policy module."""

from __future__ import absolute_import, division, print_function

__metaclass__ = type

import sys
from unittest.mock import Mock, patch, MagicMock

import pytest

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
# Create a mock version module with real LooseVersion
mock_version_module = MagicMock()
from packaging.version import Version as LooseVersion

mock_version_module.LooseVersion = LooseVersion
sys.modules["ansible_collections.everpure.flasharray.plugins.module_utils.version"] = (
    mock_version_module
)


# Create proper helper functions that work with mocked arrays
def mock_get_with_context(client, method_name, context_version, module, **kwargs):
    """Mock helper that properly calls getattr on the client."""
    api_version = client.get_rest_version()
    method = getattr(client, method_name)
    if LooseVersion(context_version) <= LooseVersion(api_version) and module.params.get(
        "context"
    ):
        kwargs["context_names"] = [module.params["context"]]
    return method(**kwargs)


def mock_check_response(response, module, operation="Operation"):
    """Mock helper that checks API responses."""
    if hasattr(response, "status_code") and response.status_code != 200:
        error_detail = (
            response.errors[0].message
            if hasattr(response, "errors") and response.errors
            else "Unknown error"
        )
        module.fail_json(
            msg=f"{operation} failed. Error: {error_detail}",
            status_code=response.status_code,
            changed=False,
        )


# Create api_helpers mock with real implementations
mock_api_helpers = MagicMock()
mock_api_helpers.get_with_context = mock_get_with_context
mock_api_helpers.post_with_context = mock_get_with_context
mock_api_helpers.patch_with_context = mock_get_with_context
mock_api_helpers.delete_with_context = mock_get_with_context
mock_api_helpers.check_response = mock_check_response

sys.modules[
    "ansible_collections.everpure.flasharray.plugins.module_utils.api_helpers"
] = mock_api_helpers
sys.modules[
    "ansible_collections.everpure.flasharray.plugins.module_utils.error_handlers"
] = MagicMock()

from plugins.modules.purefa_policy import (
    delete_policy,
    rename_policy,
    create_policy,
    update_policy,
    main,
)


class TestDeletePolicy:
    """Tests for delete_policy function"""

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_delete_policy_check_mode(self, mock_lv):
        """Test delete_policy in check mode"""
        mock_module = Mock()
        mock_module.params = {
            "name": "policy1",
            "policy": "nfs",
            "client": None,
            "context": "",
        }
        mock_module.check_mode = True
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        delete_policy(mock_module, mock_array)

        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_delete_nfs_policy_success(self, mock_lv):
        """Test successful deletion of NFS policy"""
        mock_module = Mock()
        mock_module.params = {
            "name": "nfs_policy1",
            "policy": "nfs",
            "client": None,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_array.delete_policies_nfs.return_value.status_code = 200

        delete_policy(mock_module, mock_array)

        mock_array.delete_policies_nfs.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_delete_nfs_policy_failure(self, mock_lv):
        """Test failure to delete NFS policy"""
        mock_module = Mock()
        mock_module.params = {
            "name": "nfs_policy1",
            "policy": "nfs",
            "client": None,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_res = Mock()
        mock_res.status_code = 400
        mock_res.errors = [Mock(message="Policy in use")]
        mock_array.delete_policies_nfs.return_value = mock_res

        delete_policy(mock_module, mock_array)

        mock_module.fail_json.assert_called_once()

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_delete_smb_policy_success(self, mock_lv):
        """Test successful deletion of SMB policy"""
        mock_module = Mock()
        mock_module.params = {
            "name": "smb_policy1",
            "policy": "smb",
            "client": None,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_array.delete_policies_smb.return_value.status_code = 200

        delete_policy(mock_module, mock_array)

        mock_array.delete_policies_smb.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_delete_snapshot_policy_success(self, mock_lv):
        """Test successful deletion of Snapshot policy"""
        mock_module = Mock()
        mock_module.params = {
            "name": "snap_policy1",
            "policy": "snapshot",
            "snap_client_name": None,
            "directory": None,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_array.delete_policies_snapshot.return_value.status_code = 200

        delete_policy(mock_module, mock_array)

        mock_array.delete_policies_snapshot.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_delete_quota_policy_success(self, mock_lv):
        """Test successful deletion of Quota policy"""
        mock_module = Mock()
        mock_module.params = {
            "name": "quota_policy1",
            "policy": "quota",
            "context": "",
            "quota_limit": None,
            "directory": None,
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_array.delete_policies_quota.return_value.status_code = 200
        # Mock members and rules as empty lists
        mock_array.get_policies_quota_members.return_value.items = []
        mock_array.get_policies_quota_rules.return_value.items = []

        delete_policy(mock_module, mock_array)

        mock_array.delete_policies_quota.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_delete_autodir_policy_success(self, mock_lv):
        """Test successful deletion of Autodir policy"""
        mock_module = Mock()
        mock_module.params = {
            "name": "autodir_policy1",
            "policy": "autodir",
            "directory": None,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_array.delete_policies_autodir.return_value.status_code = 200

        delete_policy(mock_module, mock_array)

        mock_array.delete_policies_autodir.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_delete_password_policy_warns(self, mock_lv):
        """Test that deleting password policy shows warning"""
        mock_module = Mock()
        mock_module.params = {
            "name": "password_policy1",
            "policy": "password",
            "context": "",
            "quota_limit": None,
            "directory": None,
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        # Password policy also falls through to quota branch due to code structure
        mock_array.get_policies_quota_members.return_value.items = []
        mock_array.get_policies_quota_rules.return_value.items = []
        mock_array.delete_policies_quota.return_value.status_code = 200

        delete_policy(mock_module, mock_array)

        mock_module.warn.assert_called_once()

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_delete_nfs_policy_with_client_rule(self, mock_lv):
        """Test deletion of NFS policy client rule"""
        mock_module = Mock()
        mock_module.params = {
            "name": "nfs_policy1",
            "policy": "nfs",
            "client": "192.168.1.0/24",
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        # Mock existing rule - include status_code for get_with_context
        mock_rule = Mock()
        mock_rule.client = "192.168.1.0/24"
        mock_rule.name = "rule1"
        mock_array.get_policies_nfs_client_rules.return_value.items = [mock_rule]
        mock_array.get_policies_nfs_client_rules.return_value.status_code = 200
        mock_array.delete_policies_nfs_client_rules.return_value.status_code = 200

        delete_policy(mock_module, mock_array)

        mock_array.delete_policies_nfs_client_rules.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_delete_smb_policy_with_client_rule(self, mock_lv):
        """Test deletion of SMB policy client rule"""
        mock_module = Mock()
        mock_module.params = {
            "name": "smb_policy1",
            "policy": "smb",
            "client": "client1",
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        # Mock existing rule - include status_code for get_with_context
        mock_rule = Mock()
        mock_rule.client = "client1"
        mock_rule.name = "rule1"
        mock_array.get_policies_smb_client_rules.return_value.items = [mock_rule]
        mock_array.get_policies_smb_client_rules.return_value.status_code = 200
        mock_array.delete_policies_smb_client_rules.return_value.status_code = 200

        delete_policy(mock_module, mock_array)

        mock_array.delete_policies_smb_client_rules.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)


class TestRenamePolicy:
    """Tests for rename_policy function"""

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyPatch")
    @patch("plugins.modules.purefa_policy.patch_with_context")
    def test_rename_nfs_policy_check_mode(
        self, mock_patch_with_context, mock_policy_patch, mock_lv
    ):
        """Test rename_policy in check mode for NFS policy

        Check mode has to predict the rename, so it reports changed while
        leaving the array alone.
        """
        mock_module = Mock()
        mock_module.params = {
            "name": "old_policy",
            "rename": "new_policy",
            "policy": "nfs",
            "context": "",
        }
        mock_module.check_mode = True
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        rename_policy(mock_module, mock_array)

        mock_module.exit_json.assert_called_once_with(changed=True)
        mock_patch_with_context.assert_not_called()

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyPatch")
    def test_rename_nfs_policy_success(self, mock_policy_patch, mock_lv):
        """Test successful NFS policy rename"""
        mock_module = Mock()
        mock_module.params = {
            "name": "old_policy",
            "rename": "new_policy",
            "policy": "nfs",
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        # status_code == 200 means target name is available (can proceed)
        mock_array.get_policies.return_value.status_code = 200
        mock_array.patch_policies_nfs.return_value.status_code = 200

        rename_policy(mock_module, mock_array)

        mock_array.patch_policies_nfs.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyPatch")
    def test_rename_smb_policy_success(self, mock_policy_patch, mock_lv):
        """Test successful SMB policy rename"""
        mock_module = Mock()
        mock_module.params = {
            "name": "old_smb_policy",
            "rename": "new_smb_policy",
            "policy": "smb",
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_array.get_policies.return_value.status_code = 200
        mock_array.patch_policies_smb.return_value.status_code = 200

        rename_policy(mock_module, mock_array)

        mock_array.patch_policies_smb.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyPatch")
    def test_rename_snapshot_policy_success(self, mock_policy_patch, mock_lv):
        """Test successful snapshot policy rename"""
        mock_module = Mock()
        mock_module.params = {
            "name": "old_snap_policy",
            "rename": "new_snap_policy",
            "policy": "snapshot",
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_array.get_policies.return_value.status_code = 200
        mock_array.patch_policies_snapshot.return_value.status_code = 200

        rename_policy(mock_module, mock_array)

        mock_array.patch_policies_snapshot.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyPatch")
    def test_rename_quota_policy_success(self, mock_policy_patch, mock_lv):
        """Test successful quota policy rename"""
        mock_module = Mock()
        mock_module.params = {
            "name": "old_quota_policy",
            "rename": "new_quota_policy",
            "policy": "quota",
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_array.get_policies.return_value.status_code = 200
        mock_array.patch_policies_quota.return_value.status_code = 200

        rename_policy(mock_module, mock_array)

        mock_array.patch_policies_quota.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyPatch")
    def test_rename_password_policy_fails(self, mock_policy_patch, mock_lv):
        """Test that password policy rename fails with message"""
        mock_module = Mock()
        mock_module.params = {
            "name": "old_password_policy",
            "rename": "new_password_policy",
            "policy": "password",
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        # status_code == 200 means target doesn't exist (can proceed)
        mock_array.get_policies.return_value.status_code = 200

        rename_policy(mock_module, mock_array)

        # Should fail because password policy rename is not supported
        mock_module.fail_json.assert_called()

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyPatch")
    def test_rename_policy_target_exists(self, mock_policy_patch, mock_lv):
        """Test rename fails when target policy already exists"""
        mock_module = Mock()
        mock_module.params = {
            "name": "old_policy",
            "rename": "existing_policy",
            "policy": "nfs",
            "context": "",
        }
        mock_module.check_mode = False
        # fail_json should raise SystemExit to stop execution
        mock_module.fail_json.side_effect = SystemExit(1)
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        # status_code == 200 means target policy exists (fail)
        mock_array.get_policies.return_value.status_code = 200

        with pytest.raises(SystemExit):
            rename_policy(mock_module, mock_array)

        # Should fail because target policy already exists
        mock_module.fail_json.assert_called()


class TestCreatePolicy:
    """Tests for create_policy function"""

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyPost")
    @patch("plugins.modules.purefa_policy.PolicyNfsPatch")
    def test_create_nfs_policy_check_mode(self, mock_nfs_patch, mock_post, mock_lv):
        """Test create_policy in check mode"""
        mock_module = Mock()
        mock_module.params = {
            "name": "new_nfs_policy",
            "policy": "nfs",
            "enabled": True,
            "client": None,
            "context": "",
        }
        mock_module.check_mode = True
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        create_policy(mock_module, mock_array, False)

        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyPost")
    @patch("plugins.modules.purefa_policy.PolicyNfsPatch")
    def test_create_nfs_policy_success(self, mock_nfs_patch, mock_post, mock_lv):
        """Test successful NFS policy creation"""
        mock_module = Mock()
        mock_module.params = {
            "name": "new_nfs_policy",
            "policy": "nfs",
            "enabled": True,
            "client": None,
            "user_mapping": True,
            "context": "",
            "security": None,
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_array.post_policies_nfs.return_value.status_code = 200
        mock_array.patch_policies_nfs.return_value.status_code = 200

        create_policy(mock_module, mock_array, False)

        mock_array.post_policies_nfs.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyPost")
    @patch("plugins.modules.purefa_policy.PolicySmbPatch")
    def test_create_smb_policy_success(self, mock_smb_patch, mock_post, mock_lv):
        """Test successful SMB policy creation"""
        mock_module = Mock()
        mock_module.params = {
            "name": "new_smb_policy",
            "policy": "smb",
            "enabled": True,
            "client": None,
            "smb_anon_allowed": False,
            "smb_encrypt": False,
            "access_based_enumeration": False,
            "continuous_availability": False,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.43"
        mock_array.post_policies_smb.return_value.status_code = 200
        mock_array.patch_policies_smb.return_value.status_code = 200

        create_policy(mock_module, mock_array, False)

        mock_array.post_policies_smb.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyPost")
    def test_create_snapshot_policy_success(self, mock_post, mock_lv):
        """Test successful Snapshot policy creation"""
        mock_module = Mock()
        mock_module.params = {
            "name": "new_snap_policy",
            "policy": "snapshot",
            "enabled": True,
            "snap_client_name": None,
            "directory": None,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_array.post_policies_snapshot.return_value.status_code = 200

        create_policy(mock_module, mock_array, False)

        mock_array.post_policies_snapshot.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyPost")
    def test_create_quota_policy_success(self, mock_post, mock_lv):
        """Test successful Quota policy creation (no quota_limit)"""
        mock_module = Mock()
        mock_module.params = {
            "name": "new_quota_policy",
            "policy": "quota",
            "enabled": True,
            "quota_enforced": True,
            "quota_limit": None,
            "quota_notifications": "warning",
            "context": "",
            "ignore_usage": False,
            "directory": None,
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_array.post_policies_quota.return_value.status_code = 200

        create_policy(mock_module, mock_array, False)

        mock_array.post_policies_quota.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyPost")
    def test_create_autodir_policy_success(self, mock_post, mock_lv):
        """Test successful Autodir policy creation"""
        mock_module = Mock()
        mock_module.params = {
            "name": "new_autodir_policy",
            "policy": "autodir",
            "enabled": True,
            "directory": None,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_array.post_policies_autodir.return_value.status_code = 200

        create_policy(mock_module, mock_array, False)

        mock_array.post_policies_autodir.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyPost")
    def test_create_nfs_policy_failure(self, mock_post, mock_lv):
        """Test NFS policy creation failure"""
        mock_module = Mock()
        mock_module.params = {
            "name": "new_nfs_policy",
            "policy": "nfs",
            "enabled": True,
            "client": None,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_res = Mock()
        mock_res.status_code = 400
        mock_res.errors = [Mock(message="Creation failed")]
        mock_array.post_policies_nfs.return_value = mock_res

        create_policy(mock_module, mock_array, False)

        mock_module.fail_json.assert_called_once()


class TestUpdatePolicy:
    """Tests for update_policy function"""

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_update_nfs_policy_check_mode(self, mock_lv):
        """Test update_policy for NFS in check mode"""
        mock_module = Mock()
        mock_module.params = {
            "name": "nfs_policy1",
            "policy": "nfs",
            "enabled": True,
            "context": "",
            "nfs_version": None,
            "user_mapping": None,
            "client": None,
        }
        mock_module.check_mode = True
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        # Mock current policy
        mock_policy = Mock()
        mock_policy.enabled = False  # Different from module.params["enabled"]
        mock_policy.nfs_version = []
        mock_array.get_policies_nfs.return_value.items = [mock_policy]
        mock_array.get_policies_nfs.return_value.status_code = 200

        # Mock items for user_mapping
        mock_user_map_item = Mock()
        mock_user_map_item.user_mapping_enabled = False
        mock_array.get_policies_nfs.return_value.items = [mock_user_map_item]

        update_policy(mock_module, mock_array, "2.38", False)

        mock_module.exit_json.assert_called_once()

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyPatch")
    def test_update_nfs_policy_enable(self, mock_patch, mock_lv):
        """Test enabling NFS policy"""
        mock_module = Mock()
        mock_module.params = {
            "name": "nfs_policy1",
            "policy": "nfs",
            "enabled": True,
            "context": "",
            "nfs_version": None,
            "user_mapping": None,
            "client": None,
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        # Mock current policy
        mock_policy = Mock()
        mock_policy.enabled = False  # Different from module.params["enabled"]
        mock_policy.nfs_version = []
        mock_array.get_policies_nfs.return_value.items = [mock_policy]
        mock_array.get_policies_nfs.return_value.status_code = 200

        # Mock user_mapping item
        mock_user_map_item = Mock()
        mock_user_map_item.user_mapping_enabled = False
        mock_array.get_policies_nfs.return_value.items = [mock_user_map_item]

        # Mock patch response
        mock_array.patch_policies_nfs.return_value.status_code = 200

        update_policy(mock_module, mock_array, "2.38", False)

        mock_array.patch_policies_nfs.assert_called()
        mock_module.exit_json.assert_called()

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_update_smb_policy_check_mode(self, mock_lv):
        """Test update_policy for SMB in check mode"""
        mock_module = Mock()
        mock_module.params = {
            "name": "smb_policy1",
            "policy": "smb",
            "enabled": True,
            "context": "",
            "client": None,
            "smb_anon_allowed": None,
            "smb_continuous_avail": None,
            "smb_access_based_enum": None,
        }
        mock_module.check_mode = True
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        # Mock current policy
        mock_policy = Mock()
        mock_policy.enabled = False  # Different
        mock_array.get_policies_smb.return_value.items = [mock_policy]
        mock_array.get_policies_smb.return_value.status_code = 200

        update_policy(mock_module, mock_array, "2.38", False)

        mock_module.exit_json.assert_called_once()

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_update_snapshot_policy_check_mode(self, mock_lv):
        """Test update_policy for snapshot in check mode"""
        mock_module = Mock()
        mock_module.params = {
            "name": "snap_policy1",
            "policy": "snapshot",
            "enabled": True,
            "context": "",
            "directory": None,
            "snap_at": None,
            "snap_every": None,
            "snap_keep_for": None,
            "snap_client_name": None,
            "snap_suffix": None,
            "snap_timezone": None,
        }
        mock_module.check_mode = True
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        # Mock current policy
        mock_policy = Mock()
        mock_policy.enabled = False  # Different
        mock_array.get_policies_snapshot.return_value.items = [mock_policy]
        mock_array.get_policies_snapshot.return_value.status_code = 200

        update_policy(mock_module, mock_array, "2.38", False)

        mock_module.exit_json.assert_called_once()

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_update_quota_policy_check_mode(self, mock_lv):
        """Test update_policy for quota in check mode"""
        mock_module = Mock()
        mock_module.params = {
            "name": "quota_policy1",
            "policy": "quota",
            "enabled": True,
            "context": "",
            "quota_enforced": True,
            "quota_limit": None,
            "quota_notifications": "warning",
            "directory": None,
            "ignore_usage": False,
        }
        mock_module.check_mode = True
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        # Mock current policy
        mock_policy = Mock()
        mock_policy.enabled = False  # Different
        mock_array.get_policies_quota.return_value.items = [mock_policy]
        mock_array.get_policies_quota.return_value.status_code = 200

        update_policy(mock_module, mock_array, "2.38", False)

        mock_module.exit_json.assert_called_once()


class TestUpdatePolicySuccess:
    """Test cases for update_policy success paths"""

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_update_nfs_policy_success(self, mock_lv):
        """Test update_policy for NFS with actual changes"""
        mock_module = Mock()
        mock_module.params = {
            "name": "nfs_policy1",
            "policy": "nfs",
            "enabled": True,
            "context": "",
            "client": None,
            "nfs_access": None,
            "nfs_permission": None,
            "nfs_version": None,
            "user_mapping": False,
            "security": None,
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        # Mock current policy with different enabled state
        mock_policy = Mock()
        mock_policy.enabled = False
        mock_policy.user_mapping_enabled = False
        mock_policy.security = None
        mock_policy.nfs_version = None
        mock_array.get_policies_nfs.return_value.items = [mock_policy]
        mock_array.get_policies_nfs.return_value.status_code = 200
        mock_array.patch_policies_nfs.return_value = Mock(status_code=200)

        update_policy(mock_module, mock_array, "2.38", False)

        mock_array.patch_policies_nfs.assert_called()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_update_smb_policy_success(self, mock_lv):
        """Test update_policy for SMB with actual changes"""
        mock_module = Mock()
        mock_module.params = {
            "name": "smb_policy1",
            "policy": "smb",
            "enabled": True,
            "context": "",
            "client": None,
            "smb_access": None,
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        # Mock current policy with different enabled state
        mock_policy = Mock()
        mock_policy.enabled = False
        mock_array.get_policies_smb.return_value.items = [mock_policy]
        mock_array.get_policies_smb.return_value.status_code = 200
        mock_array.patch_policies_smb.return_value = Mock(status_code=200)

        update_policy(mock_module, mock_array, "2.38", False)

        mock_array.patch_policies_smb.assert_called()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_update_snapshot_policy_success(self, mock_lv):
        """Test update_policy for snapshot with actual changes"""
        mock_module = Mock()
        mock_module.params = {
            "name": "snap_policy1",
            "policy": "snapshot",
            "enabled": True,
            "context": "",
            "snap_at": None,
            "snap_every": None,
            "snap_keep_for": None,
            "snap_client_name": None,
            "directory": None,
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        # Mock current policy with different enabled state
        mock_policy = Mock()
        mock_policy.enabled = False
        mock_policy.rules = []
        mock_array.get_policies_snapshot.return_value.items = [mock_policy]
        mock_array.get_policies_snapshot.return_value.status_code = 200
        mock_array.patch_policies_snapshot.return_value = Mock(status_code=200)

        update_policy(mock_module, mock_array, "2.38", False)

        mock_array.patch_policies_snapshot.assert_called()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_update_quota_policy_success(self, mock_lv):
        """Test update_policy for quota with actual changes"""
        mock_module = Mock()
        mock_module.params = {
            "name": "quota_policy1",
            "policy": "quota",
            "enabled": True,
            "context": "",
            "quota_enforced": True,
            "quota_limit": None,
            "quota_notifications": "warning",
            "directory": None,
            "ignore_usage": False,
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        # Mock current policy with different enabled state
        mock_policy = Mock()
        mock_policy.enabled = False
        mock_array.get_policies_quota.return_value.items = [mock_policy]
        mock_array.get_policies_quota.return_value.status_code = 200
        mock_array.patch_policies_quota.return_value = Mock(status_code=200)

        update_policy(mock_module, mock_array, "2.38", False)

        mock_array.patch_policies_quota.assert_called()
        mock_module.exit_json.assert_called_once_with(changed=True)


class TestDeletePolicySuccess:
    """Test cases for delete_policy success paths"""

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_delete_nfs_policy_with_client_rule(self, mock_lv):
        """Test successful deletion of NFS client rule"""
        mock_module = Mock()
        mock_module.params = {
            "name": "nfs_policy1",
            "policy": "nfs",
            "client": "192.168.1.0/24",
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        # Mock existing rule - include status_code for get_with_context
        mock_rule = Mock()
        mock_rule.client = "192.168.1.0/24"
        mock_rule.name = "rule1"
        mock_array.get_policies_nfs_client_rules.return_value.items = [mock_rule]
        mock_array.get_policies_nfs_client_rules.return_value.status_code = 200
        mock_array.delete_policies_nfs_client_rules.return_value.status_code = 200

        delete_policy(mock_module, mock_array)

        mock_array.delete_policies_nfs_client_rules.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_delete_smb_policy_with_client_rule(self, mock_lv):
        """Test successful deletion of SMB client rule"""
        mock_module = Mock()
        mock_module.params = {
            "name": "smb_policy1",
            "policy": "smb",
            "client": "192.168.1.0/24",
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        # Mock existing rule - include status_code for get_with_context
        mock_rule = Mock()
        mock_rule.client = "192.168.1.0/24"
        mock_rule.name = "smb_rule1"
        mock_array.get_policies_smb_client_rules.return_value.items = [mock_rule]
        mock_array.get_policies_smb_client_rules.return_value.status_code = 200
        mock_array.delete_policies_smb_client_rules.return_value.status_code = 200

        delete_policy(mock_module, mock_array)

        mock_array.delete_policies_smb_client_rules.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_delete_autodir_policy_success(self, mock_lv):
        """Test successful deletion of autodir policy"""
        mock_module = Mock()
        mock_module.params = {
            "name": "autodir_policy1",
            "policy": "autodir",
            "context": "",
            "directory": None,
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_array.delete_policies_autodir.return_value.status_code = 200

        delete_policy(mock_module, mock_array)

        mock_array.delete_policies_autodir.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_delete_nfs_policy_full(self, mock_lv):
        """Test successful full deletion of NFS policy"""
        mock_module = Mock()
        mock_module.params = {
            "name": "nfs_policy1",
            "policy": "nfs",
            "client": None,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_array.delete_policies_nfs.return_value = Mock(status_code=200)

        delete_policy(mock_module, mock_array)

        mock_array.delete_policies_nfs.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_delete_smb_policy_full(self, mock_lv):
        """Test successful full deletion of SMB policy"""
        mock_module = Mock()
        mock_module.params = {
            "name": "smb_policy1",
            "policy": "smb",
            "client": None,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_array.delete_policies_smb.return_value = Mock(status_code=200)

        delete_policy(mock_module, mock_array)

        mock_array.delete_policies_smb.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_delete_snapshot_policy_full(self, mock_lv):
        """Test successful full deletion of snapshot policy"""
        mock_module = Mock()
        mock_module.params = {
            "name": "snap_policy1",
            "policy": "snapshot",
            "snap_client_name": None,
            "directory": None,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_array.delete_policies_snapshot.return_value = Mock(status_code=200)

        delete_policy(mock_module, mock_array)

        mock_array.delete_policies_snapshot.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_delete_quota_policy_success(self, mock_lv):
        """Test successful deletion of quota policy"""
        mock_module = Mock()
        mock_module.params = {
            "name": "quota_policy1",
            "policy": "quota",
            "directory": None,
            "quota_limit": None,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        # Mock get_policies_quota_members to return empty list (no members)
        mock_array.get_policies_quota_members.return_value = Mock(items=[])
        mock_array.delete_policies_quota.return_value = Mock(status_code=200)

        delete_policy(mock_module, mock_array)

        mock_array.delete_policies_quota.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)


class TestCreatePolicySuccess:
    """Test cases for create_policy success paths"""

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_create_nfs_policy_basic(self, mock_lv):
        """Test successful creation of basic NFS policy"""
        mock_module = Mock()
        mock_module.params = {
            "name": "nfs_policy1",
            "policy": "nfs",
            "enabled": True,
            "context": "",
            "client": None,
            "user_mapping": False,
            "nfs_version": None,
            "security": None,
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_array.post_policies_nfs.return_value = Mock(status_code=200)
        mock_array.patch_policies_nfs.return_value = Mock(status_code=200)

        create_policy(mock_module, mock_array, False)

        mock_array.post_policies_nfs.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_create_smb_policy_basic(self, mock_lv):
        """Test successful creation of basic SMB policy"""
        mock_module = Mock()
        mock_module.params = {
            "name": "smb_policy1",
            "policy": "smb",
            "enabled": True,
            "context": "",
            "client": None,
            "smb_access": None,
            "access_based_enumeration": False,
            "continuous_availability": False,
            "smb_anon_allowed": False,
            "smb_encrypt": False,
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_array.post_policies_smb.return_value = Mock(status_code=200)
        mock_array.patch_policies_smb.return_value = Mock(status_code=200)

        create_policy(mock_module, mock_array, False)

        mock_array.post_policies_smb.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)


class TestRenamePolicySuccess:
    """Test cases for rename_policy success paths"""

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_rename_nfs_policy_success(self, mock_lv):
        """Test successful rename of NFS policy"""
        mock_module = Mock()
        mock_module.params = {
            "name": "old_nfs_policy",
            "rename": "new_nfs_policy",
            "policy": "nfs",
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        # Target policy doesn't exist (404 error)
        mock_array.get_policies.return_value = Mock(status_code=404)
        mock_array.patch_policies_nfs.return_value = Mock(status_code=200)

        rename_policy(mock_module, mock_array)

        mock_array.patch_policies_nfs.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_rename_smb_policy_success(self, mock_lv):
        """Test successful rename of SMB policy"""
        mock_module = Mock()
        mock_module.params = {
            "name": "old_smb_policy",
            "rename": "new_smb_policy",
            "policy": "smb",
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_array.get_policies.return_value = Mock(status_code=404)
        mock_array.patch_policies_smb.return_value = Mock(status_code=200)

        rename_policy(mock_module, mock_array)

        mock_array.patch_policies_smb.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_rename_snapshot_policy_success(self, mock_lv):
        """Test successful rename of snapshot policy"""
        mock_module = Mock()
        mock_module.params = {
            "name": "old_snap_policy",
            "rename": "new_snap_policy",
            "policy": "snapshot",
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_array.get_policies.return_value = Mock(status_code=404)
        mock_array.patch_policies_snapshot.return_value = Mock(status_code=200)

        rename_policy(mock_module, mock_array)

        mock_array.patch_policies_snapshot.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_rename_quota_policy_success(self, mock_lv):
        """Test successful rename of quota policy"""
        mock_module = Mock()
        mock_module.params = {
            "name": "old_quota_policy",
            "rename": "new_quota_policy",
            "policy": "quota",
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_array.get_policies.return_value = Mock(status_code=404)
        mock_array.patch_policies_quota.return_value = Mock(status_code=200)

        rename_policy(mock_module, mock_array)

        mock_array.patch_policies_quota.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)


class TestDeletePolicyAutodir:
    """Test cases for delete_policy with autodir policy type"""

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_delete_autodir_policy_success(self, mock_lv):
        """Test successful deletion of autodir policy"""
        mock_module = Mock()
        mock_module.params = {
            "name": "autodir_policy",
            "policy": "autodir",
            "client": None,
            "directory": None,
            "snap_client_name": None,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_array.delete_policies_autodir.return_value = Mock(status_code=200)

        delete_policy(mock_module, mock_array)

        mock_array.delete_policies_autodir.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_delete_autodir_policy_older_api(self, mock_lv):
        """Test deletion of autodir policy with older API version"""
        mock_module = Mock()
        mock_module.params = {
            "name": "autodir_policy",
            "policy": "autodir",
            "client": None,
            "directory": None,
            "snap_client_name": None,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.30"  # Older than CONTEXT_VERSION
        mock_array.delete_policies_autodir.return_value = Mock(status_code=200)

        delete_policy(mock_module, mock_array)

        mock_array.delete_policies_autodir.assert_called_once_with(
            names=["autodir_policy"]
        )
        mock_module.exit_json.assert_called_once_with(changed=True)


class TestDeletePolicySnapshotExtended:
    """Extended test cases for delete_policy with snapshot policy"""

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_delete_snapshot_policy_success(self, mock_lv):
        """Test successful deletion of entire snapshot policy"""
        mock_module = Mock()
        mock_module.params = {
            "name": "snap_policy",
            "policy": "snapshot",
            "client": None,
            "directory": None,
            "snap_client_name": None,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_array.delete_policies_snapshot.return_value = Mock(status_code=200)

        delete_policy(mock_module, mock_array)

        mock_array.delete_policies_snapshot.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_delete_snapshot_policy_with_rule(self, mock_lv):
        """Test deletion of snapshot rule from policy"""
        mock_module = Mock()
        mock_module.params = {
            "name": "snap_policy",
            "policy": "snapshot",
            "client": None,
            "directory": None,
            "snap_client_name": "daily_snap",
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_rule = Mock()
        mock_rule.client_name = "daily_snap"
        mock_rule.name = "rule1"
        # Include status_code for get_with_context
        mock_array.get_policies_snapshot_rules.return_value = Mock(
            items=[mock_rule], status_code=200
        )
        mock_array.delete_policies_snapshot_rules.return_value = Mock(status_code=200)

        delete_policy(mock_module, mock_array)

        mock_array.delete_policies_snapshot_rules.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)


class TestCreatePolicyAutodir:
    """Test cases for create_policy with autodir policy type"""

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyPost")
    def test_create_autodir_policy_success(self, mock_policy_post, mock_lv):
        """Test successful creation of autodir policy"""
        mock_module = Mock()
        mock_module.params = {
            "name": "autodir_policy",
            "policy": "autodir",
            "enabled": True,
            "directory": None,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_array.post_policies_autodir.return_value = Mock(status_code=200)

        create_policy(mock_module, mock_array, False)

        mock_array.post_policies_autodir.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)


class TestCreatePolicyNfs:
    """Test cases for create_policy with NFS policy type"""

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyPost")
    def test_create_nfs_policy_basic(self, mock_policy_post, mock_lv):
        """Test basic NFS policy creation"""
        mock_module = Mock()
        mock_module.params = {
            "name": "nfs_policy",
            "policy": "nfs",
            "enabled": True,
            "client": None,
            "user_mapping": True,
            "nfs_version": None,
            "security": None,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_array.post_policies_nfs.return_value = Mock(status_code=200)
        mock_array.patch_policies_nfs.return_value = Mock(status_code=200)

        create_policy(mock_module, mock_array, False)

        mock_array.post_policies_nfs.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyPost")
    def test_create_nfs_policy_check_mode(self, mock_policy_post, mock_lv):
        """Test NFS policy creation in check mode"""
        mock_module = Mock()
        mock_module.params = {
            "name": "nfs_policy",
            "policy": "nfs",
            "enabled": True,
            "context": "",
        }
        mock_module.check_mode = True
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        create_policy(mock_module, mock_array, False)

        mock_array.post_policies_nfs.assert_not_called()
        mock_module.exit_json.assert_called_once_with(changed=True)


class TestCreatePolicySmb:
    """Test cases for create_policy with SMB policy type"""

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyPost")
    def test_create_smb_policy_basic(self, mock_policy_post, mock_lv):
        """Test basic SMB policy creation"""
        mock_module = Mock()
        mock_module.params = {
            "name": "smb_policy",
            "policy": "smb",
            "enabled": True,
            "smb_anon_allowed": False,
            "smb_encrypt": False,
            "access_based_enumeration": False,
            "continuous_availability": False,
            "client": None,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_array.post_policies_smb.return_value = Mock(status_code=200)
        mock_array.patch_policies_smb.return_value = Mock(status_code=200)

        create_policy(mock_module, mock_array, False)

        mock_array.post_policies_smb.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)


class TestCreatePolicySnapshot:
    """Test cases for create_policy with snapshot policy type"""

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyPost")
    def test_create_snapshot_policy_basic(self, mock_policy_post, mock_lv):
        """Test basic snapshot policy creation"""
        mock_module = Mock()
        mock_module.params = {
            "name": "snap_policy",
            "policy": "snapshot",
            "enabled": True,
            "snap_client_name": None,
            "snap_every": None,
            "snap_keep_for": None,
            "snap_at": None,
            "directory": None,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_array.post_policies_snapshot.return_value = Mock(status_code=200)

        create_policy(mock_module, mock_array, False)

        mock_array.post_policies_snapshot.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)


class TestCreatePolicyQuota:
    """Test cases for create_policy with quota policy type"""

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyPost")
    def test_create_quota_policy_basic(self, mock_policy_post, mock_lv):
        """Test basic quota policy creation"""
        mock_module = Mock()
        mock_module.params = {
            "name": "quota_policy",
            "policy": "quota",
            "enabled": True,
            "quota_limit": None,
            "directory": None,
            "quota_enforced": False,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_array.post_policies_quota.return_value = Mock(status_code=200)

        create_policy(mock_module, mock_array, False)

        mock_array.post_policies_quota.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)


class TestUpdatePolicyNfs:
    """Test cases for update_policy with NFS policy type"""

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyNfsPatch")
    @patch("plugins.modules.purefa_policy.PolicyPatch")
    def test_update_nfs_policy_enable_change(
        self, mock_policy_patch, mock_nfs_patch, mock_lv
    ):
        """Test updating NFS policy enabled state"""
        mock_module = Mock()
        mock_module.params = {
            "name": "nfs_policy",
            "policy": "nfs",
            "enabled": False,
            "client": None,
            "user_mapping": True,
            "nfs_version": None,
            "security": None,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_current = Mock()
        mock_current.enabled = True
        mock_current.user_mapping_enabled = True
        mock_array.get_policies_nfs.return_value = Mock(
            status_code=200, items=[mock_current]
        )
        mock_array.patch_policies_nfs.return_value = Mock(status_code=200)

        update_policy(mock_module, mock_array, "2.38", False)

        mock_array.patch_policies_nfs.assert_called()
        mock_module.exit_json.assert_called_once_with(changed=True)


class TestCreatePolicyPassword:
    """Test cases for create_policy with password policy type"""

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_create_password_policy_fails(self, mock_lv):
        """Test password policy creation fails with proper error"""
        mock_module = Mock()
        mock_module.params = {
            "name": "password_policy",
            "policy": "password",
            "enabled": True,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        create_policy(mock_module, mock_array, False)

        mock_module.fail_json.assert_called_once()
        assert "Password policy creation" in str(
            mock_module.fail_json.call_args[1]["msg"]
        )


class TestUpdatePolicySmbExtended:
    """Extended test cases for update_policy with SMB policy"""

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicySmbPatch")
    def test_update_smb_policy_enable_change(self, mock_smb_patch, mock_lv):
        """Test updating SMB policy enabled state"""
        mock_module = Mock()
        mock_module.params = {
            "name": "smb_policy",
            "policy": "smb",
            "enabled": False,
            "client": None,
            "access_based_enumeration": None,
            "continuous_availability": None,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_current = Mock()
        mock_current.enabled = True
        mock_current.access_based_enumeration_enabled = False
        mock_current.continuous_availability_enabled = False
        mock_array.get_policies_smb.return_value = Mock(
            status_code=200, items=[mock_current]
        )
        mock_array.patch_policies_smb.return_value = Mock(status_code=200)

        update_policy(mock_module, mock_array, "2.38", False)

        mock_array.patch_policies_smb.assert_called()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_update_smb_policy_no_change(self, mock_lv):
        """Test SMB policy with no changes needed"""
        mock_module = Mock()
        mock_module.params = {
            "name": "smb_policy",
            "policy": "smb",
            "enabled": True,
            "client": None,
            "access_based_enumeration": False,  # Match current state
            "continuous_availability": False,  # Match current state
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_current = Mock()
        mock_current.enabled = True
        mock_current.access_based_enumeration_enabled = False
        mock_current.continuous_availability_enabled = False
        mock_array.get_policies_smb.return_value = Mock(
            status_code=200, items=[mock_current]
        )

        update_policy(mock_module, mock_array, "2.38", False)

        mock_module.exit_json.assert_called_once_with(changed=False)


class TestUpdatePolicySnapshotExtended:
    """Extended test cases for update_policy with snapshot policy"""

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyPatch")
    def test_update_snapshot_policy_enable_change(self, mock_policy_patch, mock_lv):
        """Test updating snapshot policy enabled state"""
        mock_module = Mock()
        mock_module.params = {
            "name": "snap_policy",
            "policy": "snapshot",
            "enabled": False,
            "snap_client_name": None,
            "snap_every": None,
            "snap_keep_for": None,
            "snap_at": None,
            "directory": None,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_current = Mock()
        mock_current.enabled = True
        mock_array.get_policies_snapshot.return_value = Mock(
            status_code=200, items=[mock_current]
        )
        mock_array.patch_policies_snapshot.return_value = Mock(status_code=200)

        update_policy(mock_module, mock_array, "2.38", False)

        mock_array.patch_policies_snapshot.assert_called()
        mock_module.exit_json.assert_called_once_with(changed=True)


class TestUpdatePolicyQuotaExtended:
    """Extended test cases for update_policy with quota policy"""

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyPatch")
    def test_update_quota_policy_enable_change(self, mock_policy_patch, mock_lv):
        """Test updating quota policy enabled state"""
        mock_module = Mock()
        mock_module.params = {
            "name": "quota_policy",
            "policy": "quota",
            "enabled": False,
            "quota_limit": None,
            "directory": None,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_current = Mock()
        mock_current.enabled = True
        mock_array.get_policies_quota.return_value = Mock(
            status_code=200, items=[mock_current]
        )
        mock_array.patch_policies_quota.return_value = Mock(status_code=200)

        update_policy(mock_module, mock_array, "2.38", False)

        mock_array.patch_policies_quota.assert_called()
        mock_module.exit_json.assert_called_once_with(changed=True)


class TestCreatePolicyNfsWithClient:
    """Test cases for create_policy with NFS policy with client rules"""

    @patch("plugins.modules.purefa_policy.check_response")
    @patch("plugins.modules.purefa_policy.post_with_context")
    @patch("plugins.modules.purefa_policy.patch_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyrulenfsclientpostRules")
    @patch("plugins.modules.purefa_policy.PolicyRuleNfsClientPost")
    @patch("plugins.modules.purefa_policy.PolicyNfsPatch")
    @patch("plugins.modules.purefa_policy.PolicyPost")
    def test_create_nfs_policy_with_client_all_squash(
        self,
        mock_policy_post,
        mock_nfs_patch,
        mock_rule_post,
        mock_rules,
        mock_lv,
        mock_patch,
        mock_post,
        mock_check,
    ):
        """Test NFS policy creation with client and all_squash=True"""
        mock_module = Mock()
        mock_module.params = {
            "name": "nfs_policy",
            "policy": "nfs",
            "enabled": True,
            "client": "192.168.1.0/24",
            "nfs_access": "root-squash",
            "nfs_permission": "rw",
            "anongid": "65534",
            "anonuid": "65534",
            "user_mapping": True,
            "nfs_version": None,
            "security": None,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_post.return_value = Mock(status_code=200)
        mock_patch.return_value = Mock(status_code=200)

        create_policy(mock_module, mock_array, True)  # all_squash=True

        mock_post.assert_called()
        mock_rules.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.check_response")
    @patch("plugins.modules.purefa_policy.post_with_context")
    @patch("plugins.modules.purefa_policy.patch_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyrulenfsclientpostRules")
    @patch("plugins.modules.purefa_policy.PolicyRuleNfsClientPost")
    @patch("plugins.modules.purefa_policy.PolicyNfsPatch")
    @patch("plugins.modules.purefa_policy.PolicyPost")
    def test_create_nfs_policy_with_client_no_squash(
        self,
        mock_policy_post,
        mock_nfs_patch,
        mock_rule_post,
        mock_rules,
        mock_lv,
        mock_patch,
        mock_post,
        mock_check,
    ):
        """Test NFS policy creation with client and all_squash=False"""
        mock_module = Mock()
        mock_module.params = {
            "name": "nfs_policy",
            "policy": "nfs",
            "enabled": True,
            "client": "192.168.1.0/24",
            "nfs_access": "no-root-squash",
            "nfs_permission": "rw",
            "user_mapping": True,
            "nfs_version": None,
            "security": None,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_post.return_value = Mock(status_code=200)
        mock_patch.return_value = Mock(status_code=200)

        create_policy(mock_module, mock_array, False)  # all_squash=False

        mock_post.assert_called()
        mock_rules.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.check_response")
    @patch("plugins.modules.purefa_policy.post_with_context")
    @patch("plugins.modules.purefa_policy.patch_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyNfsPatch")
    @patch("plugins.modules.purefa_policy.PolicyPost")
    def test_create_nfs_policy_with_nfs_version(
        self,
        mock_policy_post,
        mock_nfs_patch,
        mock_lv,
        mock_patch,
        mock_post,
        mock_check,
    ):
        """Test NFS policy creation with nfs_version specified"""
        mock_module = Mock()
        mock_module.params = {
            "name": "nfs_policy",
            "policy": "nfs",
            "enabled": True,
            "client": None,
            "user_mapping": True,
            "nfs_version": ["nfsv3", "nfsv4"],
            "security": None,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_post.return_value = Mock(status_code=200)
        mock_patch.return_value = Mock(status_code=200)

        create_policy(mock_module, mock_array, False)

        mock_post.assert_called()
        mock_patch.assert_called()
        mock_module.exit_json.assert_called_once_with(changed=True)


class TestCreatePolicySmbWithClient:
    """Test cases for create_policy with SMB policy with client rules"""

    @patch("plugins.modules.purefa_policy.check_response")
    @patch("plugins.modules.purefa_policy.post_with_context")
    @patch("plugins.modules.purefa_policy.patch_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyrulesmbclientpostRules")
    @patch("plugins.modules.purefa_policy.PolicyRuleSmbClientPost")
    @patch("plugins.modules.purefa_policy.PolicySmbPatch")
    @patch("plugins.modules.purefa_policy.PolicyPost")
    def test_create_smb_policy_with_client(
        self,
        mock_policy_post,
        mock_smb_patch,
        mock_rule_post,
        mock_rules,
        mock_lv,
        mock_patch,
        mock_post,
        mock_check,
    ):
        """Test SMB policy creation with client"""
        mock_module = Mock()
        mock_module.params = {
            "name": "smb_policy",
            "policy": "smb",
            "enabled": True,
            "client": "192.168.1.0/24",
            "smb_anon_allowed": False,
            "smb_encrypt": True,
            "access_based_enumeration": False,
            "continuous_availability": False,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_post.return_value = Mock(status_code=200)
        mock_patch.return_value = Mock(status_code=200)

        create_policy(mock_module, mock_array, False)

        mock_post.assert_called()
        mock_rules.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.post_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyPost")
    def test_create_smb_policy_failure(
        self,
        mock_policy_post,
        mock_lv,
        mock_post,
    ):
        """Test SMB policy creation failure"""
        mock_module = Mock()
        mock_module.params = {
            "name": "smb_policy",
            "policy": "smb",
            "enabled": True,
            "client": None,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_error = Mock()
        mock_error.message = "Policy creation failed"
        mock_post.return_value = Mock(status_code=400, errors=[mock_error])

        create_policy(mock_module, mock_array, False)

        mock_module.fail_json.assert_called_once()


class TestCreatePolicySnapshotWithRules:
    """Test cases for create_policy with snapshot policy rules"""

    @patch("plugins.modules.purefa_policy.check_response")
    @patch("plugins.modules.purefa_policy.post_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyPost")
    def test_create_snapshot_policy_no_rules(
        self,
        mock_policy_post,
        mock_lv,
        mock_post,
        mock_check,
    ):
        """Test snapshot policy creation without rules"""
        mock_module = Mock()
        mock_module.params = {
            "name": "snap_policy",
            "policy": "snapshot",
            "enabled": True,
            "snap_client_name": None,
            "directory": None,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_post.return_value = Mock(status_code=200)

        create_policy(mock_module, mock_array, False)

        mock_post.assert_called()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.post_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyPost")
    def test_create_snapshot_policy_failure(
        self,
        mock_policy_post,
        mock_lv,
        mock_post,
    ):
        """Test snapshot policy creation failure"""
        mock_module = Mock()
        mock_module.params = {
            "name": "snap_policy",
            "policy": "snapshot",
            "enabled": True,
            "snap_client_name": None,
            "directory": None,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_error = Mock()
        mock_error.message = "Policy creation failed"
        mock_post.return_value = Mock(status_code=400, errors=[mock_error])

        create_policy(mock_module, mock_array, False)

        mock_module.fail_json.assert_called_once()


class TestDeletePolicyWithDirectories:
    """Test cases for delete_policy with directory removal"""

    @patch("plugins.modules.purefa_policy.delete_with_context")
    @patch("plugins.modules.purefa_policy.get_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_delete_snapshot_policy_with_directories(
        self, mock_lv, mock_get, mock_delete
    ):
        """Test delete snapshot policy with directory removal"""
        mock_module = Mock()
        mock_module.params = {
            "name": "snap_policy",
            "policy": "snapshot",
            "directory": ["dir1", "dir2"],
            "snap_client_name": None,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        # Mock getting directories - member.name must return actual string
        mock_dir1 = Mock()
        mock_dir1.member.name = "dir1"
        mock_dir2 = Mock()
        mock_dir2.member.name = "dir2"
        mock_get.return_value = Mock(status_code=200, items=[mock_dir1, mock_dir2])
        mock_delete.return_value = Mock(status_code=200)

        delete_policy(mock_module, mock_array)

        mock_get.assert_called()
        mock_delete.assert_called()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.delete_with_context")
    @patch("plugins.modules.purefa_policy.get_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_delete_snapshot_policy_directory_removal_failure(
        self, mock_lv, mock_get, mock_delete
    ):
        """Test delete snapshot policy with directory removal failure"""
        mock_module = Mock()
        mock_module.params = {
            "name": "snap_policy",
            "policy": "snapshot",
            "directory": ["dir1"],
            "snap_client_name": None,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        # Mock getting directories - member.name must return actual string
        mock_dir1 = Mock()
        mock_dir1.member.name = "dir1"
        mock_get.return_value = Mock(status_code=200, items=[mock_dir1])
        mock_error = Mock()
        mock_error.message = "Failed to remove directory"
        mock_delete.return_value = Mock(status_code=400, errors=[mock_error])

        delete_policy(mock_module, mock_array)

        mock_module.fail_json.assert_called_once()


class TestCreatePolicyQuotaExtended:
    """Extended test cases for quota policy creation"""

    @patch("plugins.modules.purefa_policy.check_response")
    @patch("plugins.modules.purefa_policy.post_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyPost")
    def test_create_quota_policy_basic(
        self, mock_policy_post, mock_lv, mock_post, mock_check
    ):
        """Test quota policy creation basic (no rules)"""
        mock_module = Mock()
        mock_module.params = {
            "name": "quota_policy",
            "policy": "quota",
            "enabled": True,
            "quota_limit": None,
            "directory": None,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_post.return_value = Mock(status_code=200)

        create_policy(mock_module, mock_array, False)

        mock_post.assert_called()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.post_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyPost")
    def test_create_quota_policy_failure(self, mock_policy_post, mock_lv, mock_post):
        """Test quota policy creation failure"""
        mock_module = Mock()
        mock_module.params = {
            "name": "quota_policy",
            "policy": "quota",
            "enabled": True,
            "quota_limit": None,
            "directory": None,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_error = Mock()
        mock_error.message = "Policy creation failed"
        mock_post.return_value = Mock(status_code=400, errors=[mock_error])

        create_policy(mock_module, mock_array, False)

        mock_module.fail_json.assert_called_once()


class TestCreatePolicyAutodirExtended:
    """Extended test cases for autodir policy creation"""

    @patch("plugins.modules.purefa_policy.check_response")
    @patch("plugins.modules.purefa_policy.post_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyPost")
    def test_create_autodir_policy_basic(
        self, mock_policy_post, mock_lv, mock_post, mock_check
    ):
        """Test basic autodir policy creation"""
        mock_module = Mock()
        mock_module.params = {
            "name": "autodir_policy",
            "policy": "autodir",
            "enabled": True,
            "directory": None,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_post.return_value = Mock(status_code=200)

        create_policy(mock_module, mock_array, False)

        mock_post.assert_called()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.post_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyPost")
    def test_create_autodir_policy_failure(self, mock_policy_post, mock_lv, mock_post):
        """Test autodir policy creation failure"""
        mock_module = Mock()
        mock_module.params = {
            "name": "autodir_policy",
            "policy": "autodir",
            "enabled": True,
            "directory": None,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_error = Mock()
        mock_error.message = "Policy creation failed"
        mock_post.return_value = Mock(status_code=400, errors=[mock_error])

        create_policy(mock_module, mock_array, False)

        mock_module.fail_json.assert_called_once()


class TestUpdatePolicyNfsExtended:
    """Test cases for update_policy with NFS policy - extended"""

    @patch("plugins.modules.purefa_policy.check_response")
    @patch("plugins.modules.purefa_policy.post_with_context")
    @patch("plugins.modules.purefa_policy.get_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_update_nfs_policy_add_client_rule(
        self, mock_lv, mock_get, mock_post, mock_check
    ):
        """Test update NFS policy adding a new client rule"""
        mock_module = Mock()
        mock_module.params = {
            "name": "nfs_policy",
            "policy": "nfs",
            "enabled": True,
            "client": "192.168.1.0/24",
            "all_squash": False,
            "nfs_permission": "rw",
            "nfs_access": "root-squash",
            "nfs_version": None,
            "security": None,
            "anongid": None,
            "anonuid": None,
            "directory": None,
            "user_mapping": False,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        # Mock policy item returned by first get call
        mock_policy = Mock()
        mock_policy.enabled = True
        mock_policy.user_mapping_enabled = False
        mock_policy.nfs_version = []

        # Return policy item first, then empty rules
        mock_get.side_effect = [
            Mock(status_code=200, items=[mock_policy]),  # get_policies_nfs
            Mock(status_code=200, items=[mock_policy]),  # get_policies_nfs for user_map
            Mock(status_code=200, items=[]),  # get_directories_policies_nfs
            Mock(status_code=200, items=[]),  # get_policies_nfs_client_rules
        ]
        mock_post.return_value = Mock(status_code=200)

        update_policy(mock_module, mock_array, "2.38", False)

        mock_post.assert_called()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.get_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_update_nfs_policy_no_changes(self, mock_lv, mock_get):
        """Test update NFS policy with no changes needed"""
        mock_module = Mock()
        mock_module.params = {
            "name": "nfs_policy",
            "policy": "nfs",
            "enabled": True,
            "client": None,
            "all_squash": False,
            "directory": None,
            "nfs_version": None,
            "user_mapping": False,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        # Mock policy item
        mock_policy = Mock()
        mock_policy.enabled = True
        mock_policy.user_mapping_enabled = False
        mock_policy.nfs_version = []

        mock_get.side_effect = [
            Mock(status_code=200, items=[mock_policy]),  # get_policies_nfs
            Mock(status_code=200, items=[mock_policy]),  # get_policies_nfs for user_map
            Mock(status_code=200, items=[]),  # get_directories_policies_nfs
        ]

        update_policy(mock_module, mock_array, "2.38", False)

        mock_module.exit_json.assert_called_once_with(changed=False)


class TestUpdatePolicySmb:
    """Test cases for update_policy with SMB policy"""

    @patch("plugins.modules.purefa_policy.check_response")
    @patch("plugins.modules.purefa_policy.post_with_context")
    @patch("plugins.modules.purefa_policy.patch_with_context")
    @patch("plugins.modules.purefa_policy.get_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicySmbPatch")
    def test_update_smb_policy_add_client(
        self, mock_smb_patch, mock_lv, mock_get, mock_patch, mock_post, mock_check
    ):
        """Test update SMB policy adding a client"""
        mock_module = Mock()
        mock_module.params = {
            "name": "smb_policy",
            "policy": "smb",
            "enabled": True,
            "client": "192.168.1.0/24",
            "smb_anon_allowed": False,
            "smb_encrypt": True,
            "access_based_enumeration": True,
            "continuous_availability": False,
            "directory": None,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        # Mock SMB policy item
        mock_policy = Mock()
        mock_policy.enabled = True
        mock_policy.access_based_enumeration_enabled = False
        mock_policy.continuous_availability_enabled = False

        mock_get.side_effect = [
            Mock(status_code=200, items=[mock_policy]),  # get_policies_smb
            Mock(status_code=200, items=[]),  # get_directories_policies_smb
            Mock(status_code=200, items=[]),  # get_policies_smb_client_rules
        ]
        mock_patch.return_value = Mock(status_code=200)
        mock_post.return_value = Mock(status_code=200)

        update_policy(mock_module, mock_array, "2.38", False)

        mock_patch.assert_called()
        mock_module.exit_json.assert_called_once_with(changed=True)


class TestUpdatePolicySnapshot:
    """Test cases for update_policy with snapshot policy"""

    @patch("plugins.modules.purefa_policy.get_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_update_snapshot_policy_no_client_name(self, mock_lv, mock_get):
        """Test update snapshot policy without client name"""
        mock_module = Mock()
        mock_module.params = {
            "name": "snap_policy",
            "policy": "snapshot",
            "enabled": True,
            "snap_client_name": None,
            "directory": None,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        # Mock snapshot policy item
        mock_policy = Mock()
        mock_policy.enabled = True

        mock_get.return_value = Mock(status_code=200, items=[mock_policy])

        update_policy(mock_module, mock_array, "2.38", False)

        mock_module.exit_json.assert_called_once_with(changed=False)

    @patch("plugins.modules.purefa_policy.get_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_update_snapshot_policy_retention_less_than_interval(
        self, mock_lv, mock_get
    ):
        """Test update snapshot policy with retention less than interval fails"""
        mock_module = Mock()
        mock_module.params = {
            "name": "snap_policy",
            "policy": "snapshot",
            "enabled": True,
            "snap_client_name": "client1",
            "snap_every": 120,
            "snap_keep_for": 60,
            "snap_at": None,
            "snap_suffix": None,
            "directory": None,
            "context": "",
        }
        mock_module.check_mode = False
        # Make fail_json raise an exception to stop execution
        mock_module.fail_json.side_effect = SystemExit(1)
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        # Mock snapshot policy item
        mock_policy = Mock()
        mock_policy.enabled = True

        mock_get.return_value = Mock(status_code=200, items=[mock_policy])

        with pytest.raises(SystemExit):
            update_policy(mock_module, mock_array, "2.38", False)

        mock_module.fail_json.assert_called_once()


class TestUpdatePolicyQuota:
    """Test cases for update_policy with quota policy"""

    @patch("plugins.modules.purefa_policy.get_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_update_quota_policy_no_changes(self, mock_lv, mock_get):
        """Test update quota policy with no changes needed"""
        mock_module = Mock()
        mock_module.params = {
            "name": "quota_policy",
            "policy": "quota",
            "enabled": True,
            "quota_limit": None,
            "directory": None,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        # Mock quota policy item
        mock_policy = Mock()
        mock_policy.enabled = True

        mock_get.return_value = Mock(status_code=200, items=[mock_policy])

        update_policy(mock_module, mock_array, "2.38", False)

        mock_module.exit_json.assert_called_once_with(changed=False)


class TestUpdatePolicyAutodir:
    """Test cases for update_policy with autodir policy"""

    @patch("plugins.modules.purefa_policy.get_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_update_autodir_policy_no_changes(self, mock_lv, mock_get):
        """Test update autodir policy with no changes needed"""
        mock_module = Mock()
        mock_module.params = {
            "name": "autodir_policy",
            "policy": "autodir",
            "enabled": True,
            "directory": None,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        # Mock autodir policy item
        mock_policy = Mock()
        mock_policy.enabled = True

        mock_get.return_value = Mock(status_code=200, items=[mock_policy])

        update_policy(mock_module, mock_array, "2.38", False)

        mock_module.exit_json.assert_called_once_with(changed=False)


class TestUpdatePolicyPassword:
    """Test cases for update_policy with password policy"""

    @patch("plugins.modules.purefa_policy.check_response")
    @patch("plugins.modules.purefa_policy.patch_with_context")
    @patch("plugins.modules.purefa_policy.get_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyPassword")
    def test_update_password_policy_change_enabled(
        self, mock_pwd, mock_lv, mock_get, mock_patch, mock_check
    ):
        """Test update password policy changing enabled state"""
        mock_module = Mock()
        mock_module.params = {
            "name": "password_policy",
            "policy": "password",
            "enabled": False,  # changing to disabled
            "enforce_dictionary_check": False,
            "enforce_username_check": False,
            "min_character_groups": 1,
            "min_characters_per_group": 1,
            "min_password_length": 8,
            "min_password_age": 0,
            "max_password_age": 0,
            "max_login_attempts": 5,
            "lockout_duration": 600,
            "password_history": 0,
            "directory": None,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        # Mock password policy item - attributes must match what the code expects
        mock_policy = Mock()
        mock_policy.enabled = True  # currently enabled
        mock_policy.enforce_dictionary_check = False
        mock_policy.enforce_username_check = False
        mock_policy.min_character_groups = 1
        mock_policy.min_characters_per_group = 1
        mock_policy.min_password_length = 8
        mock_policy.min_password_age = 0
        mock_policy.max_password_age = 0
        mock_policy.max_login_attempts = 5
        mock_policy.lockout_duration = 600
        mock_policy.password_history = 0

        mock_get.return_value = Mock(status_code=200, items=[mock_policy])
        mock_patch.return_value = Mock(status_code=200)

        update_policy(mock_module, mock_array, "2.38", False)

        mock_patch.assert_called()
        mock_module.exit_json.assert_called_once_with(changed=True)


class TestUpdateNfsPolicyWithClientRules:
    """Test cases for update_policy with NFS policy client rules"""

    @patch("plugins.modules.purefa_policy.check_response")
    @patch("plugins.modules.purefa_policy.post_with_context")
    @patch("plugins.modules.purefa_policy.get_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_update_nfs_policy_add_new_client_rule_all_squash(
        self, mock_lv, mock_get, mock_post, mock_check
    ):
        """Test update NFS policy adding a new client rule with all_squash=True"""
        mock_module = Mock()
        mock_module.params = {
            "name": "nfs_policy",
            "policy": "nfs",
            "enabled": True,
            "client": "192.168.1.0/24",
            "all_squash": True,
            "nfs_permission": "rw",
            "nfs_access": "all-squash",
            "nfs_version": None,
            "security": None,
            "anongid": "65534",
            "anonuid": "65534",
            "directory": None,
            "user_mapping": False,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        # Mock policy item
        mock_policy = Mock()
        mock_policy.enabled = True
        mock_policy.user_mapping_enabled = False
        mock_policy.nfs_version = []

        # Return policy item first, then empty rules (no existing rule for this client)
        mock_get.side_effect = [
            Mock(status_code=200, items=[mock_policy]),  # get_policies_nfs
            Mock(status_code=200, items=[mock_policy]),  # get_policies_nfs for user_map
            Mock(status_code=200, items=[]),  # get_directories_policies_nfs
            Mock(status_code=200, items=[]),  # get_policies_nfs_client_rules
        ]
        mock_post.return_value = Mock(status_code=200)

        update_policy(mock_module, mock_array, "2.38", True)

        mock_post.assert_called()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.check_response")
    @patch("plugins.modules.purefa_policy.post_with_context")
    @patch("plugins.modules.purefa_policy.get_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_update_nfs_policy_add_new_client_rule_with_security(
        self, mock_lv, mock_get, mock_post, mock_check
    ):
        """Test update NFS policy adding a new client rule with security options"""
        mock_module = Mock()
        mock_module.params = {
            "name": "nfs_policy",
            "policy": "nfs",
            "enabled": True,
            "client": "10.0.0.0/8",
            "all_squash": False,
            "nfs_permission": "ro",
            "nfs_access": "root-squash",
            "nfs_version": ["nfsv4"],
            "security": ["krb5", "krb5i"],
            "anongid": "65534",
            "anonuid": "65534",
            "directory": None,
            "user_mapping": False,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        # Mock policy item
        mock_policy = Mock()
        mock_policy.enabled = True
        mock_policy.user_mapping_enabled = False
        mock_policy.nfs_version = ["nfsv4"]

        # Return policy item first, then empty rules (no existing rule for this client)
        mock_get.side_effect = [
            Mock(status_code=200, items=[mock_policy]),  # get_policies_nfs
            Mock(status_code=200, items=[mock_policy]),  # get_policies_nfs for user_map
            Mock(status_code=200, items=[]),  # get_directories_policies_nfs
            Mock(status_code=200, items=[]),  # get_policies_nfs_client_rules
        ]
        mock_post.return_value = Mock(status_code=200)

        update_policy(mock_module, mock_array, "2.38", False)

        mock_post.assert_called()
        mock_module.exit_json.assert_called_once_with(changed=True)


class TestCreatePolicyExtendedCases:
    """Extended test cases for create_policy function"""

    @patch("plugins.modules.purefa_policy.check_response")
    @patch("plugins.modules.purefa_policy.post_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyPost")
    def test_create_quota_policy_with_limit(
        self, mock_policy_post, mock_lv, mock_post, mock_check
    ):
        """Test creating quota policy with quota limit"""
        mock_module = Mock()
        mock_module.params = {
            "name": "quota_policy",
            "policy": "quota",
            "enabled": True,
            "quota_limit": "1G",
            "quota_enforced": True,
            "ignore_usage": False,
            "quota_notifications": [],
            "directory": None,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_post.return_value = Mock(status_code=200)

        from plugins.modules.purefa_policy import create_policy

        create_policy(mock_module, mock_array, False)

        mock_post.assert_called()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.check_response")
    @patch("plugins.modules.purefa_policy.post_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyPost")
    def test_create_autodir_policy_with_directory(
        self, mock_policy_post, mock_lv, mock_post, mock_check
    ):
        """Test creating autodir policy with directories"""
        mock_module = Mock()
        mock_module.params = {
            "name": "autodir_policy",
            "policy": "autodir",
            "enabled": True,
            "directory": ["dir1", "dir2"],
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_post.return_value = Mock(status_code=200)

        from plugins.modules.purefa_policy import create_policy

        create_policy(mock_module, mock_array, False)

        mock_post.assert_called()
        mock_module.exit_json.assert_called_once_with(changed=True)


class TestUpdateSnapshotPolicyWithRules:
    """Test cases for update_policy with snapshot policy rules"""

    @patch("plugins.modules.purefa_policy.check_response")
    @patch("plugins.modules.purefa_policy.post_with_context")
    @patch("plugins.modules.purefa_policy.get_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_update_snapshot_policy_add_rule(
        self, mock_lv, mock_get, mock_post, mock_check
    ):
        """Test update snapshot policy adding a new rule"""
        mock_module = Mock()
        mock_module.params = {
            "name": "snap_policy",
            "policy": "snapshot",
            "enabled": True,
            "snap_at": None,
            "snap_every": 60,
            "snap_keep_for": 120,
            "snap_client_name": "client1",
            "snap_suffix": None,
            "directory": None,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        # Mock policy item returned by get calls
        mock_policy = Mock()
        mock_policy.enabled = True

        # Return policy item first, then empty rules (no existing rule matches)
        mock_get.side_effect = [
            Mock(status_code=200, items=[mock_policy]),  # get_policies_snapshot
            Mock(status_code=200, items=[]),  # get_directories_policies_snapshot
            Mock(status_code=200, items=[]),  # get_policies_snapshot_rules
        ]
        mock_post.return_value = Mock(status_code=200)

        from plugins.modules.purefa_policy import update_policy

        update_policy(mock_module, mock_array, "2.38", False)

        mock_post.assert_called()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.check_response")
    @patch("plugins.modules.purefa_policy.post_with_context")
    @patch("plugins.modules.purefa_policy.get_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_update_snapshot_policy_with_snap_at(
        self, mock_lv, mock_get, mock_post, mock_check
    ):
        """Test update snapshot policy with snap_at parameter"""
        mock_module = Mock()
        mock_module.params = {
            "name": "snap_policy",
            "policy": "snapshot",
            "enabled": True,
            "snap_at": "02:00",
            "snap_every": 1440,  # Must be multiple of 1440 for snap_at
            "snap_keep_for": 2880,
            "snap_client_name": "daily_client",
            "snap_suffix": None,
            "directory": None,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        mock_policy = Mock()
        mock_policy.enabled = True

        # Mock existing rule that doesn't match
        mock_rule = Mock()
        mock_rule.client_name = "other_client"
        mock_rule.every = 60000
        mock_rule.keep_for = 120000

        mock_get.side_effect = [
            Mock(status_code=200, items=[mock_policy]),  # get_policies_snapshot
            Mock(status_code=200, items=[]),  # get_directories_policies_snapshot
            Mock(status_code=200, items=[mock_rule]),  # get_policies_snapshot_rules
        ]
        mock_post.return_value = Mock(status_code=200)

        from plugins.modules.purefa_policy import update_policy

        update_policy(mock_module, mock_array, "2.38", False)

        mock_post.assert_called()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.get_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_update_snapshot_policy_retention_less_than_interval_fails(
        self, mock_lv, mock_get
    ):
        """Test update snapshot policy fails when retention < interval"""
        mock_module = Mock()
        mock_module.fail_json.side_effect = SystemExit(1)
        mock_module.params = {
            "name": "snap_policy",
            "policy": "snapshot",
            "enabled": True,
            "snap_at": None,
            "snap_every": 120,  # 120 minutes
            "snap_keep_for": 60,  # 60 minutes (less than snap_every)
            "snap_client_name": "client1",
            "snap_suffix": None,
            "directory": None,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        mock_policy = Mock()
        mock_policy.enabled = True

        # Mock existing rule that doesn't match
        mock_rule = Mock()
        mock_rule.client_name = "other_client"
        mock_rule.every = 60000
        mock_rule.keep_for = 120000

        mock_get.side_effect = [
            Mock(status_code=200, items=[mock_policy]),  # get_policies_snapshot
            Mock(status_code=200, items=[]),  # get_directories_policies_snapshot
            Mock(status_code=200, items=[mock_rule]),  # get_policies_snapshot_rules
        ]

        from plugins.modules.purefa_policy import update_policy

        with pytest.raises(SystemExit):
            update_policy(mock_module, mock_array, "2.38", False)

        mock_module.fail_json.assert_called_once()


class TestUpdateQuotaPolicyWithRules:
    """Test cases for update_policy with quota policy rules"""

    @patch("plugins.modules.purefa_policy.check_response")
    @patch("plugins.modules.purefa_policy.patch_with_context")
    @patch("plugins.modules.purefa_policy.get_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_update_quota_policy_change_limit(
        self, mock_lv, mock_get, mock_patch, mock_check
    ):
        """Test update quota policy changing quota limit"""
        mock_module = Mock()
        mock_module.params = {
            "name": "quota_policy",
            "policy": "quota",
            "enabled": True,
            "quota_limit": "100G",
            "quota_enforced": True,
            "quota_notifications": [],
            "directory": None,
            "ignore_usage": False,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        mock_policy = Mock()
        mock_policy.enabled = True
        mock_policy.quota_limit = 50 * 1024 * 1024 * 1024  # 50GB
        mock_policy.is_enforced = True
        mock_policy.notification = "none"

        mock_get.side_effect = [
            Mock(status_code=200, items=[mock_policy]),  # get_policies_quota
            Mock(status_code=200, items=[]),  # get_directories_policies_quota
        ]
        mock_patch.return_value = Mock(status_code=200)

        from plugins.modules.purefa_policy import update_policy

        update_policy(mock_module, mock_array, "2.38", False)

        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.get_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_update_quota_policy_no_change(self, mock_lv, mock_get):
        """Test update quota policy with no changes needed"""
        mock_module = Mock()
        mock_module.params = {
            "name": "quota_policy",
            "policy": "quota",
            "enabled": True,
            "quota_limit": None,
            "quota_enforced": True,
            "quota_notifications": [],
            "directory": None,
            "ignore_usage": False,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        mock_policy = Mock()
        mock_policy.enabled = True
        mock_policy.quota_limit = 100 * 1024 * 1024 * 1024
        mock_policy.is_enforced = True
        mock_policy.notification = "none"

        mock_get.side_effect = [
            Mock(status_code=200, items=[mock_policy]),  # get_policies_quota
            Mock(status_code=200, items=[]),  # get_directories_policies_quota
        ]

        from plugins.modules.purefa_policy import update_policy

        update_policy(mock_module, mock_array, "2.38", False)

        mock_module.exit_json.assert_called_once_with(changed=False)


class TestUpdateAutodirPolicyWithDirectories:
    """Test cases for update_policy with autodir policy directories"""

    @patch("plugins.modules.purefa_policy.check_response")
    @patch("plugins.modules.purefa_policy.post_with_context")
    @patch("plugins.modules.purefa_policy.get_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_update_autodir_policy_add_directory(
        self, mock_lv, mock_get, mock_post, mock_check
    ):
        """Test update autodir policy adding a directory"""
        mock_module = Mock()
        mock_module.params = {
            "name": "autodir_policy",
            "policy": "autodir",
            "enabled": True,
            "directory": ["new_dir"],
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        mock_policy = Mock()
        mock_policy.enabled = True

        mock_get.side_effect = [
            Mock(status_code=200, items=[mock_policy]),  # get_policies_autodir
            Mock(status_code=200, items=[]),  # get_directories_policies_autodir
        ]
        mock_post.return_value = Mock(status_code=200)

        from plugins.modules.purefa_policy import update_policy

        update_policy(mock_module, mock_array, "2.38", False)

        mock_post.assert_called()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.get_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_update_autodir_policy_no_change(self, mock_lv, mock_get):
        """Test update autodir policy with no changes needed"""
        mock_module = Mock()
        mock_module.params = {
            "name": "autodir_policy",
            "policy": "autodir",
            "enabled": True,
            "directory": None,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        mock_policy = Mock()
        mock_policy.enabled = True

        mock_get.side_effect = [
            Mock(status_code=200, items=[mock_policy]),  # get_policies_autodir
            Mock(status_code=200, items=[]),  # get_directories_policies_autodir
        ]

        from plugins.modules.purefa_policy import update_policy

        update_policy(mock_module, mock_array, "2.38", False)

        mock_module.exit_json.assert_called_once_with(changed=False)


class TestCreateNfsPolicyWithClient:
    """Tests for create_policy NFS with client rules"""

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyPost")
    @patch("plugins.modules.purefa_policy.PolicyNfsPatch")
    @patch("plugins.modules.purefa_policy.PolicyrulenfsclientpostRules")
    @patch("plugins.modules.purefa_policy.PolicyRuleNfsClientPost")
    def test_create_nfs_policy_with_client(
        self, mock_rule_post, mock_rules, mock_nfs_patch, mock_post, mock_lv
    ):
        """Test create NFS policy with client rule"""
        from plugins.modules.purefa_policy import create_policy

        mock_module = Mock()
        mock_module.params = {
            "name": "nfs_policy1",
            "policy": "nfs",
            "enabled": True,
            "context": "",
            "client": "192.168.1.0/24",
            "user_mapping": True,
            "nfs_version": None,
            "security": None,
            "nfs_access": "root-squash",
            "nfs_permission": "rw",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_array.post_policies_nfs.return_value = Mock(status_code=200)
        mock_array.patch_policies_nfs.return_value = Mock(status_code=200)
        mock_array.post_policies_nfs_client_rules.return_value = Mock(status_code=200)

        create_policy(mock_module, mock_array, False)

        mock_array.post_policies_nfs.assert_called_once()
        mock_array.post_policies_nfs_client_rules.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyPost")
    @patch("plugins.modules.purefa_policy.PolicyNfsPatch")
    @patch("plugins.modules.purefa_policy.PolicyrulenfsclientpostRules")
    @patch("plugins.modules.purefa_policy.PolicyRuleNfsClientPost")
    def test_create_nfs_policy_with_nfs_version(
        self, mock_rule_post, mock_rules, mock_nfs_patch, mock_post, mock_lv
    ):
        """Test create NFS policy with nfs_version"""
        from plugins.modules.purefa_policy import create_policy

        mock_module = Mock()
        mock_module.params = {
            "name": "nfs_policy1",
            "policy": "nfs",
            "enabled": True,
            "context": "",
            "client": "192.168.1.0/24",
            "user_mapping": True,
            "nfs_version": ["nfsv3", "nfsv4"],
            "security": None,
            "nfs_access": "root-squash",
            "nfs_permission": "rw",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_array.post_policies_nfs.return_value = Mock(status_code=200)
        mock_array.patch_policies_nfs.return_value = Mock(status_code=200)
        mock_array.post_policies_nfs_client_rules.return_value = Mock(status_code=200)

        create_policy(mock_module, mock_array, False)

        mock_array.post_policies_nfs.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyPost")
    @patch("plugins.modules.purefa_policy.PolicyNfsPatch")
    def test_create_nfs_policy_with_security(self, mock_nfs_patch, mock_post, mock_lv):
        """Test create NFS policy with security"""
        from plugins.modules.purefa_policy import create_policy

        mock_module = Mock()
        mock_module.params = {
            "name": "nfs_policy1",
            "policy": "nfs",
            "enabled": True,
            "context": "",
            "client": None,
            "user_mapping": True,
            "nfs_version": None,
            "security": ["sys", "krb5"],
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_array.post_policies_nfs.return_value = Mock(status_code=200)
        mock_array.patch_policies_nfs.return_value = Mock(status_code=200)

        create_policy(mock_module, mock_array, False)

        mock_array.post_policies_nfs.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)


class TestCreateSmbPolicyWithClient:
    """Tests for create_policy SMB with client rules"""

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyPost")
    @patch("plugins.modules.purefa_policy.PolicySmbPatch")
    @patch("plugins.modules.purefa_policy.PolicyrulesmbclientpostRules")
    @patch("plugins.modules.purefa_policy.PolicyRuleSmbClientPost")
    def test_create_smb_policy_with_client(
        self, mock_rule_post, mock_rules, mock_smb_patch, mock_post, mock_lv
    ):
        """Test create SMB policy with client rule"""
        from plugins.modules.purefa_policy import create_policy

        mock_module = Mock()
        mock_module.params = {
            "name": "smb_policy1",
            "policy": "smb",
            "enabled": True,
            "context": "",
            "client": "client1",
            "smb_anon_allowed": False,
            "smb_encrypt": True,
            "access_based_enumeration": True,
            "continuous_availability": False,
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.43"
        mock_array.post_policies_smb.return_value = Mock(status_code=200)
        mock_array.patch_policies_smb.return_value = Mock(status_code=200)
        mock_array.post_policies_smb_client_rules.return_value = Mock(status_code=200)

        create_policy(mock_module, mock_array, False)

        mock_array.post_policies_smb.assert_called_once()
        mock_array.post_policies_smb_client_rules.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyPost")
    @patch("plugins.modules.purefa_policy.PolicySmbPatch")
    def test_create_smb_policy_with_ca(self, mock_smb_patch, mock_post, mock_lv):
        """Test create SMB policy with continuous availability"""
        from plugins.modules.purefa_policy import create_policy

        mock_module = Mock()
        mock_module.params = {
            "name": "smb_policy1",
            "policy": "smb",
            "enabled": True,
            "context": "",
            "client": None,
            "smb_anon_allowed": False,
            "smb_encrypt": False,
            "access_based_enumeration": True,
            "continuous_availability": True,
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.43"
        mock_array.post_policies_smb.return_value = Mock(status_code=200)
        mock_array.patch_policies_smb.return_value = Mock(status_code=200)

        create_policy(mock_module, mock_array, False)

        mock_array.post_policies_smb.assert_called_once()
        mock_array.patch_policies_smb.assert_called()
        mock_module.exit_json.assert_called_once_with(changed=True)


class TestCreateSnapshotPolicyWithRules:
    """Tests for create_policy snapshot with rules"""

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyPost")
    @patch("plugins.modules.purefa_policy.PolicyrulesnapshotpostRules")
    @patch("plugins.modules.purefa_policy.PolicyRuleSnapshotPost")
    @patch("plugins.modules.purefa_policy.convert_to_millisecs")
    def test_create_snapshot_policy_with_snap_at(
        self, mock_convert, mock_rule_post, mock_rules, mock_post, mock_lv
    ):
        """Test create snapshot policy with snap_at"""
        from plugins.modules.purefa_policy import create_policy

        mock_convert.return_value = 28800000  # 8:00 AM

        mock_module = Mock()
        mock_module.params = {
            "name": "snap_policy1",
            "policy": "snapshot",
            "enabled": True,
            "context": "",
            "snap_client_name": "snap_client",
            "snap_at": "08:00",
            "snap_every": 1440,
            "snap_keep_for": 2880,
            "snap_suffix": ".snap",
            "directory": None,
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_array.post_policies_snapshot.return_value = Mock(status_code=200)
        mock_array.post_policies_snapshot_rules.return_value = Mock(status_code=200)

        create_policy(mock_module, mock_array, False)

        mock_array.post_policies_snapshot.assert_called_once()
        mock_array.post_policies_snapshot_rules.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyPost")
    @patch("plugins.modules.purefa_policy.PolicyrulesnapshotpostRules")
    @patch("plugins.modules.purefa_policy.PolicyRuleSnapshotPost")
    def test_create_snapshot_policy_without_snap_at(
        self, mock_rule_post, mock_rules, mock_post, mock_lv
    ):
        """Test create snapshot policy without snap_at"""
        from plugins.modules.purefa_policy import create_policy

        mock_module = Mock()
        mock_module.params = {
            "name": "snap_policy1",
            "policy": "snapshot",
            "enabled": True,
            "context": "",
            "snap_client_name": "snap_client",
            "snap_at": None,
            "snap_every": 60,
            "snap_keep_for": 120,
            "snap_suffix": ".snap",
            "directory": None,
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_array.post_policies_snapshot.return_value = Mock(status_code=200)
        mock_array.post_policies_snapshot_rules.return_value = Mock(status_code=200)

        create_policy(mock_module, mock_array, False)

        mock_array.post_policies_snapshot.assert_called_once()
        mock_array.post_policies_snapshot_rules.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyPost")
    @patch("plugins.modules.purefa_policy.DirectoryPolicyPost")
    @patch("plugins.modules.purefa_policy.DirectorypolicypostPolicies")
    @patch("plugins.modules.purefa_policy.Reference")
    def test_create_snapshot_policy_with_directory(
        self, mock_ref, mock_dir_policies, mock_dir_post, mock_post, mock_lv
    ):
        """Test create snapshot policy with directory"""
        from plugins.modules.purefa_policy import create_policy

        mock_module = Mock()
        mock_module.params = {
            "name": "snap_policy1",
            "policy": "snapshot",
            "enabled": True,
            "context": "",
            "snap_client_name": None,
            "snap_at": None,
            "snap_every": 60,
            "snap_keep_for": 120,
            "snap_suffix": ".snap",
            "directory": ["/dir1", "/dir2"],
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_array.post_policies_snapshot.return_value = Mock(status_code=200)
        mock_array.post_directories_policies_snapshot.return_value = Mock(
            status_code=200
        )

        create_policy(mock_module, mock_array, False)

        mock_array.post_policies_snapshot.assert_called_once()
        mock_array.post_directories_policies_snapshot.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)


class TestCreateQuotaPolicyWithDirectory:
    """Tests for create_policy quota with directory"""

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyPost")
    @patch("plugins.modules.purefa_policy.PolicyrulequotapostRules")
    @patch("plugins.modules.purefa_policy.PolicyRuleQuotaPost")
    @patch("plugins.modules.purefa_policy.PolicyMemberPost")
    @patch("plugins.modules.purefa_policy.PolicymemberpostMembers")
    @patch("plugins.modules.purefa_policy.ReferenceWithType")
    @patch("plugins.modules.purefa_policy.human_to_bytes")
    def test_create_quota_policy_with_directory(
        self,
        mock_human,
        mock_ref,
        mock_members,
        mock_member_post,
        mock_rule_post,
        mock_rules,
        mock_post,
        mock_lv,
    ):
        """Test create quota policy with directory members"""
        from plugins.modules.purefa_policy import create_policy

        mock_human.return_value = 1073741824  # 1GB

        mock_module = Mock()
        mock_module.params = {
            "name": "quota_policy1",
            "policy": "quota",
            "enabled": True,
            "context": "",
            "quota_limit": "1G",
            "quota_enforced": True,
            "quota_notifications": ["warning"],
            "ignore_usage": False,
            "directory": ["/dir1", "/dir2"],
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_array.post_policies_quota.return_value = Mock(status_code=200)
        mock_array.post_policies_quota_rules.return_value = Mock(status_code=200)
        mock_array.post_policies_quota_members.return_value = Mock(status_code=200)

        create_policy(mock_module, mock_array, False)

        mock_array.post_policies_quota.assert_called_once()
        mock_array.post_policies_quota_members.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyPost")
    @patch("plugins.modules.purefa_policy.PolicyrulequotapostRules")
    @patch("plugins.modules.purefa_policy.PolicyRuleQuotaPost")
    @patch("plugins.modules.purefa_policy.human_to_bytes")
    def test_create_quota_policy_with_limit(
        self, mock_human, mock_rule_post, mock_rules, mock_post, mock_lv
    ):
        """Test create quota policy with quota_limit"""
        from plugins.modules.purefa_policy import create_policy

        mock_human.return_value = 1073741824  # 1GB

        mock_module = Mock()
        mock_module.params = {
            "name": "quota_policy1",
            "policy": "quota",
            "enabled": True,
            "context": "",
            "quota_limit": "1G",
            "quota_enforced": True,
            "quota_notifications": ["warning"],
            "ignore_usage": False,
            "directory": None,
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_array.post_policies_quota.return_value = Mock(status_code=200)
        mock_array.post_policies_quota_rules.return_value = Mock(status_code=200)

        create_policy(mock_module, mock_array, False)

        mock_array.post_policies_quota.assert_called_once()
        mock_array.post_policies_quota_rules.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)


class TestDeleteAutodirPolicyWithDirectory:
    """Tests for delete_policy autodir with directory"""

    @patch("plugins.modules.purefa_policy.delete_with_context")
    @patch("plugins.modules.purefa_policy.get_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_delete_autodir_policy_with_directory(self, mock_lv, mock_get, mock_delete):
        """Test delete autodir policy with directory"""
        from plugins.modules.purefa_policy import delete_policy

        mock_dir = Mock()
        mock_dir.member = Mock()
        mock_dir.member.name = "/dir1"

        mock_get.return_value = Mock(status_code=200, items=[mock_dir])
        mock_delete.return_value = Mock(status_code=200)

        mock_module = Mock()
        mock_module.params = {
            "name": "autodir_policy1",
            "policy": "autodir",
            "context": "",
            "directory": ["/dir1"],
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        delete_policy(mock_module, mock_array)

        mock_delete.assert_called()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.delete_with_context")
    @patch("plugins.modules.purefa_policy.get_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_delete_autodir_policy_directory_not_in_list(
        self, mock_lv, mock_get, mock_delete
    ):
        """Test delete autodir policy where directory is not in current list"""
        from plugins.modules.purefa_policy import delete_policy

        mock_dir = Mock()
        mock_dir.member = Mock()
        mock_dir.member.name = "/other_dir"

        mock_get.return_value = Mock(status_code=200, items=[mock_dir])

        mock_module = Mock()
        mock_module.params = {
            "name": "autodir_policy1",
            "policy": "autodir",
            "context": "",
            "directory": ["/dir1"],
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        delete_policy(mock_module, mock_array)

        mock_delete.assert_not_called()
        mock_module.exit_json.assert_called_once_with(changed=False)


class TestDeleteQuotaPolicyWithRules:
    """Tests for delete_policy quota with quota_limit"""

    @patch("plugins.modules.purefa_policy.delete_with_context")
    @patch("plugins.modules.purefa_policy.get_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.human_to_bytes")
    def test_delete_quota_policy_with_quota_limit(
        self, mock_human, mock_lv, mock_get, mock_delete
    ):
        """Test delete quota policy with quota_limit"""
        from plugins.modules.purefa_policy import delete_policy

        mock_human.return_value = 1073741824  # 1GB

        mock_rule = Mock()
        mock_rule.name = "rule1"
        mock_rule.quota_limit = 1073741824
        mock_rule.enforced = True
        mock_rule.notifications = "warning"

        mock_get.return_value = Mock(status_code=200, items=[mock_rule])
        mock_delete.return_value = Mock(status_code=200)

        mock_module = Mock()
        mock_module.params = {
            "name": "quota_policy1",
            "policy": "quota",
            "context": "",
            "quota_limit": "1G",
            "quota_enforced": True,
            "quota_notifications": ["warning"],
            "directory": None,
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        delete_policy(mock_module, mock_array)

        mock_delete.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.delete_with_context")
    @patch("plugins.modules.purefa_policy.get_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_delete_quota_policy_with_directory(self, mock_lv, mock_get, mock_delete):
        """Test delete quota policy with directory members"""
        from plugins.modules.purefa_policy import delete_policy

        mock_member = Mock()
        mock_member.member = Mock()
        mock_member.member.name = "/dir1"

        mock_get.return_value = Mock(status_code=200, items=[mock_member])
        mock_delete.return_value = Mock(status_code=200)

        mock_module = Mock()
        mock_module.params = {
            "name": "quota_policy1",
            "policy": "quota",
            "context": "",
            "quota_limit": None,
            "quota_enforced": True,
            "quota_notifications": ["warning"],
            "directory": ["/dir1"],
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        delete_policy(mock_module, mock_array)

        mock_delete.assert_called()
        mock_module.exit_json.assert_called_once_with(changed=True)


class TestUpdateNfsPolicyWithClientRulesNew:
    """Tests for update_policy NFS with client rules - new tests"""

    @patch("plugins.modules.purefa_policy.patch_with_context")
    @patch("plugins.modules.purefa_policy.get_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_update_nfs_policy_change_nfs_version(self, mock_lv, mock_get, mock_patch):
        """Test update NFS policy with nfs_version change"""
        from plugins.modules.purefa_policy import update_policy

        mock_policy = Mock()
        mock_policy.enabled = True
        mock_policy.nfs_version = ["nfsv3"]

        mock_get.return_value = Mock(status_code=200, items=[mock_policy])
        mock_patch.return_value = Mock(status_code=200)

        mock_module = Mock()
        mock_module.params = {
            "name": "nfs_policy1",
            "policy": "nfs",
            "enabled": True,
            "context": "",
            "nfs_version": ["nfsv3", "nfsv4"],
            "user_mapping": True,
            "client": None,
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        update_policy(mock_module, mock_array, "2.38", False)

        mock_patch.assert_called()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.patch_with_context")
    @patch("plugins.modules.purefa_policy.get_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_update_nfs_policy_change_user_mapping(self, mock_lv, mock_get, mock_patch):
        """Test update NFS policy with user_mapping change"""
        from plugins.modules.purefa_policy import update_policy

        mock_policy = Mock()
        mock_policy.enabled = True
        mock_policy.nfs_version = []
        mock_policy.user_mapping_enabled = False

        mock_get.return_value = Mock(status_code=200, items=[mock_policy])
        mock_patch.return_value = Mock(status_code=200)

        mock_module = Mock()
        mock_module.params = {
            "name": "nfs_policy1",
            "policy": "nfs",
            "enabled": True,
            "context": "",
            "nfs_version": None,
            "user_mapping": True,
            "client": None,
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        update_policy(mock_module, mock_array, "2.38", False)

        mock_patch.assert_called()
        mock_module.exit_json.assert_called_once_with(changed=True)


class TestUpdateNfsPolicyAddClientRule:
    """Tests for update_policy NFS adding new client rules"""

    @patch("plugins.modules.purefa_policy.post_with_context")
    @patch("plugins.modules.purefa_policy.patch_with_context")
    @patch("plugins.modules.purefa_policy.get_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyrulenfsclientpostRules")
    @patch("plugins.modules.purefa_policy.PolicyRuleNfsClientPost")
    def test_update_nfs_policy_add_client_rule(
        self, mock_rule_post, mock_rules, mock_lv, mock_get, mock_patch, mock_post
    ):
        """Test update NFS policy adding new client rule"""
        from plugins.modules.purefa_policy import update_policy

        mock_policy = Mock()
        mock_policy.enabled = True
        mock_policy.nfs_version = []
        mock_policy.user_mapping_enabled = True

        mock_get.side_effect = [
            Mock(status_code=200, items=[mock_policy]),  # get_policies_nfs
            Mock(
                status_code=200, items=[mock_policy]
            ),  # get_policies_nfs (user_mapping)
            Mock(
                status_code=200, items=[]
            ),  # get_policies_nfs_client_rules - empty rules
        ]
        mock_post.return_value = Mock(status_code=200)

        mock_module = Mock()
        mock_module.params = {
            "name": "nfs_policy1",
            "policy": "nfs",
            "enabled": True,
            "context": "",
            "nfs_version": None,
            "user_mapping": True,
            "client": "192.168.1.0/24",
            "nfs_access": "root-squash",
            "nfs_permission": "rw",
            "security": None,
            "anongid": None,
            "anonuid": None,
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.30"

        update_policy(mock_module, mock_array, "2.30", False)

        mock_module.exit_json.assert_called_once_with(changed=True)


class TestCreateSnapshotPolicyValidation:
    """Tests for create_policy snapshot validation"""

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyPost")
    def test_create_snapshot_policy_keep_for_less_than_every(self, mock_post, mock_lv):
        """Test create snapshot policy fails when keep_for < every"""
        from plugins.modules.purefa_policy import create_policy

        mock_module = Mock()
        mock_module.params = {
            "name": "snap_policy1",
            "policy": "snapshot",
            "enabled": True,
            "context": "",
            "snap_client_name": "snap_client",
            "snap_at": None,
            "snap_every": 120,
            "snap_keep_for": 60,  # Less than snap_every
            "snap_suffix": ".snap",
            "directory": None,
        }
        mock_module.check_mode = False
        mock_module.fail_json.side_effect = SystemExit(1)
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_array.post_policies_snapshot.return_value = Mock(status_code=200)

        with pytest.raises(SystemExit):
            create_policy(mock_module, mock_array, False)

        mock_module.fail_json.assert_called_once()
        assert "Retention period" in str(mock_module.fail_json.call_args)

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyPost")
    @patch("plugins.modules.purefa_policy.convert_to_millisecs")
    def test_create_snapshot_policy_snap_at_invalid_every(
        self, mock_convert, mock_post, mock_lv
    ):
        """Test create snapshot policy fails when snap_at set but every not multiple of 1440"""
        from plugins.modules.purefa_policy import create_policy

        mock_convert.return_value = 28800000

        mock_module = Mock()
        mock_module.params = {
            "name": "snap_policy1",
            "policy": "snapshot",
            "enabled": True,
            "context": "",
            "snap_client_name": "snap_client",
            "snap_at": "08:00",
            "snap_every": 120,  # Not a multiple of 1440
            "snap_keep_for": 240,
            "snap_suffix": ".snap",
            "directory": None,
        }
        mock_module.check_mode = False
        mock_module.fail_json.side_effect = SystemExit(1)
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_array.post_policies_snapshot.return_value = Mock(status_code=200)

        with pytest.raises(SystemExit):
            create_policy(mock_module, mock_array, False)

        mock_module.fail_json.assert_called_once()
        assert "snap_at" in str(mock_module.fail_json.call_args)


class TestCreatePasswordPolicy:
    """Tests for create_policy password policy"""

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_create_password_policy_fails(self, mock_lv):
        """Test create password policy fails with not supported message"""
        from plugins.modules.purefa_policy import create_policy

        mock_module = Mock()
        mock_module.params = {
            "name": "password_policy1",
            "policy": "password",
            "enabled": True,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        create_policy(mock_module, mock_array, False)

        mock_module.fail_json.assert_called_once()
        assert "not yet supported" in str(mock_module.fail_json.call_args)


class TestCreateSnapshotPolicyOldApi:
    """Tests for create_policy snapshot with older API (no suffix)"""

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyPost")
    @patch("plugins.modules.purefa_policy.PolicyrulesnapshotpostRules")
    @patch("plugins.modules.purefa_policy.PolicyRuleSnapshotPost")
    @patch("plugins.modules.purefa_policy.convert_to_millisecs")
    def test_create_snapshot_policy_old_api_with_snap_at(
        self, mock_convert, mock_rule_post, mock_rules, mock_post, mock_lv
    ):
        """Test create snapshot policy with old API (no suffix) with snap_at"""
        from plugins.modules.purefa_policy import create_policy

        mock_convert.return_value = 28800000

        mock_module = Mock()
        mock_module.params = {
            "name": "snap_policy1",
            "policy": "snapshot",
            "enabled": True,
            "context": "",
            "snap_client_name": "snap_client",
            "snap_at": "08:00",
            "snap_every": 1440,
            "snap_keep_for": 2880,
            "snap_suffix": ".snap",
            "directory": None,
        }
        mock_module.check_mode = False
        mock_array = Mock()
        # Use old API version that doesn't support suffix
        mock_array.get_rest_version.return_value = "2.8"
        mock_array.post_policies_snapshot.return_value = Mock(status_code=200)
        mock_array.post_policies_snapshot_rules.return_value = Mock(status_code=200)

        create_policy(mock_module, mock_array, False)

        mock_array.post_policies_snapshot.assert_called_once()
        mock_array.post_policies_snapshot_rules.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyPost")
    @patch("plugins.modules.purefa_policy.PolicyrulesnapshotpostRules")
    @patch("plugins.modules.purefa_policy.PolicyRuleSnapshotPost")
    def test_create_snapshot_policy_old_api_without_snap_at(
        self, mock_rule_post, mock_rules, mock_post, mock_lv
    ):
        """Test create snapshot policy with old API (no suffix) without snap_at"""
        from plugins.modules.purefa_policy import create_policy

        mock_module = Mock()
        mock_module.params = {
            "name": "snap_policy1",
            "policy": "snapshot",
            "enabled": True,
            "context": "",
            "snap_client_name": "snap_client",
            "snap_at": None,
            "snap_every": 60,
            "snap_keep_for": 120,
            "snap_suffix": ".snap",
            "directory": None,
        }
        mock_module.check_mode = False
        mock_array = Mock()
        # Use old API version that doesn't support suffix
        mock_array.get_rest_version.return_value = "2.8"
        mock_array.post_policies_snapshot.return_value = Mock(status_code=200)
        mock_array.post_policies_snapshot_rules.return_value = Mock(status_code=200)

        create_policy(mock_module, mock_array, False)

        mock_array.post_policies_snapshot.assert_called_once()
        mock_array.post_policies_snapshot_rules.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)


class TestUpdateSmbPolicyAccessEnumeration:
    """Tests for update_policy SMB with access_based_enumeration"""

    @patch("plugins.modules.purefa_policy.patch_with_context")
    @patch("plugins.modules.purefa_policy.get_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_update_smb_policy_change_abe(self, mock_lv, mock_get, mock_patch):
        """Test update SMB policy changing access_based_enumeration"""
        from plugins.modules.purefa_policy import update_policy

        mock_policy = Mock()
        mock_policy.enabled = True
        mock_policy.access_based_enumeration_enabled = False
        mock_policy.continuous_availability_enabled = False

        mock_get.side_effect = [
            Mock(status_code=200, items=[mock_policy]),  # get_policies_smb
            Mock(status_code=200, items=[]),  # get_policies_smb_client_rules
        ]
        mock_patch.return_value = Mock(status_code=200)

        mock_module = Mock()
        mock_module.params = {
            "name": "smb_policy1",
            "policy": "smb",
            "enabled": True,
            "context": "",
            "access_based_enumeration": True,
            "continuous_availability": False,
            "client": None,
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.43"

        update_policy(mock_module, mock_array, "2.43", False)

        mock_patch.assert_called()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.patch_with_context")
    @patch("plugins.modules.purefa_policy.get_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_update_smb_policy_change_ca(self, mock_lv, mock_get, mock_patch):
        """Test update SMB policy changing continuous_availability"""
        from plugins.modules.purefa_policy import update_policy

        mock_policy = Mock()
        mock_policy.enabled = True
        mock_policy.access_based_enumeration_enabled = True
        mock_policy.continuous_availability_enabled = False

        mock_get.side_effect = [
            Mock(status_code=200, items=[mock_policy]),  # get_policies_smb
            Mock(status_code=200, items=[]),  # get_policies_smb_client_rules
        ]
        mock_patch.return_value = Mock(status_code=200)

        mock_module = Mock()
        mock_module.params = {
            "name": "smb_policy1",
            "policy": "smb",
            "enabled": True,
            "context": "",
            "access_based_enumeration": True,
            "continuous_availability": True,
            "client": None,
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.43"

        update_policy(mock_module, mock_array, "2.43", False)

        mock_patch.assert_called()
        mock_module.exit_json.assert_called_once_with(changed=True)


class TestUpdateSnapshotPolicyWithDirectory:
    """Tests for update_policy snapshot with directory"""

    @patch("plugins.modules.purefa_policy.post_with_context")
    @patch("plugins.modules.purefa_policy.patch_with_context")
    @patch("plugins.modules.purefa_policy.get_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.DirectoryPolicyPost")
    @patch("plugins.modules.purefa_policy.DirectorypolicypostPolicies")
    @patch("plugins.modules.purefa_policy.Reference")
    def test_update_snapshot_policy_add_directory(
        self,
        mock_ref,
        mock_dir_policies,
        mock_dir_post,
        mock_lv,
        mock_get,
        mock_patch,
        mock_post,
    ):
        """Test update snapshot policy adding new directory"""
        from plugins.modules.purefa_policy import update_policy

        mock_policy = Mock()
        mock_policy.enabled = True

        mock_get.side_effect = [
            Mock(status_code=200, items=[mock_policy]),  # get_policies_snapshot
            Mock(
                status_code=200, items=[]
            ),  # get_directories_policies_snapshot - empty
            Mock(status_code=200, items=[]),  # get_policies_snapshot_rules
        ]
        mock_post.return_value = Mock(status_code=200)

        mock_module = Mock()
        mock_module.params = {
            "name": "snap_policy1",
            "policy": "snapshot",
            "enabled": True,
            "context": "",
            "directory": ["/dir1", "/dir2"],
            "snap_client_name": None,
            "snap_at": None,
            "snap_every": 60,
            "snap_keep_for": 120,
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        update_policy(mock_module, mock_array, "2.38", False)

        mock_post.assert_called()
        mock_module.exit_json.assert_called_once_with(changed=True)


class TestDeleteQuotaPolicyNoRulesNoDirectory:
    """Tests for delete_policy quota without rules or directory"""

    @patch("plugins.modules.purefa_policy.delete_with_context")
    @patch("plugins.modules.purefa_policy.get_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_delete_quota_policy_full(self, mock_lv, mock_get, mock_delete):
        """Test delete quota policy fully (no rules, no directory)"""
        from plugins.modules.purefa_policy import delete_policy

        mock_member = Mock()
        mock_member.member = Mock()
        mock_member.member.name = "/dir1"

        mock_get.return_value = Mock(status_code=200, items=[mock_member])
        mock_delete.return_value = Mock(status_code=200)

        mock_module = Mock()
        mock_module.params = {
            "name": "quota_policy1",
            "policy": "quota",
            "context": "",
            "quota_limit": None,
            "quota_enforced": True,
            "quota_notifications": ["warning"],
            "directory": None,
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        delete_policy(mock_module, mock_array)

        mock_delete.assert_called()
        mock_module.exit_json.assert_called_once_with(changed=True)


class TestUpdatePasswordPolicyBugFixes:
    """Test cases for password policy bug fixes - lockout_duration and None checks"""

    @patch("plugins.modules.purefa_policy.check_response")
    @patch("plugins.modules.purefa_policy.patch_with_context")
    @patch("plugins.modules.purefa_policy.get_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyPassword")
    def test_update_lockout_duration_only(
        self, mock_pwd, mock_lv, mock_get, mock_patch, mock_check
    ):
        """Test updating only lockout_duration doesn't set other params to None.
        Bug fix: lockout_duration was updating current_pwd_policy instead of new_pwd_policy
        """
        mock_module = Mock()
        mock_module.params = {
            "name": "password_policy",
            "policy": "password",
            "enabled": True,
            # Only lockout_duration provided, others are None
            "enforce_dictionary_check": None,
            "enforce_username_check": None,
            "min_character_groups": None,
            "min_characters_per_group": None,
            "min_password_length": None,
            "min_password_age": None,
            "max_password_age": None,
            "max_login_attempts": None,
            "lockout_duration": 1200,  # User wants to change this from 600 to 1200
            "password_history": None,
            "directory": None,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        # Mock current password policy
        mock_policy = Mock()
        mock_policy.enabled = True
        mock_policy.enforce_dictionary_check = True  # Current value
        mock_policy.enforce_username_check = True
        mock_policy.min_character_groups = 2
        mock_policy.min_characters_per_group = 1
        mock_policy.min_password_length = 12
        mock_policy.min_password_age = 0
        mock_policy.max_password_age = 0
        mock_policy.max_login_attempts = 5
        mock_policy.lockout_duration = 600000  # 600 seconds in ms
        mock_policy.password_history = 0

        mock_get.return_value = Mock(status_code=200, items=[mock_policy])
        mock_patch.return_value = Mock(status_code=200)

        update_policy(mock_module, mock_array, "2.38", False)

        # Verify patch was called with the new lockout_duration value
        mock_patch.assert_called()
        # Verify PolicyPassword was constructed with correct values
        mock_pwd.assert_called_once()
        call_kwargs = mock_pwd.call_args[1]
        # lockout_duration should be 1200 * 1000 = 1200000 ms, and only the
        # setting that changes is sent
        assert call_kwargs == {"lockout_duration": 1200000}
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.check_response")
    @patch("plugins.modules.purefa_policy.patch_with_context")
    @patch("plugins.modules.purefa_policy.get_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyPassword")
    def test_update_enforce_dictionary_check_false(
        self, mock_pwd, mock_lv, mock_get, mock_patch, mock_check
    ):
        """Test explicitly setting enforce_dictionary_check to False works correctly.
        Bug fix: params without None check could be set to None unintentionally
        """
        mock_module = Mock()
        mock_module.params = {
            "name": "password_policy",
            "policy": "password",
            "enabled": True,
            "enforce_dictionary_check": False,  # Explicitly setting to False
            "enforce_username_check": None,
            "min_character_groups": None,
            "min_characters_per_group": None,
            "min_password_length": None,
            "min_password_age": None,
            "max_password_age": None,
            "max_login_attempts": None,
            "lockout_duration": None,
            "password_history": None,
            "directory": None,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        mock_policy = Mock()
        mock_policy.enabled = True
        mock_policy.enforce_dictionary_check = True  # Currently True
        mock_policy.enforce_username_check = True
        mock_policy.min_character_groups = 2
        mock_policy.min_characters_per_group = 1
        mock_policy.min_password_length = 12
        mock_policy.min_password_age = 0
        mock_policy.max_password_age = 0
        mock_policy.max_login_attempts = 5
        mock_policy.lockout_duration = 600000
        mock_policy.password_history = 0

        mock_get.return_value = Mock(status_code=200, items=[mock_policy])
        mock_patch.return_value = Mock(status_code=200)

        update_policy(mock_module, mock_array, "2.38", False)

        mock_pwd.assert_called_once()
        call_kwargs = mock_pwd.call_args[1]
        # enforce_dictionary_check should be False (changed), sent alone
        assert call_kwargs == {"enforce_dictionary_check": False}
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.check_response")
    @patch("plugins.modules.purefa_policy.patch_with_context")
    @patch("plugins.modules.purefa_policy.get_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyPassword")
    def test_update_min_password_length_only(
        self, mock_pwd, mock_lv, mock_get, mock_patch, mock_check
    ):
        """Test updating only min_password_length preserves other params.
        Bug fix: min_password_length didn't have None check
        """
        mock_module = Mock()
        mock_module.params = {
            "name": "password_policy",
            "policy": "password",
            "enabled": True,
            "enforce_dictionary_check": None,
            "enforce_username_check": None,
            "min_character_groups": None,
            "min_characters_per_group": None,
            "min_password_length": 16,  # Changing from 12 to 16
            "min_password_age": None,
            "max_password_age": None,
            "max_login_attempts": None,
            "lockout_duration": None,
            "password_history": None,
            "directory": None,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        mock_policy = Mock()
        mock_policy.enabled = True
        mock_policy.enforce_dictionary_check = True
        mock_policy.enforce_username_check = True
        mock_policy.min_character_groups = 2
        mock_policy.min_characters_per_group = 1
        mock_policy.min_password_length = 12  # Current value
        mock_policy.min_password_age = 0
        mock_policy.max_password_age = 0
        mock_policy.max_login_attempts = 5
        mock_policy.lockout_duration = 600000
        mock_policy.password_history = 0

        mock_get.return_value = Mock(status_code=200, items=[mock_policy])
        mock_patch.return_value = Mock(status_code=200)

        update_policy(mock_module, mock_array, "2.38", False)

        mock_pwd.assert_called_once()
        call_kwargs = mock_pwd.call_args[1]
        # Only the setting that changes is sent
        assert call_kwargs == {"min_password_length": 16}
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.check_response")
    @patch("plugins.modules.purefa_policy.patch_with_context")
    @patch("plugins.modules.purefa_policy.get_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyPassword")
    def test_update_password_policy_null_fields(
        self, mock_pwd, mock_lv, mock_get, mock_patch, mock_check
    ):
        """Null password-policy fields must not raise AttributeError (issue #1030).

        A management policy can return null for fields such as lockout_duration.
        The pydantic models in newer py-pure-client raise AttributeError on
        direct access to an unset field, so the module must use getattr and
        treat null as "not configured".
        """
        mock_module = Mock()
        mock_module.params = {
            "name": "management",
            "policy": "password",
            "enabled": True,
            "enforce_dictionary_check": True,
            "enforce_username_check": True,
            "min_character_groups": 4,
            "min_characters_per_group": 1,
            "min_password_length": 14,
            "min_password_age": None,
            "max_password_age": None,
            "max_login_attempts": 5,
            "lockout_duration": 900,
            "password_history": 24,
            "directory": None,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        # spec omits the six nullable fields, so direct attribute access on
        # them raises AttributeError - mirroring the pydantic SDK returning
        # null - and getattr(..., None) is the only safe way to read them.
        mock_policy = Mock(
            spec=[
                "enabled",
                "min_password_age",
                "max_password_age",
                "max_login_attempts",
                "password_history",
            ]
        )
        mock_policy.enabled = True
        mock_policy.min_password_age = 0
        mock_policy.max_password_age = 0
        mock_policy.max_login_attempts = 5
        mock_policy.password_history = 0

        mock_get.return_value = Mock(status_code=200, items=[mock_policy])
        mock_patch.return_value = Mock(status_code=200)

        update_policy(mock_module, mock_array, "2.38", False)

        mock_pwd.assert_called_once()
        call_kwargs = mock_pwd.call_args[1]
        # Requested values are applied over the null (unconfigured) current ones
        assert call_kwargs["lockout_duration"] == 900000
        assert call_kwargs["min_password_length"] == 14
        assert call_kwargs["min_character_groups"] == 4
        assert call_kwargs["min_characters_per_group"] == 1
        assert call_kwargs["enforce_dictionary_check"] is True
        assert call_kwargs["enforce_username_check"] is True
        assert call_kwargs["password_history"] == 24
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.get_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_no_change_when_all_params_none(self, mock_lv, mock_get):
        """Test no change is made when all password params are None.
        Bug fix: ensure None params don't trigger changes
        """
        mock_module = Mock()
        mock_module.params = {
            "name": "password_policy",
            "policy": "password",
            "enabled": True,  # Same as current
            # All password params are None
            "enforce_dictionary_check": None,
            "enforce_username_check": None,
            "min_character_groups": None,
            "min_characters_per_group": None,
            "min_password_length": None,
            "min_password_age": None,
            "max_password_age": None,
            "max_login_attempts": None,
            "lockout_duration": None,
            "password_history": None,
            "directory": None,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        mock_policy = Mock()
        mock_policy.enabled = True
        mock_policy.enforce_dictionary_check = True
        mock_policy.enforce_username_check = True
        mock_policy.min_character_groups = 2
        mock_policy.min_characters_per_group = 1
        mock_policy.min_password_length = 12
        mock_policy.min_password_age = 0
        mock_policy.max_password_age = 0
        mock_policy.max_login_attempts = 5
        mock_policy.lockout_duration = 600000
        mock_policy.password_history = 0

        mock_get.return_value = Mock(status_code=200, items=[mock_policy])

        update_policy(mock_module, mock_array, "2.38", False)

        # No patch should be called - no changes
        mock_module.exit_json.assert_called_once_with(changed=False)


class TestUpdateQuotaPolicyBugFixes:
    """Test cases for quota policy bug fixes - quota_notifications assignment"""

    @patch("plugins.modules.purefa_policy.check_response")
    @patch("plugins.modules.purefa_policy.patch_with_context")
    @patch("plugins.modules.purefa_policy.get_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyRuleQuotaPatch")
    @patch("plugins.modules.purefa_policy.PolicyrulequotapatchRules")
    @patch("plugins.modules.purefa_policy.human_to_bytes")
    def test_update_quota_notifications_with_none_value(
        self,
        mock_human,
        mock_rules,
        mock_rule_patch,
        mock_lv,
        mock_get,
        mock_patch,
        mock_check,
    ):
        """Test quota_notifications with 'none' in list normalizes to ['none'].
        Bug fix: code used == instead of = for assignment
        """
        mock_human.return_value = 100 * 1024 * 1024 * 1024  # 100GB

        mock_module = Mock()
        mock_module.params = {
            "name": "quota_policy",
            "policy": "quota",
            "enabled": True,
            "quota_limit": "100G",
            "quota_enforced": True,
            "quota_notifications": ["none", "warning"],  # Contains 'none'
            "directory": None,
            "ignore_usage": False,
            "rule_name": "rule1",  # Required for rule update path
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        mock_policy = Mock()
        mock_policy.enabled = True

        mock_rule_item = Mock()
        mock_rule_item.name = "rule1"
        mock_rule_item.quota_limit = 100 * 1024 * 1024 * 1024  # 100GB
        mock_rule_item.enforced = True
        mock_rule_item.notifications = "warning"  # Different from 'none'

        mock_get.side_effect = [
            Mock(status_code=200, items=[mock_policy]),  # get_policies_quota
            Mock(
                status_code=200, items=[mock_rule_item]
            ),  # get_policies_quota_rules (for current_rules)
            Mock(
                status_code=200, items=[mock_rule_item]
            ),  # get_policies_quota_rules (for rule_name filter)
        ]
        mock_patch.return_value = Mock(status_code=200)

        update_policy(mock_module, mock_array, "2.38", False)

        # After the fix, quota_notifications should be normalized to ['none']
        # The patch should be called to update the rule
        mock_patch.assert_called()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.check_response")
    @patch("plugins.modules.purefa_policy.post_with_context")
    @patch("plugins.modules.purefa_policy.get_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyrulequotapostRules")
    @patch("plugins.modules.purefa_policy.PolicyRuleQuotaPost")
    def test_create_quota_rule_with_none_notification(
        self, mock_rule_post, mock_rules, mock_lv, mock_get, mock_post, mock_check
    ):
        """Test creating quota rule with 'none' in notifications.
        Bug fix: code used == instead of = when creating new rule
        """
        mock_module = Mock()
        mock_module.params = {
            "name": "quota_policy",
            "policy": "quota",
            "enabled": True,
            "quota_limit": "100G",
            "quota_enforced": True,
            "quota_notifications": ["none"],  # 'none' notification
            "directory": None,
            "ignore_usage": False,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        mock_policy = Mock()
        mock_policy.enabled = True

        # No existing rule
        mock_get.side_effect = [
            Mock(status_code=200, items=[mock_policy]),  # get_policies_quota
            Mock(status_code=200, items=[]),  # get_directories_policies_quota
            Mock(status_code=200, items=[]),  # get_policies_quota_rules (empty)
        ]
        mock_post.return_value = Mock(status_code=200)

        update_policy(mock_module, mock_array, "2.38", False)

        # Should create a new rule with 'none' notification
        mock_post.assert_called()
        mock_module.exit_json.assert_called_once_with(changed=True)


class TestPasswordPolicyVersionGates:
    """Version gating for password-policy parameters (issue #1030 / PR #1031)"""

    @patch("plugins.modules.purefa_policy.HAS_PURESTORAGE", True)
    @patch("plugins.modules.purefa_policy.get_array")
    @patch("plugins.modules.purefa_policy.AnsibleModule")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_max_password_age_requires_2_39(self, mock_lv, mock_am, mock_get_array):
        """max_password_age on a pre-2.39 array fails with a clear version error"""
        mock_module = Mock()
        mock_module.params = {
            "policy": "password",
            "max_password_age": "90d",
            "min_password_age": None,
            "lockout_duration": None,
            "state": "present",
            "quota_notifications": None,
        }
        mock_module.fail_json.side_effect = SystemExit
        mock_am.return_value = mock_module

        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_get_array.return_value = mock_array

        try:
            main()
        except SystemExit:
            pass

        msgs = [c.kwargs.get("msg", "") for c in mock_module.fail_json.call_args_list]
        assert any("max_password_age" in m and "2.39" in m for m in msgs)


class TestCheckRenamedPolicy:
    """Test cases for check_renamed_policy function

    This is the second run of a rename task, when the source policy has
    already gone.
    """

    @patch("plugins.modules.purefa_policy.get_with_context")
    def test_check_renamed_policy_already_renamed(self, mock_get):
        """Test check_renamed_policy reports no change once the target is there"""
        from plugins.modules.purefa_policy import check_renamed_policy

        mock_module = Mock()
        mock_module.params = {"name": "pol1", "rename": "pol2", "context": ""}
        mock_array = Mock()
        mock_target = Mock()
        mock_target.destroyed = False
        mock_get.return_value = Mock(status_code=200, items=[mock_target])

        check_renamed_policy(mock_module, mock_array)

        assert mock_get.call_args[1]["names"] == ["pol2"]
        mock_module.exit_json.assert_called_once_with(changed=False)
        mock_module.fail_json.assert_not_called()

    @patch("plugins.modules.purefa_policy.get_with_context")
    def test_check_renamed_policy_neither_exists_fails(self, mock_get):
        """Test check_renamed_policy fails rather than creating the source"""
        import pytest
        from plugins.modules.purefa_policy import check_renamed_policy

        mock_module = Mock()
        mock_module.params = {"name": "pol1", "rename": "pol2", "context": ""}
        mock_module.fail_json.side_effect = SystemExit(1)
        mock_array = Mock()
        mock_get.return_value = Mock(status_code=404)

        with pytest.raises(SystemExit):
            check_renamed_policy(mock_module, mock_array)

        assert "not found to rename" in mock_module.fail_json.call_args[1]["msg"]
        mock_module.exit_json.assert_not_called()

    @patch("plugins.modules.purefa_policy.get_with_context")
    def test_check_renamed_policy_target_destroyed_fails(self, mock_get):
        """Test check_renamed_policy fails when the target is in the trash"""
        import pytest
        from plugins.modules.purefa_policy import check_renamed_policy

        mock_module = Mock()
        mock_module.params = {"name": "pol1", "rename": "pol2", "context": ""}
        mock_module.fail_json.side_effect = SystemExit(1)
        mock_array = Mock()
        mock_target = Mock()
        mock_target.destroyed = True
        mock_get.return_value = Mock(status_code=200, items=[mock_target])

        with pytest.raises(SystemExit):
            check_renamed_policy(mock_module, mock_array)

        assert "destroyed state" in mock_module.fail_json.call_args[1]["msg"]
        mock_module.exit_json.assert_not_called()


class TestMainRenameIdempotency:
    """Test that a rename task run twice changes once and then reports no change"""

    @staticmethod
    def _module(mock_ansible_module, rename="new_policy"):
        mock_module = Mock()
        mock_module.params = {
            "state": "present",
            "policy": "nfs",
            "name": "old_policy",
            "rename": rename,
            "nfs_access": "root-squash",
            "quota_notifications": None,
            "min_password_age": None,
            "max_password_age": None,
            "lockout_duration": None,
            "context": "",
        }
        mock_module.check_mode = False
        mock_module.fail_json.side_effect = SystemExit(1)
        mock_ansible_module.return_value = mock_module
        return mock_module

    @staticmethod
    def _array(mock_get_array, exists):
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.44"
        mock_array.get_policies.return_value.status_code = 200 if exists else 404
        mock_get_array.return_value = mock_array
        return mock_array

    @patch("plugins.modules.purefa_policy.check_renamed_policy")
    @patch("plugins.modules.purefa_policy.create_policy")
    @patch("plugins.modules.purefa_policy.rename_policy")
    @patch("plugins.modules.purefa_policy.get_array")
    @patch("plugins.modules.purefa_policy.AnsibleModule")
    def test_main_rename_first_run_renames(
        self,
        mock_ansible_module,
        mock_get_array,
        mock_rename_policy,
        mock_create_policy,
        mock_check_renamed_policy,
    ):
        """First run: the source is there, so the rename happens"""
        from plugins.modules.purefa_policy import main

        mock_module = self._module(mock_ansible_module)
        mock_array = self._array(mock_get_array, exists=True)

        main()

        mock_rename_policy.assert_called_once_with(mock_module, mock_array)
        mock_create_policy.assert_not_called()
        mock_check_renamed_policy.assert_not_called()

    @patch("plugins.modules.purefa_policy.check_renamed_policy")
    @patch("plugins.modules.purefa_policy.create_policy")
    @patch("plugins.modules.purefa_policy.rename_policy")
    @patch("plugins.modules.purefa_policy.get_array")
    @patch("plugins.modules.purefa_policy.AnsibleModule")
    def test_main_rename_second_run_does_not_create(
        self,
        mock_ansible_module,
        mock_get_array,
        mock_rename_policy,
        mock_create_policy,
        mock_check_renamed_policy,
    ):
        """Second run: the source has gone, and must not be created again"""
        from plugins.modules.purefa_policy import main

        mock_module = self._module(mock_ansible_module)
        mock_array = self._array(mock_get_array, exists=False)

        main()

        mock_check_renamed_policy.assert_called_once_with(mock_module, mock_array)
        mock_create_policy.assert_not_called()
        mock_rename_policy.assert_not_called()

    @patch("plugins.modules.purefa_policy.check_renamed_policy")
    @patch("plugins.modules.purefa_policy.create_policy")
    @patch("plugins.modules.purefa_policy.get_array")
    @patch("plugins.modules.purefa_policy.AnsibleModule")
    def test_main_creates_when_no_rename_requested(
        self,
        mock_ansible_module,
        mock_get_array,
        mock_create_policy,
        mock_check_renamed_policy,
    ):
        """A missing policy with no rename asked for is still created"""
        from plugins.modules.purefa_policy import main

        mock_module = self._module(mock_ansible_module, rename=None)
        mock_array = self._array(mock_get_array, exists=False)

        main()

        assert mock_create_policy.call_args[0][:2] == (mock_module, mock_array)
        mock_check_renamed_policy.assert_not_called()


def _nfs_module(**overrides):
    mock_module = Mock()
    mock_module.params = {
        "name": "nfs_policy",
        "policy": "nfs",
        "enabled": True,
        "client": "10.0.0.0/8",
        "nfs_permission": "rw",
        "nfs_access": "root-squash",
        "nfs_version": ["nfsv4"],
        "security": ["krb5"],
        "anongid": "65534",
        "anonuid": "65534",
        "directory": None,
        "user_mapping": True,
        "context": "",
    }
    mock_module.params.update(overrides)
    mock_module.check_mode = False
    return mock_module


def _nfs_policy():
    mock_policy = Mock()
    mock_policy.enabled = True
    mock_policy.user_mapping_enabled = True
    mock_policy.nfs_version = ["nfsv4"]
    mock_policy.security = ["krb5"]
    return mock_policy


def _nfs_rule(**overrides):
    rule = Mock()
    rule.name = "nfs_policy.1"
    rule.client = "10.0.0.0/8"
    rule.permission = "rw"
    rule.access = "root-squash"
    rule.anonuid = "65534"
    rule.anongid = "65534"
    rule.nfs_version = ["nfsv4"]
    rule.security = ["krb5"]
    for key, value in overrides.items():
        setattr(rule, key, value)
    return rule


def _by_method(responses):
    """Side effect for get_with_context keyed on the SDK method name"""

    def side_effect(*args, **kwargs):
        return responses[args[1]]

    return side_effect


class TestRenameAutodirPolicy:
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyPatch")
    def test_rename_autodir_policy_uses_autodir_endpoint(
        self, mock_policy_patch, mock_lv
    ):
        """autodir renames must not go through the quota endpoint"""
        mock_module = Mock()
        mock_module.params = {
            "name": "old_policy",
            "rename": "new_policy",
            "policy": "autodir",
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_array.get_policies.return_value = Mock(status_code=400)
        mock_array.patch_policies_autodir.return_value = Mock(status_code=200)

        rename_policy(mock_module, mock_array)

        mock_array.patch_policies_autodir.assert_called_once()
        mock_array.patch_policies_quota.assert_not_called()
        mock_module.fail_json.assert_not_called()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_check_renamed_policy_without_destroyed_field(self, mock_lv):
        """Generic Policy objects have no destroyed attribute"""
        from types import SimpleNamespace
        from plugins.modules.purefa_policy import check_renamed_policy

        mock_module = Mock()
        mock_module.params = {
            "name": "old_policy",
            "rename": "new_policy",
            "policy": "autodir",
            "context": "",
        }
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_array.get_policies.return_value = Mock(
            status_code=200, items=[SimpleNamespace(name="new_policy")]
        )

        check_renamed_policy(mock_module, mock_array)

        mock_module.fail_json.assert_not_called()
        mock_module.exit_json.assert_called_once_with(changed=False)


class TestNfsClientRuleUpdates:
    """First rule keeps nfs_version/security; existing rules are patched"""

    @patch("plugins.modules.purefa_policy.check_response")
    @patch("plugins.modules.purefa_policy.PolicyrulenfsclientpostRules")
    @patch("plugins.modules.purefa_policy.post_with_context")
    @patch("plugins.modules.purefa_policy.get_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_first_nfs_rule_keeps_version_and_security(
        self, mock_lv, mock_get, mock_post, mock_rules, mock_check
    ):
        mock_module = _nfs_module()
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_get.side_effect = _by_method(
            {
                "get_policies_nfs": Mock(status_code=200, items=[_nfs_policy()]),
                "get_policies_nfs_client_rules": Mock(status_code=200, items=[]),
            }
        )
        mock_post.return_value = Mock(status_code=200)

        update_policy(mock_module, mock_array, "2.38", True)

        mock_rules.assert_called_once_with(
            client="10.0.0.0/8",
            permission="rw",
            access="root-squash",
            anongid="65534",
            anonuid="65534",
            nfs_version=["nfsv4"],
            security=["krb5"],
        )
        mock_post.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.check_response")
    @patch("plugins.modules.purefa_policy.PolicyrulenfsclientpatchRules")
    @patch("plugins.modules.purefa_policy.patch_with_context")
    @patch("plugins.modules.purefa_policy.post_with_context")
    @patch("plugins.modules.purefa_policy.get_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_existing_nfs_rule_is_patched_when_permission_differs(
        self, mock_lv, mock_get, mock_post, mock_patch, mock_patch_rules, mock_check
    ):
        mock_module = _nfs_module()
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_get.side_effect = _by_method(
            {
                "get_policies_nfs": Mock(status_code=200, items=[_nfs_policy()]),
                "get_policies_nfs_client_rules": Mock(
                    status_code=200, items=[_nfs_rule(permission="ro")]
                ),
            }
        )
        mock_patch.return_value = Mock(status_code=200)

        update_policy(mock_module, mock_array, "2.38", True)

        mock_post.assert_not_called()
        mock_patch.assert_called_once()
        assert mock_patch.call_args[0][1] == "patch_policies_nfs_client_rules"
        assert mock_patch.call_args[1]["names"] == ["nfs_policy.1"]
        assert mock_patch.call_args[1]["policy_names"] == ["nfs_policy"]
        mock_patch_rules.assert_called_once_with(
            permission="rw",
            access="root-squash",
            anongid="65534",
            anonuid="65534",
        )
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.patch_with_context")
    @patch("plugins.modules.purefa_policy.post_with_context")
    @patch("plugins.modules.purefa_policy.get_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_existing_matching_nfs_rule_is_noop(
        self, mock_lv, mock_get, mock_post, mock_patch
    ):
        mock_module = _nfs_module()
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_get.side_effect = _by_method(
            {
                "get_policies_nfs": Mock(status_code=200, items=[_nfs_policy()]),
                "get_policies_nfs_client_rules": Mock(
                    status_code=200, items=[_nfs_rule()]
                ),
            }
        )

        update_policy(mock_module, mock_array, "2.38", True)

        mock_post.assert_not_called()
        mock_patch.assert_not_called()
        mock_module.exit_json.assert_called_once_with(changed=False)

    @patch("plugins.modules.purefa_policy.check_response")
    @patch("plugins.modules.purefa_policy.PolicyNfsPatch")
    @patch("plugins.modules.purefa_policy.patch_with_context")
    @patch("plugins.modules.purefa_policy.get_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_user_mapping_false_is_applied(
        self, mock_lv, mock_get, mock_patch, mock_nfs_patch, mock_check
    ):
        mock_module = _nfs_module(client=None, user_mapping=False)
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_get.side_effect = _by_method(
            {
                "get_policies_nfs": Mock(status_code=200, items=[_nfs_policy()]),
                # nfs_version is only compared once the policy has rules
                "get_policies_nfs_client_rules": Mock(
                    status_code=200, items=[_nfs_rule()]
                ),
            }
        )
        mock_patch.return_value = Mock(status_code=200)

        update_policy(mock_module, mock_array, "2.38", True)

        mock_nfs_patch.assert_called_once_with(user_mapping_enabled=False)
        mock_module.exit_json.assert_called_once_with(changed=True)


class TestSmbClientRuleReplace:
    @patch("plugins.modules.purefa_policy.check_response")
    @patch("plugins.modules.purefa_policy.delete_with_context")
    @patch("plugins.modules.purefa_policy.post_with_context")
    @patch("plugins.modules.purefa_policy.patch_with_context")
    @patch("plugins.modules.purefa_policy.get_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_existing_smb_rule_is_replaced_when_settings_differ(
        self, mock_lv, mock_get, mock_patch, mock_post, mock_delete, mock_check
    ):
        mock_module = Mock()
        mock_module.params = {
            "name": "smb_policy",
            "policy": "smb",
            "enabled": True,
            "client": "192.168.1.0/24",
            "smb_anon_allowed": True,
            "smb_encrypt": False,
            "access_based_enumeration": False,
            "continuous_availability": False,
            "directory": None,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.43"
        mock_policy = Mock()
        mock_policy.enabled = True
        mock_policy.access_based_enumeration_enabled = False
        mock_policy.continuous_availability_enabled = False
        rule = Mock()
        rule.name = "smb_policy.1"
        rule.client = "192.168.1.0/24"
        rule.anonymous_access_allowed = False
        rule.smb_encryption_required = False
        mock_get.side_effect = _by_method(
            {
                "get_policies_smb": Mock(status_code=200, items=[mock_policy]),
                "get_policies_smb_client_rules": Mock(status_code=200, items=[rule]),
            }
        )
        mock_delete.return_value = Mock(status_code=200)
        mock_post.return_value = Mock(status_code=200)

        update_policy(mock_module, mock_array, "2.43", False)

        mock_delete.assert_called_once()
        assert mock_delete.call_args[0][1] == "delete_policies_smb_client_rules"
        assert mock_delete.call_args[1]["names"] == ["smb_policy.1"]
        mock_post.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)


class TestSnapshotRuleModify:
    @staticmethod
    def _module(snap_keep_for):
        mock_module = Mock()
        mock_module.params = {
            "name": "snap_policy",
            "policy": "snapshot",
            "enabled": True,
            "snap_at": None,
            "snap_every": 60,
            "snap_keep_for": snap_keep_for,
            "snap_client_name": "client1",
            "snap_suffix": None,
            "directory": None,
            "context": "",
        }
        mock_module.check_mode = False
        return mock_module

    @staticmethod
    def _responses():
        mock_policy = Mock()
        mock_policy.enabled = True
        rule = Mock()
        rule.name = "snap_policy.1"
        rule.client_name = "client1"
        rule.every = 60 * 60000
        rule.keep_for = 120 * 60000
        return _by_method(
            {
                "get_policies_snapshot": Mock(status_code=200, items=[mock_policy]),
                "get_policies_snapshot_rules": Mock(status_code=200, items=[rule]),
            }
        )

    @patch("plugins.modules.purefa_policy.check_response")
    @patch("plugins.modules.purefa_policy.PolicyrulesnapshotpatchRules")
    @patch("plugins.modules.purefa_policy.patch_with_context")
    @patch("plugins.modules.purefa_policy.post_with_context")
    @patch("plugins.modules.purefa_policy.get_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_existing_snapshot_rule_is_patched(
        self, mock_lv, mock_get, mock_post, mock_patch, mock_patch_rules, mock_check
    ):
        mock_module = self._module(240)
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_get.side_effect = self._responses()
        mock_patch.return_value = Mock(status_code=200)

        update_policy(mock_module, mock_array, "2.38", False)

        mock_post.assert_not_called()
        mock_patch.assert_called_once()
        assert mock_patch.call_args[0][1] == "patch_policies_snapshot_rules"
        assert mock_patch.call_args[1]["names"] == ["snap_policy.1"]
        mock_patch_rules.assert_called_once_with(every=60 * 60000, keep_for=240 * 60000)
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.patch_with_context")
    @patch("plugins.modules.purefa_policy.post_with_context")
    @patch("plugins.modules.purefa_policy.get_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_existing_matching_snapshot_rule_is_noop(
        self, mock_lv, mock_get, mock_post, mock_patch
    ):
        mock_module = self._module(120)
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_get.side_effect = self._responses()

        update_policy(mock_module, mock_array, "2.38", False)

        mock_post.assert_not_called()
        mock_patch.assert_not_called()
        mock_module.exit_json.assert_called_once_with(changed=False)


class TestPasswordPolicyZeroValues:
    @patch("plugins.modules.purefa_policy.check_response")
    @patch("plugins.modules.purefa_policy.patch_with_context")
    @patch("plugins.modules.purefa_policy.get_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyPassword")
    def test_password_history_zero_is_applied(
        self, mock_pwd, mock_lv, mock_get, mock_patch, mock_check
    ):
        mock_module = Mock()
        mock_module.params = {
            "name": "password_policy",
            "policy": "password",
            "enabled": True,
            "enforce_dictionary_check": None,
            "enforce_username_check": None,
            "min_character_groups": None,
            "min_characters_per_group": None,
            "min_password_length": None,
            "min_password_age": None,
            "max_password_age": None,
            "max_login_attempts": None,
            "lockout_duration": None,
            "password_history": 0,
            "directory": None,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_policy = Mock()
        mock_policy.enabled = True
        mock_policy.enforce_dictionary_check = False
        mock_policy.enforce_username_check = False
        mock_policy.min_character_groups = 1
        mock_policy.min_characters_per_group = 1
        mock_policy.min_password_length = 8
        mock_policy.min_password_age = 0
        mock_policy.max_password_age = 0
        mock_policy.max_login_attempts = 5
        mock_policy.lockout_duration = 600000
        mock_policy.password_history = 3
        mock_get.return_value = Mock(status_code=200, items=[mock_policy])
        mock_patch.return_value = Mock(status_code=200)

        update_policy(mock_module, mock_array, "2.38", False)

        mock_patch.assert_called_once()
        assert mock_pwd.call_args[1]["password_history"] == 0
        mock_module.exit_json.assert_called_once_with(changed=True)


class TestQuotaRuleEnforcedUpdate:
    @patch("plugins.modules.purefa_policy.check_response")
    @patch("plugins.modules.purefa_policy.PolicyrulequotapatchRules")
    @patch("plugins.modules.purefa_policy.human_to_bytes", return_value=107374182400)
    @patch("plugins.modules.purefa_policy.patch_with_context")
    @patch("plugins.modules.purefa_policy.get_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_quota_rule_enforced_change_patches_enforced_field(
        self, mock_lv, mock_get, mock_patch, mock_h2b, mock_rules, mock_check
    ):
        mock_module = Mock()
        mock_module.params = {
            "name": "quota_policy",
            "policy": "quota",
            "enabled": True,
            "quota_limit": "100G",
            "quota_enforced": False,
            "quota_notifications": [],
            "rule_name": "quota_policy.1",
            "directory": None,
            "ignore_usage": False,
            "context": "",
        }
        mock_module.check_mode = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_policy = Mock()
        mock_policy.enabled = True
        rule = Mock()
        rule.name = "quota_policy.1"
        rule.enforced = True
        rule.quota_limit = 107374182400
        rule.notifications = ""
        mock_get.side_effect = _by_method(
            {
                "get_policies_quota": Mock(status_code=200, items=[mock_policy]),
                "get_policies_quota_rules": Mock(status_code=200, items=[rule]),
            }
        )
        mock_patch.return_value = Mock(status_code=200)

        update_policy(mock_module, mock_array, "2.38", False)

        mock_patch.assert_called_once()
        mock_rules.assert_called_once_with(
            enforced=False, quota_limit=107374182400, notifications=""
        )
        mock_module.exit_json.assert_called_once_with(changed=True)


class TestUpdateNfsVersionNeedsRules:
    """The policy-level nfs_version PATCH fails on a policy without rules
    ("No rules found in the policy to update"); the first rule carries
    nfs_version itself, so the PATCH only happens once rules exist
    """

    def _module(self):
        mock_module = Mock()
        mock_module.check_mode = False
        mock_module.params = {
            "name": "nfs_policy1",
            "policy": "nfs",
            "enabled": True,
            "context": "",
            "client": None,
            "nfs_access": None,
            "nfs_permission": None,
            "nfs_version": ["nfsv4"],
            "user_mapping": None,
            "security": None,
            "directory": None,
        }
        return mock_module

    def _array(self, rules):
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_policy = Mock()
        mock_policy.enabled = True
        mock_policy.user_mapping_enabled = False
        mock_policy.nfs_version = []
        mock_array.get_policies_nfs.return_value = Mock(
            status_code=200, items=[mock_policy]
        )
        mock_array.get_policies_nfs_client_rules.return_value = Mock(
            status_code=200, items=rules
        )
        mock_array.get_directories_policies_nfs.return_value = Mock(
            status_code=200, items=[]
        )
        mock_array.patch_policies_nfs.return_value = Mock(status_code=200)
        return mock_array

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_no_rules_skips_nfs_version_patch(self, mock_lv):
        mock_module = self._module()
        mock_array = self._array(rules=[])

        update_policy(mock_module, mock_array, "2.38", False)

        mock_array.patch_policies_nfs.assert_not_called()
        mock_module.exit_json.assert_called_once_with(changed=False)

    @patch("plugins.modules.purefa_policy.PolicyNfsPatch")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_with_rules_patches_nfs_version(self, mock_lv, mock_nfs_patch):
        mock_module = self._module()
        rule = Mock()
        rule.client = "*"
        mock_array = self._array(rules=[rule])

        update_policy(mock_module, mock_array, "2.38", False)

        mock_nfs_patch.assert_called_once_with(nfs_version=["nfsv4"])
        mock_array.patch_policies_nfs.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    def test_with_rules_and_matching_version_is_noop(self, mock_lv):
        mock_module = self._module()
        rule = Mock()
        rule.client = "*"
        mock_array = self._array(rules=[rule])
        list(mock_array.get_policies_nfs.return_value.items)[0].nfs_version = ["nfsv4"]

        update_policy(mock_module, mock_array, "2.38", False)

        mock_array.patch_policies_nfs.assert_not_called()
        mock_module.exit_json.assert_called_once_with(changed=False)


# wave 2 size tests
class TestUnreadableQuotaLimitFailsBeforeAnyRequest:
    """quota_limit is validated before the array is contacted, in check mode too"""

    @patch("plugins.modules.purefa_policy.get_array")
    @patch("plugins.modules.purefa_policy.parse_size")
    @patch("plugins.modules.purefa_policy.AnsibleModule")
    def test_validation_precedes_the_login(
        self, mock_ansible_module, mock_parse_size, mock_get_array
    ):
        import pytest
        from plugins.modules.purefa_policy import main

        mock_parse_size.side_effect = SystemExit(1)
        module = MagicMock()
        module.check_mode = True
        params = {"state": "present", "policy": "quota"}
        params["quota_limit"] = "10GB"
        module.params.__getitem__.side_effect = params.get
        module.params.get.side_effect = params.get
        mock_ansible_module.return_value = module

        with pytest.raises(SystemExit):
            main()

        assert mock_parse_size.call_args[0][:2] == (module, "quota_limit")
        mock_get_array.assert_not_called()


# wave 2 policy tests
PASSWORD_PARAMS = {
    "name": "management",
    "policy": "password",
    "enabled": True,
    "enforce_dictionary_check": None,
    "enforce_username_check": None,
    "min_character_groups": None,
    "min_characters_per_group": None,
    "min_password_length": None,
    "min_password_age": None,
    "max_password_age": None,
    "max_login_attempts": None,
    "lockout_duration": None,
    "password_history": None,
    "directory": None,
    "context": "",
}


def _password_policy(**fields):
    """A password policy as the SDK returns it: unset fields raise"""
    base = {
        "enabled": True,
        "enforce_dictionary_check": True,
        "enforce_username_check": True,
        "min_character_groups": 2,
        "min_characters_per_group": 1,
        "min_password_length": 12,
    }
    base.update(fields)
    policy = Mock(spec=list(base))
    for key, value in base.items():
        setattr(policy, key, value)
    return policy


class TestPasswordPolicyFieldsTheArrayLeavesOut:
    """The PATCH was built from all ten fields, with 0 for one not reported

    A policy with no login limit has no max_login_attempts, and 0 is a
    value the SDK model refuses, so any password task ended in a
    validation error before a request was made.
    """

    def _update(self, current, **params):
        module = Mock()
        module.check_mode = False
        module.params = dict(PASSWORD_PARAMS, **params)
        module.fail_json.side_effect = SystemExit(1)
        array = Mock()
        array.get_rest_version.return_value = "2.54"
        with patch("plugins.modules.purefa_policy.check_response"), patch(
            "plugins.modules.purefa_policy.patch_with_context"
        ) as mock_patch, patch(
            "plugins.modules.purefa_policy.get_with_context",
            return_value=Mock(status_code=200, items=[current]),
        ), patch(
            "plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion
        ), patch(
            "plugins.modules.purefa_policy.PolicyPassword"
        ) as mock_model:
            update_policy(module, array, "2.54", False)
        return module, mock_patch, mock_model

    def test_only_the_changed_setting_is_sent(self):
        module, mock_patch, mock_model = self._update(
            _password_policy(), enforce_dictionary_check=False
        )

        mock_model.assert_called_once_with(enforce_dictionary_check=False)
        module.exit_json.assert_called_once_with(changed=True)

    def test_lockout_zero_without_a_lockout_is_no_change(self):
        module, mock_patch, mock_model = self._update(
            _password_policy(), lockout_duration=0
        )

        mock_model.assert_not_called()
        module.exit_json.assert_called_once_with(changed=False)

    def test_age_zero_switches_the_rule_off(self):
        """0 was skipped by a truthiness test"""
        module, mock_patch, mock_model = self._update(
            _password_policy(max_password_age=7776000000, min_password_age=86400000),
            max_password_age=0,
            min_password_age=0,
        )

        mock_model.assert_called_once_with(min_password_age=0, max_password_age=0)

    def test_age_zero_on_a_policy_without_one_is_no_change(self):
        module, mock_patch, mock_model = self._update(
            _password_policy(), max_password_age=0, min_password_age=0
        )

        mock_model.assert_not_called()


class TestPolicyOptionValidation:
    """Checked before the array is contacted"""

    @staticmethod
    def _module(**params):
        module = Mock()
        module.params = params
        module.fail_json.side_effect = SystemExit(1)
        return module

    def test_password_numbers_the_sdk_refuses(self):
        import pytest
        from plugins.modules.purefa_policy import validate_password_options

        for option, value in (
            ("max_login_attempts", 0),
            ("min_password_length", 0),
            ("min_password_length", 101),
            ("min_character_groups", 5),
            ("min_characters_per_group", 0),
            ("password_history", 65),
        ):
            module = self._module(**{option: value})
            with pytest.raises(SystemExit):
                validate_password_options(module)
            assert module.fail_json.call_args[1]["msg"].startswith(option)

    def test_password_numbers_the_sdk_accepts(self):
        from plugins.modules.purefa_policy import validate_password_options

        module = self._module(
            max_login_attempts=1,
            min_password_length=100,
            min_character_groups=0,
            min_characters_per_group=1,
            password_history=0,
        )

        validate_password_options(module)

        module.fail_json.assert_not_called()

    def test_snap_at_forms(self):
        from plugins.modules.purefa_policy import snap_at_hour

        for given, expected in (
            ("15", "3PM"),
            ("0", "12AM"),
            ("12", "12PM"),
            ("23", "11PM"),
            ("3am", "3AM"),
            ("12PM", "12PM"),
            ("08", "8AM"),
        ):
            assert snap_at_hour(self._module(snap_at=given)) == expected

    def test_snap_at_that_is_not_an_hour(self):
        """A value like 0800 was stored as 20:00, and 15 was a ValueError"""
        import pytest
        from plugins.modules.purefa_policy import snap_at_hour

        for given in ("0800", "13PM", "24", "0AM", "noon"):
            module = self._module(snap_at=given)
            with pytest.raises(SystemExit):
                snap_at_hour(module)
            assert given in module.fail_json.call_args[1]["msg"]

    def test_snapshot_rule_needs_its_interval_and_retention(self):
        """It used to create an empty policy and crash on None < None"""
        import pytest
        from plugins.modules.purefa_policy import validate_snapshot_options

        module = self._module(snap_client_name="daily")
        with pytest.raises(SystemExit):
            validate_snapshot_options(module)
        assert "snap_every and snap_keep_for" in module.fail_json.call_args[1]["msg"]

    def test_snapshot_rule_combinations(self):
        import pytest
        from plugins.modules.purefa_policy import validate_snapshot_options

        module = self._module(snap_client_name="daily", snap_every=60, snap_keep_for=30)
        with pytest.raises(SystemExit):
            validate_snapshot_options(module)
        assert "cannot be less than" in module.fail_json.call_args[1]["msg"]

        module = self._module(
            snap_client_name="daily", snap_every=60, snap_keep_for=120, snap_at="3"
        )
        with pytest.raises(SystemExit):
            validate_snapshot_options(module)
        assert "multiple of 1440" in module.fail_json.call_args[1]["msg"]

    def test_snap_at_is_normalised_for_the_rule(self):
        from plugins.modules.purefa_policy import validate_snapshot_options

        module = self._module(
            snap_client_name="daily", snap_every=1440, snap_keep_for=2880, snap_at="15"
        )

        validate_snapshot_options(module)

        assert module.params["snap_at"] == "3PM"
        module.fail_json.assert_not_called()

    def test_rule_patch_needs_a_rest_version_that_has_it(self):
        import pytest
        from plugins.modules.purefa_policy import require_rule_patch

        module = self._module()
        old_client = Mock(spec=["get_policies_nfs_client_rules"])
        with pytest.raises(SystemExit):
            require_rule_patch(
                module,
                old_client,
                "patch_policies_nfs_client_rules",
                "an NFS client rule",
                "6.10.4",
            )
        assert "6.10.4" in module.fail_json.call_args[1]["msg"]

        module = self._module()
        require_rule_patch(
            module, Mock(), "patch_policies_nfs_client_rules", "a rule", "6.10.4"
        )
        module.fail_json.assert_not_called()


class TestPolicyDispatch:
    """What main() decides from the policy the array already has"""

    def _run(self, params, status=200, policy_type="nfs", check_mode=True):
        values = {
            "state": "present",
            "policy": "nfs",
            "name": "policy1",
            "enabled": True,
            "context": "",
        }
        values.update(params)
        module = MagicMock()
        module.check_mode = check_mode
        module.params.__getitem__.side_effect = values.get
        module.params.get.side_effect = values.get
        module.fail_json.side_effect = SystemExit(1)
        module.exit_json.side_effect = SystemExit(0)
        existing = Mock()
        existing.policy_type = policy_type
        array = Mock()
        array.get_rest_version.return_value = "2.54"
        array.get_policies.return_value = Mock(status_code=status, items=[existing])
        names = ("create_policy", "update_policy", "delete_policy", "rename_policy")
        patches = [
            patch("plugins.modules.purefa_policy.AnsibleModule", return_value=module),
            patch("plugins.modules.purefa_policy.get_array", return_value=array),
            patch("plugins.modules.purefa_policy.HAS_PURESTORAGE", True),
            patch(
                "plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion
            ),
        ] + [patch("plugins.modules.purefa_policy." + name) for name in names]
        started = [item.start() for item in patches]
        try:
            main()
        except SystemExit:
            pass
        finally:
            for item in patches:
                item.stop()
        return module, dict(zip(names, started[4:]))

    def test_policy_of_another_type_fails_once(self):
        """nfs and quota used to crash on the answer of the typed read"""
        for wanted in ("nfs", "quota", "smb"):
            module, calls = self._run({"policy": wanted}, policy_type="snapshot")

            message = module.fail_json.call_args[1]["msg"]
            assert "is a snapshot policy, not a %s policy" % wanted in message
            calls["update_policy"].assert_not_called()

    def test_policy_of_the_same_type_is_updated(self):
        module, calls = self._run({"policy": "nfs"}, policy_type="nfs")

        module.fail_json.assert_not_called()
        calls["update_policy"].assert_called_once()

    def test_password_policy_cannot_be_deleted(self):
        """Check mode reported changed; a real run fell into the quota delete"""
        module, calls = self._run(
            {"policy": "password", "state": "absent"}, policy_type="password"
        )

        module.exit_json.assert_called_once_with(changed=False)
        module.warn.assert_called_once()
        calls["delete_policy"].assert_not_called()

    def test_password_policy_cannot_be_created_or_renamed(self):
        module, calls = self._run({"policy": "password"}, status=400)
        assert "creation" in module.fail_json.call_args[1]["msg"]
        calls["create_policy"].assert_not_called()

        module, calls = self._run(
            {"policy": "password", "rename": "new-name"}, policy_type="password"
        )
        assert "rename" in module.fail_json.call_args[1]["msg"]
        calls["rename_policy"].assert_not_called()


class TestQuotaRuleCheckMode:
    """A quota rule named by rule_name is not modified in check mode"""

    @patch("plugins.modules.purefa_policy.check_response")
    @patch("plugins.modules.purefa_policy.patch_with_context")
    @patch("plugins.modules.purefa_policy.get_with_context")
    @patch("plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion)
    @patch("plugins.modules.purefa_policy.PolicyRuleQuotaPatch")
    @patch("plugins.modules.purefa_policy.PolicyrulequotapatchRules")
    @patch("plugins.modules.purefa_policy.human_to_bytes")
    def test_rule_modify_in_check_mode(
        self,
        mock_human,
        mock_rules,
        mock_rule_patch,
        mock_lv,
        mock_get,
        mock_patch,
        mock_check,
    ):
        mock_human.return_value = 200 * 1024 * 1024 * 1024

        mock_module = Mock()
        mock_module.params = {
            "name": "quota_policy",
            "policy": "quota",
            "enabled": True,
            "quota_limit": "200G",
            "quota_enforced": True,
            "quota_notifications": ["none"],
            "directory": None,
            "ignore_usage": False,
            "rule_name": "rule1",
            "context": "",
        }
        mock_module.check_mode = True
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        mock_policy = Mock()
        mock_policy.enabled = True
        mock_rule_item = Mock()
        mock_rule_item.name = "rule1"
        mock_rule_item.quota_limit = 100 * 1024 * 1024 * 1024
        mock_rule_item.enforced = True
        mock_rule_item.notifications = "none"
        mock_get.side_effect = [
            Mock(status_code=200, items=[mock_policy]),
            Mock(status_code=200, items=[mock_rule_item]),
            Mock(status_code=200, items=[mock_rule_item]),
        ]

        update_policy(mock_module, mock_array, "2.38", False)

        mock_patch.assert_not_called()
        mock_module.exit_json.assert_called_once_with(changed=True)


class TestNfsPolicyWideOptions:
    """nfs_version and security are settings of the whole NFS policy"""

    def _update(self, module, rules, check_mode=False):
        module.check_mode = check_mode
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        with patch("plugins.modules.purefa_policy.get_with_context") as mock_get, patch(
            "plugins.modules.purefa_policy.patch_with_context",
            return_value=Mock(status_code=200),
        ) as mock_patch, patch(
            "plugins.modules.purefa_policy.post_with_context",
            return_value=Mock(status_code=200),
        ) as mock_post, patch(
            "plugins.modules.purefa_policy.PolicyNfsPatch"
        ) as mock_nfs_patch, patch(
            "plugins.modules.purefa_policy.PolicyrulenfsclientpostRules"
        ) as mock_post_rules, patch(
            "plugins.modules.purefa_policy.check_response"
        ), patch(
            "plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion
        ):
            mock_get.side_effect = _by_method(
                {
                    "get_policies_nfs": Mock(status_code=200, items=[_nfs_policy()]),
                    "get_policies_nfs_client_rules": Mock(status_code=200, items=rules),
                }
            )
            update_policy(module, mock_array, "2.38", True)
        return mock_patch, mock_post, mock_nfs_patch, mock_post_rules

    def test_security_without_client_is_set_on_the_policy(self):
        module = _nfs_module(client=None, nfs_version=None, security=["auth_sys"])

        mock_patch, mock_post, mock_nfs_patch, _rules = self._update(
            module, [_nfs_rule(), _nfs_rule(name="nfs_policy.2", client="10.0.0.2")]
        )

        mock_nfs_patch.assert_called_once_with(security=["auth_sys"])
        mock_patch.assert_called_once()
        assert mock_patch.call_args[0][1] == "patch_policies_nfs"
        mock_post.assert_not_called()
        module.exit_json.assert_called_once_with(changed=True)

    def test_security_change_in_check_mode(self):
        module = _nfs_module(client=None, nfs_version=None, security=["auth_sys"])

        mock_patch, _post, _nfs_patch, _rules = self._update(
            module, [_nfs_rule()], check_mode=True
        )

        mock_patch.assert_not_called()
        module.exit_json.assert_called_once_with(changed=True)

    def test_same_security_is_no_change(self):
        module = _nfs_module(client=None, nfs_version=None, security=["krb5"])

        mock_patch, _post, _nfs_patch, _rules = self._update(module, [_nfs_rule()])

        mock_patch.assert_not_called()
        module.exit_json.assert_called_once_with(changed=False)

    def test_security_with_client_is_set_on_the_policy_not_the_rule(self):
        module = _nfs_module(security=["krb5", "krb5i"])

        mock_patch, mock_post, mock_nfs_patch, _rules = self._update(
            module, [_nfs_rule(), _nfs_rule(name="nfs_policy.2", client="10.0.0.2")]
        )

        mock_nfs_patch.assert_called_once_with(security=["krb5", "krb5i"])
        mock_patch.assert_called_once()
        assert mock_patch.call_args[0][1] == "patch_policies_nfs"
        mock_post.assert_not_called()
        module.exit_json.assert_called_once_with(changed=True)

    def test_security_on_a_policy_without_rules_waits_for_the_first_rule(self):
        module = _nfs_module(client=None, nfs_version=None, security=["auth_sys"])

        mock_patch, mock_post, _nfs_patch, _rules = self._update(module, [])

        mock_patch.assert_not_called()
        mock_post.assert_not_called()
        module.exit_json.assert_called_once_with(changed=False)

    def test_new_rule_takes_the_version_and_security_of_the_policy(self):
        module = _nfs_module(client="10.0.0.2", nfs_version=None, security=None)

        mock_patch, mock_post, _nfs_patch, mock_post_rules = self._update(
            module, [_nfs_rule()]
        )

        mock_patch.assert_not_called()
        mock_post.assert_called_once()
        sent = mock_post_rules.call_args.kwargs
        assert sent["client"] == "10.0.0.2"
        assert sent["nfs_version"] == ["nfsv4"]
        assert sent["security"] == ["krb5"]
        module.exit_json.assert_called_once_with(changed=True)

    def test_new_rule_with_a_new_security_changes_the_policy_first(self):
        module = _nfs_module(client="10.0.0.2", nfs_version=None, security=["auth_sys"])

        mock_patch, mock_post, mock_nfs_patch, mock_post_rules = self._update(
            module, [_nfs_rule()]
        )

        mock_nfs_patch.assert_called_once_with(security=["auth_sys"])
        sent = mock_post_rules.call_args.kwargs
        assert sent["nfs_version"] == ["nfsv4"]
        assert sent["security"] == ["auth_sys"]
        mock_post.assert_called_once()


class TestCreateNfsPolicySecurityNeedsARule:
    """At creation the security PATCH is sent only when a rule was created"""

    def _create(self, client):
        mock_module = Mock()
        mock_module.check_mode = False
        mock_module.params = {
            "name": "nfs_policy1",
            "policy": "nfs",
            "enabled": True,
            "context": "",
            "client": client,
            "nfs_access": "root-squash",
            "nfs_permission": "rw",
            "anongid": "65534",
            "anonuid": "65534",
            "user_mapping": True,
            "nfs_version": None,
            "security": ["krb5"],
        }
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        with patch(
            "plugins.modules.purefa_policy.post_with_context",
            return_value=Mock(status_code=200),
        ), patch(
            "plugins.modules.purefa_policy.patch_with_context",
            return_value=Mock(status_code=200),
        ), patch(
            "plugins.modules.purefa_policy.PolicyNfsPatch"
        ) as mock_nfs_patch, patch(
            "plugins.modules.purefa_policy.check_response"
        ), patch(
            "plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion
        ):
            create_policy(mock_module, mock_array, False)
        sent = [call.kwargs for call in mock_nfs_patch.call_args_list]
        return mock_module, sent

    def test_no_client_no_security_patch(self):
        module, sent = self._create(None)

        assert {"security": ["krb5"]} not in sent
        module.exit_json.assert_called_once_with(changed=True)

    def test_with_client_security_is_set(self):
        module, sent = self._create("10.0.0.1")

        assert {"security": ["krb5"]} in sent
        module.exit_json.assert_called_once_with(changed=True)


def _quota_module(**overrides):
    mock_module = Mock()
    mock_module.check_mode = False
    mock_module.params = {
        "name": "quota_policy",
        "policy": "quota",
        "enabled": True,
        "context": "",
        "quota_limit": "10G",
        "quota_enforced": True,
        "quota_notifications": [],
        "directory": None,
        "ignore_usage": False,
        "rule_name": None,
    }
    mock_module.params.update(overrides)
    return mock_module


def _quota_rule(name, limit_gib, enforced=True, notifications="none"):
    rule = Mock()
    rule.name = name
    rule.quota_limit = limit_gib * 1024**3
    rule.enforced = enforced
    rule.notifications = notifications
    return rule


class TestQuotaRuleRemoval:
    """A rule with no notification target is stored as "none"; removal by name"""

    def _delete(self, module, rules):
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        with patch(
            "plugins.modules.purefa_policy.get_with_context",
            return_value=Mock(status_code=200, items=rules),
        ), patch(
            "plugins.modules.purefa_policy.delete_with_context",
            return_value=Mock(status_code=200),
        ) as mock_delete, patch(
            "plugins.modules.purefa_policy.human_to_bytes", return_value=10 * 1024**3
        ), patch(
            "plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion
        ):
            delete_policy(module, mock_array)
        return mock_delete

    def test_rule_without_notifications_is_removed(self):
        module = _quota_module()

        mock_delete = self._delete(
            module, [_quota_rule("r_1", 10), _quota_rule("r_2", 5, enforced=False)]
        )

        mock_delete.assert_called_once()
        assert mock_delete.call_args[0][1] == "delete_policies_quota_rules"
        assert mock_delete.call_args[1]["names"] == ["r_1"]
        module.exit_json.assert_called_once_with(changed=True)

    def test_rule_with_targets_needs_the_same_targets(self):
        module = _quota_module()

        mock_delete = self._delete(
            module, [_quota_rule("r_1", 10, notifications="user")]
        )

        mock_delete.assert_not_called()
        module.exit_json.assert_called_once_with(changed=False)

    def test_rule_with_targets_is_removed_when_they_are_given(self):
        module = _quota_module(quota_notifications=["user", "group"])

        mock_delete = self._delete(
            module, [_quota_rule("r_1", 10, notifications="user,group")]
        )

        mock_delete.assert_called_once()
        module.exit_json.assert_called_once_with(changed=True)

    def test_removal_by_rule_name(self):
        module = _quota_module(quota_limit=None, rule_name="r_2")

        mock_delete = self._delete(
            module,
            [
                _quota_rule("r_1", 10),
                _quota_rule("r_2", 5, enforced=False, notifications="user"),
            ],
        )

        # the named rule only, and never the policy itself
        mock_delete.assert_called_once()
        assert mock_delete.call_args[0][1] == "delete_policies_quota_rules"
        assert mock_delete.call_args[1]["names"] == ["r_2"]
        module.exit_json.assert_called_once_with(changed=True)

    def test_removal_by_a_rule_name_that_is_gone(self):
        module = _quota_module(quota_limit=None, rule_name="r_9")

        mock_delete = self._delete(module, [_quota_rule("r_1", 10)])

        mock_delete.assert_not_called()
        module.exit_json.assert_called_once_with(changed=False)


class TestQuotaRuleNotificationsString:
    """An omitted or empty quota_notifications is stored as none"""

    def _add(self, notifications, rules):
        module = _quota_module(quota_notifications=notifications)
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        policy = Mock()
        policy.enabled = True
        with patch("plugins.modules.purefa_policy.get_with_context") as mock_get, patch(
            "plugins.modules.purefa_policy.post_with_context",
            return_value=Mock(status_code=200),
        ) as mock_post, patch(
            "plugins.modules.purefa_policy.PolicyrulequotapostRules"
        ) as mock_rules, patch(
            "plugins.modules.purefa_policy.check_response"
        ), patch(
            "plugins.modules.purefa_policy.human_to_bytes", return_value=10 * 1024**3
        ), patch(
            "plugins.modules.purefa_policy.LooseVersion", side_effect=LooseVersion
        ):
            mock_get.side_effect = _by_method(
                {
                    "get_policies_quota": Mock(status_code=200, items=[policy]),
                    "get_policies_quota_rules": Mock(status_code=200, items=rules),
                    "get_policies_quota_members": Mock(status_code=200, items=[]),
                    "get_directories_policies_quota": Mock(status_code=200, items=[]),
                }
            )
            update_policy(module, mock_array, "2.38", False)
        return module, mock_post, mock_rules

    def test_first_rule_without_targets_is_sent_as_none(self):
        module, mock_post, mock_rules = self._add([], [])

        mock_post.assert_called_once()
        assert mock_rules.call_args.kwargs["notifications"] == "none"
        module.exit_json.assert_called_once_with(changed=True)

    def test_existing_rule_without_targets_is_matched(self):
        module, mock_post, _rules = self._add(None, [_quota_rule("r_1", 10)])

        mock_post.assert_not_called()
        module.exit_json.assert_called_once_with(changed=False)

    def test_none_among_targets_means_none(self):
        module, mock_post, _rules = self._add(
            ["user", "none"], [_quota_rule("r_1", 10)]
        )

        mock_post.assert_not_called()
        module.exit_json.assert_called_once_with(changed=False)
