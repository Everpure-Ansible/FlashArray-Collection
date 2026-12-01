# Copyright: (c) 2026, Everpure Ansible Team <pure-ansible-team@everpuredata.com>
# GNU General Public License v3.0+ (see COPYING.GPLv3 or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Unit tests for purefa_connect module."""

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

from plugins.modules.purefa_connect import (
    _lookup,
    _check_connected,
    break_connection,
    update_connection,
)


class TestLookup:
    """Test cases for _lookup function"""

    @patch("plugins.modules.purefa_connect.socket")
    def test_lookup_success(self, mock_socket):
        """Test _lookup returns shortname and fqdn"""
        mock_socket.getnameinfo.return_value = ("host.example.com", "")

        shortname, fqdn = _lookup("192.168.1.1")

        assert shortname == "host"
        assert fqdn == "host.example.com"


class TestCheckConnected:
    """Test cases for _check_connected function"""

    @patch("plugins.modules.purefa_connect.get_with_context")
    def test_check_connected_not_connected(self, mock_get_with_context):
        """Test _check_connected returns None when not connected"""
        mock_module = Mock()
        mock_module.params = {
            "target_url": "array2",
            "target_api": "api-token",
            "context": "",
        }
        mock_array = Mock()
        mock_get_with_context.return_value = Mock(status_code=200, items=[])

        result = _check_connected(mock_module, mock_array)

        assert result is None

    @patch("plugins.modules.purefa_connect.get_with_context")
    def test_check_connected_found(self, mock_get_with_context):
        """Test _check_connected returns connection when found"""
        mock_module = Mock()
        mock_module.params = {
            "target_url": "192.168.1.100",
            "target_api": "api-token",
            "context": "",
        }
        mock_array = Mock()
        mock_conn = Mock()
        mock_conn.name = "array2"
        mock_conn.management_address = "192.168.1.100"
        mock_conn.status = "connected"
        mock_get_with_context.return_value = Mock(status_code=200, items=[mock_conn])

        result = _check_connected(mock_module, mock_array)

        assert result == mock_conn

    @patch("plugins.modules.purefa_connect.get_with_context")
    def test_check_connected_skips_fleet_management_peer(self, mock_get_with_context):
        """A fleet-management connection to the same peer shares the address

        Seen on hardware: check mode reported changed=True for an existing,
        connected sync-replication connection because the fleet entry was
        matched first and its type differed from the request.
        """
        mock_module = Mock()
        mock_module.params = {
            "target_url": "192.168.1.100",
            "target_api": "api-token",
            "context": "",
        }
        mock_array = Mock()
        fleet_conn = Mock()
        fleet_conn.name = "array2"
        fleet_conn.management_address = "192.168.1.100"
        fleet_conn.status = "connected"
        fleet_conn.type = "fleet-management"
        sync_conn = Mock()
        sync_conn.name = "array2"
        sync_conn.management_address = "192.168.1.100"
        sync_conn.status = "connected"
        sync_conn.type = "sync-replication"
        mock_get_with_context.return_value = Mock(
            status_code=200, items=[fleet_conn, sync_conn]
        )

        result = _check_connected(mock_module, mock_array)

        assert result is sync_conn

    @patch("plugins.modules.purefa_connect.get_with_context")
    def test_check_connected_only_fleet_management_is_not_connected(
        self, mock_get_with_context
    ):
        mock_module = Mock()
        mock_module.params = {
            "target_url": "192.168.1.100",
            "target_api": "api-token",
            "context": "",
        }
        mock_array = Mock()
        fleet_conn = Mock()
        fleet_conn.management_address = "192.168.1.100"
        fleet_conn.type = "fleet-management"
        mock_get_with_context.return_value = Mock(status_code=200, items=[fleet_conn])

        assert _check_connected(mock_module, mock_array) is None

    @patch("plugins.modules.purefa_connect._lookup")
    @patch("plugins.modules.purefa_connect.get_with_context")
    def test_check_connected_matches_resolved_name(
        self, mock_get_with_context, mock_lookup
    ):
        """The reverse-DNS names are compared individually, not as a tuple"""
        mock_module = Mock()
        mock_module.params = {
            "target_url": "192.168.1.100",
            "target_api": "api-token",
            "context": "",
        }
        mock_lookup.return_value = ("array2", "array2.example.com")
        mock_array = Mock()
        mock_conn = Mock()
        mock_conn.management_address = "array2.example.com"
        mock_conn.type = "async-replication"
        mock_get_with_context.return_value = Mock(status_code=200, items=[mock_conn])

        assert _check_connected(mock_module, mock_array) is mock_conn

    @patch("plugins.modules.purefa_connect._lookup")
    @patch("plugins.modules.purefa_connect.get_with_context")
    def test_check_connected_survives_failed_lookup(
        self, mock_get_with_context, mock_lookup
    ):
        mock_module = Mock()
        mock_module.params = {
            "target_url": "192.168.1.100",
            "target_api": "api-token",
            "context": "",
        }
        mock_lookup.side_effect = OSError("no reverse record")
        mock_array = Mock()
        mock_conn = Mock()
        mock_conn.management_address = "192.168.1.100"
        mock_conn.type = "async-replication"
        mock_get_with_context.return_value = Mock(status_code=200, items=[mock_conn])

        assert _check_connected(mock_module, mock_array) is mock_conn


class TestBreakConnection:
    """Test cases for break_connection function"""

    @patch("plugins.modules.purefa_connect.get_with_context")
    def test_break_connection_check_mode(self, mock_get_with_context):
        """Test break_connection in check mode"""
        mock_module = Mock()
        mock_module.check_mode = True
        mock_module.params = {"context": ""}
        mock_array = Mock()
        mock_local = Mock()
        mock_local.name = "local-array"
        mock_get_with_context.return_value = Mock(items=[mock_local])
        mock_target = Mock()
        mock_target.name = "target-array"
        mock_target.management_address = "192.168.1.1"

        break_connection(mock_module, mock_array, mock_target)

        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_connect.check_response")
    @patch("plugins.modules.purefa_connect.delete_with_context")
    @patch("plugins.modules.purefa_connect.get_with_context")
    def test_break_connection_success(
        self, mock_get_with_context, mock_delete_with_context, mock_check_response
    ):
        """Test break_connection successfully breaks connection"""
        mock_module = Mock()
        mock_module.check_mode = False
        mock_module.params = {"context": ""}
        mock_array = Mock()
        mock_local = Mock()
        mock_local.name = "local-array"
        mock_get_with_context.return_value = Mock(items=[mock_local])
        mock_delete_with_context.return_value = Mock(status_code=200)
        mock_target = Mock()
        mock_target.name = "target-array"
        mock_target.management_address = "192.168.1.1"

        break_connection(mock_module, mock_array, mock_target)

        mock_delete_with_context.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_connect.get_with_context")
    def test_break_connection_wrong_array(self, mock_get_with_context):
        """Test break_connection fails when called from wrong array"""
        mock_module = Mock()
        mock_module.check_mode = False
        mock_module.params = {"context": ""}
        mock_array = Mock()
        mock_local = Mock()
        mock_local.name = "local-array"
        mock_get_with_context.return_value = Mock(items=[mock_local])
        mock_target = Mock()
        mock_target.name = "target-array"
        mock_target.management_address = None  # No management address

        break_connection(mock_module, mock_array, mock_target)

        mock_module.fail_json.assert_called_once()


class TestUpdateConnection:
    """Test cases for update_connection function"""

    @patch("plugins.modules.purefa_connect.get_with_context")
    def test_update_connection_renew_key_check_mode(self, mock_get_with_context):
        """Test update_connection with renew_key in check mode"""
        import pytest

        mock_module = Mock()
        mock_module.check_mode = True
        mock_module.exit_json.side_effect = SystemExit(0)  # Stop at first exit_json
        mock_module.params = {
            "context": "",
            "renew_key": True,
            "refresh": False,
            "encrypted": False,
            "connection": "sync-replication",
            "target_url": "192.168.1.100",
            "target_api": "api-token",
        }
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_local = Mock()
        mock_local.name = "local-array"
        mock_get_with_context.return_value = Mock(items=[mock_local])
        mock_target = Mock()
        mock_target.name = "target-array"

        with pytest.raises(SystemExit):
            update_connection(mock_module, mock_array, mock_target)

        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_connect.check_response")
    @patch("plugins.modules.purefa_connect.patch_with_context")
    @patch("plugins.modules.purefa_connect.get_with_context")
    def test_update_connection_renew_key_success(
        self, mock_get_with_context, mock_patch_with_context, mock_check_response
    ):
        """Test update_connection with renew_key successfully renews"""
        import pytest

        mock_module = Mock()
        mock_module.check_mode = False
        mock_module.exit_json.side_effect = SystemExit(0)
        mock_module.params = {
            "context": "",
            "renew_key": True,
            "refresh": False,
            "encrypted": False,
            "connection": "sync-replication",
            "target_url": "192.168.1.100",
            "target_api": "api-token",
        }
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_local = Mock()
        mock_local.name = "local-array"
        mock_get_with_context.return_value = Mock(items=[mock_local])
        mock_patch_with_context.return_value = Mock(status_code=200)
        mock_target = Mock()
        mock_target.name = "target-array"

        with pytest.raises(SystemExit):
            update_connection(mock_module, mock_array, mock_target)

        mock_patch_with_context.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_connect.check_response")
    @patch("plugins.modules.purefa_connect.patch_with_context")
    @patch("plugins.modules.purefa_connect.get_with_context")
    def test_update_connection_refresh_success(
        self, mock_get_with_context, mock_patch_with_context, mock_check_response
    ):
        """Test update_connection with refresh successfully refreshes"""
        import pytest

        mock_module = Mock()
        mock_module.check_mode = False
        mock_module.exit_json.side_effect = SystemExit(0)
        mock_module.params = {
            "context": "",
            "renew_key": False,
            "refresh": True,
            "encrypted": False,
            "connection": "sync-replication",
            "target_url": "192.168.1.100",
            "target_api": "api-token",
        }
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_local = Mock()
        mock_local.name = "local-array"
        mock_get_with_context.return_value = Mock(items=[mock_local])
        mock_patch_with_context.return_value = Mock(status_code=200)
        mock_target = Mock()
        mock_target.name = "target-array"

        with pytest.raises(SystemExit):
            update_connection(mock_module, mock_array, mock_target)

        mock_patch_with_context.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)


class TestCreateConnection:
    """Test cases for create_connection function"""

    @patch("plugins.modules.purefa_connect.Client")
    def test_create_connection_check_mode(self, mock_client):
        """Test create_connection in check mode"""
        from plugins.modules.purefa_connect import create_connection

        mock_module = Mock()
        mock_module.check_mode = True
        mock_module.params = {
            "context": "",
            "target_url": "192.168.1.100",
            "target_api": "api-token",
            "connection": "async",
            "transport": "ip",
            "encrypted": False,
        }
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        # Mock remote system connection key
        mock_remote = Mock()
        mock_remote.get_array_connections_connection_key.return_value = Mock(
            items=[Mock(connection_key="conn-key-123")]
        )
        mock_client.return_value = mock_remote

        create_connection(mock_module, mock_array)

        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_connect.Client")
    @patch("plugins.modules.purefa_connect.check_response")
    @patch("plugins.modules.purefa_connect.post_with_context")
    def test_create_connection_success(
        self, mock_post_with_context, mock_check_response, mock_client
    ):
        """Test create_connection successfully creates connection"""
        from plugins.modules.purefa_connect import create_connection

        mock_module = Mock()
        mock_module.check_mode = False
        mock_module.params = {
            "context": "",
            "target_url": "192.168.1.100",
            "target_api": "api-token",
            "connection": "async",
            "transport": "ip",
            "encrypted": False,
        }
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_post_with_context.return_value = Mock(status_code=200)

        # Mock remote system connection key
        mock_remote = Mock()
        mock_remote.get_array_connections_connection_key.return_value = Mock(
            items=[Mock(connection_key="conn-key-123")]
        )
        mock_client.return_value = mock_remote

        create_connection(mock_module, mock_array)

        mock_post_with_context.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)

    @patch("plugins.modules.purefa_connect.Client")
    @patch("plugins.modules.purefa_connect.check_response")
    @patch("plugins.modules.purefa_connect.post_with_context")
    def test_create_connection_encrypted(
        self, mock_post_with_context, mock_check_response, mock_client
    ):
        """Test create_connection with encryption"""
        from plugins.modules.purefa_connect import create_connection

        mock_module = Mock()
        mock_module.check_mode = False
        mock_module.params = {
            "context": "",
            "target_url": "[::1]",  # IPv6 address with brackets
            "target_api": "api-token",
            "connection": "sync",
            "transport": "ip",
            "encrypted": True,
        }
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.30"  # Before ENCRYPT_VERSION
        mock_post_with_context.return_value = Mock(status_code=200)

        # Mock remote system connection key
        mock_remote = Mock()
        mock_remote.get_array_connections_connection_key.return_value = Mock(
            items=[Mock(connection_key="conn-key-123")]
        )
        mock_client.return_value = mock_remote

        create_connection(mock_module, mock_array)

        mock_post_with_context.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)


class TestEncryptionVersionGate:
    """encrypted is honoured from REST 2.33 on, not only up to it"""

    def _params(self):
        return {
            "context": "",
            "target_url": "192.168.1.100",
            "target_api": "api-token",
            "connection": "async",
            "transport": "ip",
            "encrypted": True,
        }

    @patch("plugins.modules.purefa_connect.ArrayConnectionPost")
    @patch("plugins.modules.purefa_connect.Client")
    @patch("plugins.modules.purefa_connect.check_response")
    @patch("plugins.modules.purefa_connect.post_with_context")
    def test_create_sends_encryption_on_current_rest(
        self, mock_post_with_context, mock_check_response, mock_client, mock_post_model
    ):
        from plugins.modules.purefa_connect import create_connection

        mock_module = Mock()
        mock_module.check_mode = False
        mock_module.params = self._params()
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.54"
        mock_post_with_context.return_value = Mock(status_code=200)
        mock_remote = Mock()
        mock_remote.get_array_connections_connection_key.return_value = Mock(
            items=[Mock(connection_key="conn-key-123")]
        )
        mock_client.return_value = mock_remote

        create_connection(mock_module, mock_array)

        assert mock_post_model.call_args.kwargs["encryption"] == "encrypted"

    @patch("plugins.modules.purefa_connect.ArrayConnectionPost")
    @patch("plugins.modules.purefa_connect.Client")
    @patch("plugins.modules.purefa_connect.check_response")
    @patch("plugins.modules.purefa_connect.post_with_context")
    def test_create_omits_encryption_before_2_33(
        self, mock_post_with_context, mock_check_response, mock_client, mock_post_model
    ):
        from plugins.modules.purefa_connect import create_connection

        mock_module = Mock()
        mock_module.check_mode = False
        mock_module.params = self._params()
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.30"
        mock_post_with_context.return_value = Mock(status_code=200)
        mock_remote = Mock()
        mock_remote.get_array_connections_connection_key.return_value = Mock(
            items=[Mock(connection_key="conn-key-123")]
        )
        mock_client.return_value = mock_remote

        create_connection(mock_module, mock_array)

        assert "encryption" not in mock_post_model.call_args.kwargs

    @patch("plugins.modules.purefa_connect.Client")
    @patch("plugins.modules.purefa_connect.check_response")
    @patch("plugins.modules.purefa_connect.patch_with_context")
    @patch("plugins.modules.purefa_connect.get_with_context")
    def test_update_reconciles_encryption_on_current_rest(
        self, mock_get_with_context, mock_patch_with_context, mock_check, mock_client
    ):
        import pytest

        mock_module = Mock()
        mock_module.check_mode = False
        mock_module.exit_json.side_effect = SystemExit(0)
        mock_module.params = {
            "context": "",
            "renew_key": False,
            "refresh": False,
            "encrypted": True,
            "connection": "async-replication",
            "target_url": "192.168.1.100",
            "target_api": "api-token",
        }
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.54"
        mock_local = Mock()
        mock_local.name = "local-array"
        mock_get_with_context.return_value = Mock(items=[mock_local])
        mock_patch_with_context.return_value = Mock(status_code=200)
        mock_remote = Mock()
        mock_remote.get_array_connections_connection_key.return_value = Mock(
            items=[Mock(connection_key="conn-key-123")]
        )
        mock_client.return_value = mock_remote
        mock_target = Mock()
        mock_target.name = "target-array"
        mock_target.encryption = "unencrypted"
        mock_target.type = "async-replication"

        with pytest.raises(SystemExit):
            update_connection(mock_module, mock_array, mock_target)

        mock_patch_with_context.assert_called_once()
        mock_module.exit_json.assert_called_once_with(changed=True)


class TestSecretOptions:
    """Options that carry a secret are never logged"""

    @patch("plugins.modules.purefa_connect.purefa_argument_spec")
    @patch("plugins.modules.purefa_connect.AnsibleModule")
    def test_target_api_is_no_log(self, mock_ansible_module, mock_argument_spec):
        """target_api is declared no_log in the argument spec"""
        import pytest
        from plugins.modules.purefa_connect import main

        mock_argument_spec.return_value = {}
        mock_ansible_module.side_effect = SystemExit(0)

        with pytest.raises(SystemExit):
            main()

        argument_spec = mock_ansible_module.call_args[0][0]
        assert argument_spec["target_api"]["no_log"] is True

    @patch("plugins.modules.purefa_connect.get_tls_arguments")
    @patch("plugins.modules.purefa_connect.Client")
    @patch("plugins.modules.purefa_connect.check_response")
    @patch("plugins.modules.purefa_connect.patch_with_context")
    @patch("plugins.modules.purefa_connect.get_with_context")
    def test_target_login_carries_the_tls_settings(
        self,
        mock_get_with_context,
        mock_patch_with_context,
        mock_check,
        mock_client,
        mock_tls,
    ):
        """The target array token is sent over the connection the task asked for"""
        import pytest

        mock_tls.return_value = {"configuration": "verified"}
        mock_module = Mock()
        mock_module.check_mode = True
        mock_module.exit_json.side_effect = SystemExit(0)
        mock_module.params = {
            "context": "",
            "renew_key": False,
            "refresh": False,
            "encrypted": True,
            "connection": "async-replication",
            "target_url": "192.168.1.100",
            "target_api": "api-token",
        }
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.54"
        mock_local = Mock()
        mock_local.name = "local-array"
        mock_get_with_context.return_value = Mock(items=[mock_local])
        mock_client.return_value.get_array_connections_connection_key.return_value = (
            Mock(items=[Mock(connection_key="conn-key-123")])
        )
        mock_target = Mock()
        mock_target.name = "target-array"
        mock_target.encryption = "unencrypted"
        mock_target.type = "async-replication"

        with pytest.raises(SystemExit):
            update_connection(mock_module, mock_array, mock_target)

        mock_tls.assert_called_once_with(mock_module)
        assert mock_client.call_args[1]["configuration"] == "verified"
