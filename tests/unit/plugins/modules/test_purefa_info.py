# Copyright: (c) 2026, Everpure Ansible Team <pure-ansible-team@everpuredata.com>
# GNU General Public License v3.0+ (see COPYING.GPLv3 or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Unit tests for purefa_info module."""

from __future__ import absolute_import, division, print_function

__metaclass__ = type

import sys
from unittest.mock import Mock, patch, MagicMock
from packaging.version import Version as LooseVersion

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
# Provide real LooseVersion to avoid MagicMock comparison issues
mock_version_module = MagicMock()
mock_version_module.LooseVersion = LooseVersion
sys.modules["ansible_collections.everpure.flasharray.plugins.module_utils.version"] = (
    mock_version_module
)

from plugins.modules.purefa_info import (
    main,
    _is_cbs,
    _pgroup_snaps_dict,
    _pgroup_snapshots_by_name,
    _directory_exports_by_name,
    _saml2sso_dict,
    _priority_adjustment,
    _items,
    generate_default_dict,
    generate_perf_dict,
    generate_admin_dict,
    generate_subnet_dict,
    generate_network_dict,
    generate_capacity_dict,
    generate_snap_dict,
    generate_del_snap_dict,
    generate_del_vol_dict,
    generate_vol_dict,
    generate_host_dict,
    generate_del_pgroups_dict,
    generate_pgroups_dict,
    generate_rl_dict,
    generate_del_pods_dict,
    generate_pods_dict,
    generate_conn_array_dict,
    generate_apps_dict,
    generate_vgroups_dict,
    generate_del_vgroups_dict,
    generate_certs_dict,
    generate_kmip_dict,
    generate_nfs_offload_dict,
    generate_s3_offload_dict,
    generate_azure_offload_dict,
    generate_google_offload_dict,
    generate_hgroups_dict,
    generate_interfaces_dict,
    generate_vm_dict,
    generate_alerts_dict,
    generate_vmsnap_dict,
    generate_subs_dict,
    generate_fleet_dict,
    generate_tgroups_dict,
    generate_preset_dict,
    generate_workload_dict,
    generate_realms_dict,
    generate_config_dict,
    generate_filesystems_dict,
    generate_pgsnaps_dict,
    generate_dir_snaps_dict,
    generate_policies_dict,
    generate_clients_dict,
    generate_servers_dict,
)


class TestIsCbs:
    """Test cases for _is_cbs helper function"""

    def test_is_cbs_true(self):
        """Test _is_cbs returns True for CBS model"""
        mock_array = Mock()
        mock_hw_item = Mock()
        mock_hw_item.model = "CBS-S10"
        mock_hw_response = Mock()
        mock_hw_response.items = [mock_hw_item]
        mock_array.get_hardware.return_value = mock_hw_response

        result = _is_cbs(mock_array)

        assert result is True
        mock_array.get_hardware.assert_called_once_with(filter="type='controller'")

    def test_is_cbs_false(self):
        """Test _is_cbs returns False for non-CBS model"""
        mock_array = Mock()
        mock_hw_item = Mock()
        mock_hw_item.model = "FA-X70R3"
        mock_hw_response = Mock()
        mock_hw_response.items = [mock_hw_item]
        mock_array.get_hardware.return_value = mock_hw_response

        result = _is_cbs(mock_array)

        assert result is False


class TestGeneratePerfDict:
    """Test cases for generate_perf_dict function"""

    def test_generate_perf_dict_success(self):
        """Test performance dict generation"""
        mock_array = Mock()
        mock_perf_data = Mock()
        mock_perf_data.bytes_per_mirrored_write = 4096
        mock_perf_data.bytes_per_op = 8192
        mock_perf_data.bytes_per_read = 16384
        mock_perf_data.bytes_per_write = 8192
        mock_perf_data.mirrored_write_bytes_per_sec = 1000000
        mock_perf_data.mirrored_writes_per_sec = 100
        mock_perf_data.others_per_sec = 10
        mock_perf_data.qos_rate_limit_usec_per_mirrored_write_op = 0
        mock_perf_data.qos_rate_limit_usec_per_read_op = 0
        mock_perf_data.qos_rate_limit_usec_per_write_op = 0
        mock_perf_data.queue_usec_per_mirrored_write_op = 100
        mock_perf_data.queue_usec_per_read_op = 50
        mock_perf_data.queue_usec_per_write_op = 75
        mock_perf_data.read_bytes_per_sec = 5000000
        mock_perf_data.reads_per_sec = 500
        mock_perf_data.san_usec_per_mirrored_write_op = 200
        mock_perf_data.san_usec_per_read_op = 100
        mock_perf_data.san_usec_per_write_op = 150
        mock_perf_data.service_usec_per_mirrored_write_op = 300
        mock_perf_data.service_usec_per_read_op = 150
        mock_perf_data.service_usec_per_write_op = 200
        mock_perf_data.usec_per_mirrored_write_op = 500
        mock_perf_data.usec_per_other_op = 100
        mock_perf_data.usec_per_read_op = 250
        mock_perf_data.usec_per_write_op = 350
        mock_perf_data.write_bytes_per_sec = 3000000
        mock_perf_data.writes_per_sec = 300

        mock_perf_response = Mock()
        mock_perf_response.items = [mock_perf_data]
        mock_array.get_arrays_performance.return_value = mock_perf_response

        result = generate_perf_dict(mock_array)

        assert result["bytes_per_read"] == 16384
        assert result["reads_per_sec"] == 500
        assert result["writes_per_sec"] == 300
        # Legacy values should be 0
        assert result["input_per_sec"] == 0
        assert result["output_per_sec"] == 0
        assert result["queue_depth"] == 0


class TestGenerateAdminDict:
    """Test cases for generate_admin_dict function"""

    @patch("plugins.modules.purefa_info.LooseVersion")
    def test_generate_admin_dict_success(self, mock_loose_version):
        """Test admin dict generation"""
        mock_loose_version.side_effect = float
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        mock_admin = Mock()
        mock_admin.name = "pureuser"
        mock_admin.is_local = True
        mock_admin.locked = False
        mock_admin.public_key = None
        mock_admin.lockout_remaining = None
        mock_role = Mock()
        mock_role.name = "array_admin"
        mock_admin.role = mock_role
        # Mock api_token with numeric values for expires_at and created_at
        mock_api_token = Mock()
        mock_api_token.expires_at = 1709424000000  # timestamp in ms
        mock_api_token.created_at = 1709337600000  # timestamp in ms
        mock_admin.api_token = mock_api_token
        # Mock management_access_policies as a list
        mock_policy = Mock()
        mock_policy.name = "default_policy"
        mock_admin.management_access_policies = [mock_policy]

        mock_admins_response = Mock()
        mock_admins_response.items = [mock_admin]
        mock_array.get_admins.return_value = mock_admins_response

        result = generate_admin_dict(mock_array)

        assert "pureuser" in result
        assert result["pureuser"]["local"] is True
        assert result["pureuser"]["locked"] is False
        assert result["pureuser"]["role"] == "array_admin"

    @patch("plugins.modules.purefa_info.LooseVersion")
    def test_generate_admin_dict_remote_user(self, mock_loose_version):
        """Test admin dict generation for remote user"""
        mock_loose_version.side_effect = float
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        mock_admin = Mock()
        mock_admin.name = "ldapuser@domain.com"
        mock_admin.is_local = False
        mock_admin.locked = False
        mock_admin.public_key = None
        mock_admin.lockout_remaining = None
        mock_role = Mock()
        mock_role.name = "readonly"
        mock_admin.role = mock_role
        # Mock api_token with numeric values for expires_at and created_at
        mock_api_token = Mock()
        mock_api_token.expires_at = 1709424000000  # timestamp in ms
        mock_api_token.created_at = 1709337600000  # timestamp in ms
        mock_admin.api_token = mock_api_token

        mock_admins_response = Mock()
        mock_admins_response.items = [mock_admin]
        mock_array.get_admins.return_value = mock_admins_response

        result = generate_admin_dict(mock_array)

        assert "ldapuser@domain.com" in result
        assert result["ldapuser@domain.com"]["local"] is False


class TestGenerateSubnetDict:
    """Test cases for generate_subnet_dict function"""

    def test_generate_subnet_dict_success(self):
        """Test subnet dict generation"""
        mock_array = Mock()

        mock_subnet = Mock()
        mock_subnet.name = "mgmt-subnet"
        mock_subnet.enabled = True
        mock_subnet.gateway = "10.0.0.1"
        mock_subnet.mtu = 1500
        mock_subnet.vlan = 100
        mock_subnet.prefix = "10.0.0.0/24"
        mock_subnet.services = ["management", "replication"]
        mock_iface = Mock()
        mock_iface.name = "ct0.eth0"
        mock_subnet.interfaces = [mock_iface]

        mock_subnets_response = Mock()
        mock_subnets_response.items = [mock_subnet]
        mock_array.get_subnets.return_value = mock_subnets_response

        result = generate_subnet_dict(mock_array)

        assert "mgmt-subnet" in result
        assert result["mgmt-subnet"]["enabled"] is True
        assert result["mgmt-subnet"]["gateway"] == "10.0.0.1"
        assert result["mgmt-subnet"]["mtu"] == 1500
        assert result["mgmt-subnet"]["vlan"] == 100
        assert "ct0.eth0" in result["mgmt-subnet"]["interfaces"]

    def test_generate_subnet_dict_no_interfaces(self):
        """Test subnet dict generation with no interfaces"""
        mock_array = Mock()

        mock_subnet = Mock()
        mock_subnet.name = "iscsi-subnet"
        mock_subnet.enabled = False
        mock_subnet.gateway = None
        mock_subnet.mtu = 9000
        mock_subnet.vlan = None
        mock_subnet.prefix = "192.168.1.0/24"
        mock_subnet.services = ["iscsi"]
        mock_subnet.interfaces = None

        mock_subnets_response = Mock()
        mock_subnets_response.items = [mock_subnet]
        mock_array.get_subnets.return_value = mock_subnets_response

        result = generate_subnet_dict(mock_array)

        assert "iscsi-subnet" in result
        assert result["iscsi-subnet"]["interfaces"] == []


class TestGenerateInterfacesDict:
    """Test cases for generate_interfaces_dict function"""

    def test_generate_interfaces_dict_success(self):
        """Test interfaces dict generation with FC port"""
        mock_array = Mock()

        # Generate_interfaces_dict uses get_ports() and checks for wwn attribute
        mock_port = Mock()
        mock_port.name = "CT0.FC0"
        mock_port.wwn = "50:00:00:00:00:00:00:01"
        mock_port.iqn = None
        mock_port.nqn = None
        mock_port.portal = None

        mock_ports_response = Mock()
        mock_ports_response.items = [mock_port]
        mock_array.get_ports.return_value = mock_ports_response

        result = generate_interfaces_dict(mock_array)

        assert "CT0.FC0" in result
        assert result["CT0.FC0"]["wwn"] == "50:00:00:00:00:00:00:01"
        assert result["CT0.FC0"]["iqn"] is None

    def test_generate_interfaces_dict_no_wwn(self):
        """A port with no Fibre Channel WWN (iSCSI, NVMe/TCP) is reported too"""
        mock_array = Mock()

        mock_port = Mock(spec=["name", "iqn", "portal"])  # No wwn attribute
        mock_port.name = "ct0.eth0"
        mock_port.iqn = "iqn.2010-06.com.purestorage:flasharray.1234"
        mock_port.portal = "10.0.0.10:3260"

        mock_ports_response = Mock()
        mock_ports_response.items = [mock_port]
        mock_array.get_ports.return_value = mock_ports_response

        result = generate_interfaces_dict(mock_array)

        assert result["ct0.eth0"] == {
            "wwn": None,
            "iqn": "iqn.2010-06.com.purestorage:flasharray.1234",
            "nqn": None,
            "portal": "10.0.0.10:3260",
        }


class TestGenerateCertsDict:
    """Test cases for generate_certs_dict function"""

    def test_generate_certs_dict_success(self):
        """Test certificates dict generation"""
        mock_array = Mock()

        mock_cert = Mock()
        mock_cert.name = "management"
        mock_cert.status = "valid"
        mock_cert.valid_from = 1609459200000  # 2021-01-01
        mock_cert.valid_to = 1893456000000  # 2030-01-01
        mock_cert.issued_by = "CN=Pure Storage CA"
        mock_cert.issued_to = "CN=array1.example.com"
        mock_cert.key_size = 2048
        mock_cert_type = Mock()
        mock_cert_type.type = "external"
        mock_cert.certificate_type = mock_cert_type

        mock_certs_response = Mock()
        mock_certs_response.items = [mock_cert]
        mock_array.get_certificates.return_value = mock_certs_response

        result = generate_certs_dict(mock_array)

        assert "management" in result
        assert result["management"]["status"] == "valid"
        assert result["management"]["key_size"] == 2048


class TestGenerateKmipDict:
    """Test cases for generate_kmip_dict function"""

    def test_generate_kmip_dict_success(self):
        """Test KMIP dict generation"""
        mock_array = Mock()

        mock_kmip = Mock()
        mock_kmip.name = "kmip-server"
        mock_kmip.uri = "kmip://kmip.example.com:5696"

        mock_kmip_response = Mock()
        mock_kmip_response.items = [mock_kmip]
        mock_array.get_kmip().items = [mock_kmip]

        result = generate_kmip_dict(mock_array)

        assert "kmip-server" in result

    def test_generate_kmip_dict_empty(self):
        """Test KMIP dict generation with no KMIP servers"""
        mock_array = Mock()
        mock_kmip_response = Mock()
        mock_kmip_response.items = []
        mock_array.get_kmip.return_value = mock_kmip_response

        result = generate_kmip_dict(mock_array)

        assert result == {}


class TestMain:
    """Test cases for main function"""

    @patch("plugins.modules.purefa_info.get_array")
    @patch("plugins.modules.purefa_info.AnsibleModule")
    def test_main_invalid_subset(self, mock_ansible_module, mock_get_array):
        """Test main fails with invalid subset"""
        mock_module = Mock()
        mock_module.params = {
            "gather_subset": ["invalid_subset"],
        }
        mock_module.fail_json.side_effect = SystemExit("fail_json called")
        mock_ansible_module.return_value = mock_module

        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_get_array.return_value = mock_array

        try:
            main()
        except SystemExit:
            pass

        mock_module.fail_json.assert_called_once()
        call_args = mock_module.fail_json.call_args[1]
        assert "gather_subset" in call_args["msg"]

    @patch("plugins.modules.purefa_info.LooseVersion")
    @patch("plugins.modules.purefa_info.generate_default_dict")
    @patch("plugins.modules.purefa_info.get_array")
    @patch("plugins.modules.purefa_info.AnsibleModule")
    def test_main_minimum_subset(
        self, mock_ansible_module, mock_get_array, mock_gen_default, mock_loose_version
    ):
        """Test main with minimum subset"""
        mock_loose_version.side_effect = float
        mock_module = Mock()
        mock_module.params = {
            "gather_subset": ["minimum"],
        }
        mock_ansible_module.return_value = mock_module

        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_get_array.return_value = mock_array

        mock_gen_default.return_value = {"api_versions": "2.38"}

        main()

        mock_gen_default.assert_called_once_with(mock_array)
        mock_module.exit_json.assert_called_once()
        call_args = mock_module.exit_json.call_args[1]
        assert call_args["changed"] is False
        assert "purefa_info" in call_args
        assert "default" in call_args["purefa_info"]

    @patch("plugins.modules.purefa_info.LooseVersion")
    @patch("plugins.modules.purefa_info.generate_perf_dict")
    @patch("plugins.modules.purefa_info.get_array")
    @patch("plugins.modules.purefa_info.AnsibleModule")
    def test_main_performance_subset(
        self, mock_ansible_module, mock_get_array, mock_gen_perf, mock_loose_version
    ):
        """Test main with performance subset"""
        mock_loose_version.side_effect = float
        mock_module = Mock()
        mock_module.params = {
            "gather_subset": ["performance"],
        }
        mock_ansible_module.return_value = mock_module

        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_get_array.return_value = mock_array

        mock_gen_perf.return_value = {"reads_per_sec": 500}

        main()

        mock_gen_perf.assert_called_once_with(mock_array)
        mock_module.exit_json.assert_called_once()
        call_args = mock_module.exit_json.call_args[1]
        assert "performance" in call_args["purefa_info"]

    @patch("plugins.modules.purefa_info.LooseVersion")
    @patch("plugins.modules.purefa_info.generate_admin_dict")
    @patch("plugins.modules.purefa_info.get_array")
    @patch("plugins.modules.purefa_info.AnsibleModule")
    def test_main_admins_subset(
        self, mock_ansible_module, mock_get_array, mock_gen_admin, mock_loose_version
    ):
        """Test main with admins subset"""
        mock_loose_version.side_effect = float
        mock_module = Mock()
        mock_module.params = {
            "gather_subset": ["admins"],
        }
        mock_ansible_module.return_value = mock_module

        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_get_array.return_value = mock_array

        mock_gen_admin.return_value = {"pureuser": {"type": "local"}}

        main()

        mock_gen_admin.assert_called_once_with(mock_array)
        mock_module.exit_json.assert_called_once()
        call_args = mock_module.exit_json.call_args[1]
        assert "admins" in call_args["purefa_info"]

    @patch("plugins.modules.purefa_info.LooseVersion")
    @patch("plugins.modules.purefa_info.generate_tgroups_dict")
    @patch("plugins.modules.purefa_info.get_array")
    @patch("plugins.modules.purefa_info.AnsibleModule")
    def test_main_tgroups_subset(
        self, mock_ansible_module, mock_get_array, mock_gen_tgroups, mock_loose_version
    ):
        """Test main with tgroups subset"""
        mock_loose_version.side_effect = float
        mock_module = Mock()
        mock_module.params = {
            "gather_subset": ["tgroups"],
        }
        mock_ansible_module.return_value = mock_module

        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.54"
        mock_get_array.return_value = mock_array

        mock_gen_tgroups.return_value = {"app-stack": {"arrays": [], "tgroups": []}}

        main()

        mock_gen_tgroups.assert_called_once_with(mock_array)
        mock_module.exit_json.assert_called_once()
        call_args = mock_module.exit_json.call_args[1]
        assert "tgroups" in call_args["purefa_info"]


class TestGenerateDefaultDict:
    """Test cases for generate_default_dict function"""

    @patch("plugins.modules.purefa_info.LooseVersion")
    def test_generate_default_dict_success(self, mock_loose_version):
        """Test default dict generation with low API version to skip complex branches"""
        # Return low version to skip encryption and other complex branches
        mock_loose_version.side_effect = lambda x: float(x) if x != "1.0" else 1.0
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.0"

        # Mock various array calls - these use getattr(..., "items", [])
        mock_array.get_virtual_machines.return_value = Mock(items=[Mock(), Mock()])
        mock_array.get_virtual_machine_snapshots.return_value = Mock(items=[Mock()])
        mock_array.get_policies_snapshot.return_value = Mock(items=[Mock()])
        mock_array.get_policies_nfs.return_value = Mock(items=[])
        mock_array.get_policies_smb.return_value = Mock(items=[])
        mock_array.get_file_systems.return_value = Mock(items=[])
        mock_array.get_directories.return_value = Mock(items=[Mock()])
        mock_array.get_directory_exports.return_value = Mock(items=[])
        mock_array.get_directory_snapshots.return_value = Mock(items=[])
        # These calls use list(array.get_*().items)
        mock_array.get_volume_groups.return_value = Mock(items=[])
        mock_array.get_array_connections.return_value = Mock(items=[])
        mock_array.get_pods.return_value = Mock(items=[])
        mock_array.get_array_connections_connection_key.return_value = Mock(
            items=[Mock(connection_key="ABC123")]
        )
        # Additional required mocks
        mock_array.get_controllers.return_value = Mock(items=[Mock(model="FA-X70R3")])
        # Create array_data mock properly (name is special for Mock)
        mock_array_data = Mock(version="6.3.0")
        mock_array_data.name = "test-array"  # Set name separately
        mock_array.get_arrays.return_value = Mock(items=[mock_array_data])
        mock_array.get_hosts.return_value = Mock(items=[])
        mock_array.get_volume_snapshots.return_value = Mock(items=[])
        mock_array.get_volumes.return_value = Mock(items=[])
        mock_array.get_protection_groups.return_value = Mock(items=[])
        mock_array.get_host_groups.return_value = Mock(items=[])
        mock_array.get_admins.return_value = Mock(items=[])
        mock_array.get_support.return_value = Mock(
            items=[Mock(remote_assist_status="enabled")]
        )
        mock_array.get_maintenance_windows.return_value = Mock(items=[])
        mock_array.get_fleets.return_value = Mock(status_code=404, items=[])

        result = generate_default_dict(mock_array)

        assert "api_versions" in result
        assert result["api_versions"] == "2.0"
        assert result["snapshot_policies"] == 1
        assert result["directories"] == 1
        assert result["array_name"] == "test-array"


class TestGenerateCapacityDict:
    """Test cases for generate_capacity_dict function"""

    @patch("plugins.modules.purefa_info._is_cbs")
    def test_generate_capacity_dict_success(self, mock_is_cbs):
        """Test capacity dict generation"""
        mock_is_cbs.return_value = False
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        # Mock array capacity
        mock_array_data = Mock(capacity=1099511627776)  # 1TB
        mock_array.get_arrays.return_value = Mock(items=[mock_array_data])

        # Mock space data
        mock_space = Mock()
        mock_space.total_provisioned = 500000000000
        mock_space.total_physical = 300000000000
        mock_space.data_reduction = 2.5
        mock_space.system = 10000000000
        mock_space.unique = 200000000000
        mock_space.shared = 50000000000
        mock_space.snapshots = 40000000000
        mock_space.thin_provisioning = 0.6
        mock_space.total_reduction = 3.0
        mock_space.replication = 0
        mock_space.shared_effective = 50000000000
        mock_space.snapshots_effective = 40000000000
        mock_space.total_effective = 290000000000
        mock_space.used_provisioned = 400000000000
        mock_space.total_used = 350000000000

        mock_capacity = Mock(
            space=mock_space, parity=0.8, capacity_installed=1099511627776
        )
        mock_array.get_arrays_space.return_value = Mock(items=[mock_capacity])

        result = generate_capacity_dict(mock_array)

        assert "total_capacity" in result
        assert result["total_capacity"] == 1099511627776
        assert result["data_reduction"] == 2.5


def _offload_snapshot_array():
    """An array with no local snapshots and one offloaded pod snapshot"""
    mock_array = Mock()
    mock_array.get_rest_version.return_value = "2.38"
    mock_array.get_volume_snapshots.return_value = Mock(items=[])
    mock_offload = Mock()
    mock_offload.name = "offload1"
    mock_array.get_offloads.return_value = Mock(items=[mock_offload])
    remote_snap = Mock()
    remote_snap.name = "offload1:realm::pod::vol.suffix"
    remote_snap.source = Mock()
    remote_snap.source.name = "realm::pod::vol"
    remote_snap.suffix = "suffix"
    remote_snap.provisioned = 1073741824
    remote_snap.created = 1609459200000
    mock_array.get_remote_volume_snapshots.return_value = Mock(
        status_code=200, items=[remote_snap]
    )
    transfer = Mock(
        data_transferred=4096,
        completed=1609459260000,
        physical_bytes_written=4096,
        progress=1.0,
    )
    mock_array.get_remote_volume_snapshots_transfer.return_value = Mock(
        items=[transfer]
    )
    mock_array.get_volume_snapshots_tags.return_value = Mock(items=[])
    return mock_array


class TestGenerateSnapDict:
    """Test cases for generate_snap_dict function"""

    def test_generate_snap_dict_success(self):
        """Test snapshot dict generation"""
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        # Mock snapshot
        mock_space = Mock()
        mock_space.total_provisioned = 1073741824
        mock_space.snapshots = 536870912
        mock_space.total_physical = 268435456
        mock_space.unique = 134217728
        mock_space.snapshots_effective = 536870912
        mock_space.total_used = 800000000

        mock_snap = Mock()
        mock_snap.name = "vol1.snap1"
        mock_snap.source = Mock(name="vol1")
        mock_snap.created = 1609459200000
        mock_snap.space = mock_space

        mock_array.get_volume_snapshots.return_value = Mock(items=[mock_snap])
        mock_array.get_offloads.return_value = Mock(items=[])
        mock_array.get_volume_snapshots_tags.return_value = Mock(items=[])

        result = generate_snap_dict(mock_array)

        assert "vol1.snap1" in result
        assert result["vol1.snap1"]["is_local"] is True

    def test_remote_pod_snapshot_is_keyed_on_its_full_name(self):
        """An offloaded pod or realm snapshot is keyed realm::pod::vol.suffix

        The transfer is looked up by snapshot name, and only the offload
        prefix is stripped from the key, so the "::" separators survive.
        """
        mock_array = _offload_snapshot_array()

        result = generate_snap_dict(mock_array)

        mock_array.get_remote_volume_snapshots_transfer.assert_called_once_with(
            on="offload1", names=["offload1:realm::pod::vol.suffix"]
        )
        assert list(result) == ["realm::pod::vol.suffix"]
        remote = result["realm::pod::vol.suffix"]["remote"]
        assert remote[0]["source"] == "realm::pod::vol"
        assert remote[0]["data_transferred"] == 4096


class TestGenerateDelSnapDict:
    """Test cases for generate_del_snap_dict function"""

    def test_generate_del_snap_dict_success(self):
        """Test deleted snapshot dict generation"""
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        mock_space = Mock()
        mock_space.total_provisioned = 1073741824
        mock_space.total_physical = 0
        mock_space.total_used = 0
        mock_space.snapshots = 0
        mock_space.unique = 0

        mock_snap = Mock()
        mock_snap.name = "vol1.deleted_snap"
        mock_snap.source = Mock(name="vol1")
        mock_snap.created = 1609459200000
        mock_snap.time_remaining = 86400000
        mock_snap.space = mock_space

        mock_array.get_volume_snapshots.return_value = Mock(items=[mock_snap])
        mock_array.get_offloads.return_value = Mock(items=[])
        mock_array.get_volume_snapshots_tags.return_value = Mock(items=[])

        result = generate_del_snap_dict(mock_array)

        assert "vol1.deleted_snap" in result

    def test_remote_pod_snapshot_is_keyed_on_its_full_name(self):
        """A destroyed offloaded pod snapshot keeps its "::" separators too"""
        mock_array = _offload_snapshot_array()

        result = generate_del_snap_dict(mock_array)

        mock_array.get_remote_volume_snapshots_transfer.assert_called_once_with(
            on="offload1", names=["offload1:realm::pod::vol.suffix"]
        )
        assert list(result) == ["realm::pod::vol.suffix"]
        assert result["realm::pod::vol.suffix"]["remote"][0]["suffix"] == "suffix"


def _null_priority(operator="="):
    """SDK model for {"priority_adjustment_operator": "=",
    "priority_adjustment_value": null} (issue 1103): the operator reads, the
    value raises AttributeError."""
    pa = Mock(spec=["priority_adjustment_operator"])
    pa.priority_adjustment_operator = operator
    return pa


def _priority_volume(name, priority_adjustment):
    """A volume model with every field the volume dicts read set to a plain value."""
    mock_space = Mock()
    for attr in (
        "snapshots",
        "unique",
        "virtual",
        "total_physical",
        "data_reduction",
        "total_reduction",
        "total_provisioned",
        "thin_provisioning",
        "snapshots_effective",
        "unique_effective",
        "total_effective",
        "used_provisioned",
        "total_used",
    ):
        setattr(mock_space, attr, 0)
    mock_vol = Mock()
    mock_vol.name = name
    mock_vol.subtype = "regular"
    mock_vol.provisioned = 10737418240
    mock_vol.source = None
    mock_vol.created = 1609459200000
    mock_vol.serial = "ABCD1234567890EF"
    mock_vol.time_remaining = 86400000
    mock_vol.promotion_status = "promoted"
    mock_vol.requested_promotion_state = "promoted"
    mock_vol.qos = Mock(bandwidth_limit=0, iops_limit=0)
    mock_vol.space = mock_space
    mock_vol.host_encryption_key_status = None
    mock_vol.priority = 50
    mock_vol.priority_adjustment = priority_adjustment
    mock_vol.protocol_endpoint = None
    mock_vol.context = None
    return mock_vol


def _priority_vgroup(name, priority_adjustment):
    """A volume group model with every field the vgroup dicts read set to a plain value."""
    mock_space = Mock()
    for attr in (
        "snapshots",
        "unique",
        "virtual",
        "data_reduction",
        "total_reduction",
        "total_provisioned",
        "thin_provisioning",
        "used_provisioned",
        "total_used",
    ):
        setattr(mock_space, attr, 0)
    mock_vgroup = Mock()
    mock_vgroup.name = name
    mock_vgroup.time_remaining = 86400000
    mock_vgroup.space = mock_space
    mock_vgroup.qos = Mock(bandwidth_limit=0, iops_limit=0)
    mock_vgroup.priority_adjustment = priority_adjustment
    return mock_vgroup


class TestPriorityAdjustment:
    """Test cases for the _priority_adjustment helper (issue 1103)"""

    def test_null_value_reads_as_unset(self):
        """Purity//FA 6.12 reports an unset adjustment as "=" with a null value"""
        vol = Mock()
        vol.priority_adjustment = _null_priority()
        assert _priority_adjustment(vol) == ("+", 0)

    def test_explicit_zero_is_a_pin(self):
        """ "=0" is an explicit pin, distinct from the unset state"""
        vol = Mock()
        vol.priority_adjustment = Mock(
            priority_adjustment_operator="=", priority_adjustment_value=0
        )
        assert _priority_adjustment(vol) == ("=", 0)

    def test_older_purity_form_is_unchanged(self):
        """Older Purity reports the unset state as "+" 0 and keeps the operator"""
        vol = Mock()
        vol.priority_adjustment = Mock(
            priority_adjustment_operator="-", priority_adjustment_value=10
        )
        assert _priority_adjustment(vol) == ("-", 10)

    def test_missing_parent_reads_as_unset(self):
        """A model without a priority_adjustment field reads as unset"""
        vol = Mock(spec=["name"])
        assert _priority_adjustment(vol) == ("+", 0)

    def test_null_parent_reads_as_unset(self):
        """A priority_adjustment of None reads as unset"""
        vol = Mock()
        vol.priority_adjustment = None
        assert _priority_adjustment(vol) == ("+", 0)


class TestGenerateDelVolDict:
    """Test cases for generate_del_vol_dict function"""

    def test_generate_del_vol_dict_null_priority_value(self):
        """A destroyed volume with a null priority_adjustment_value (issue 1103) renders "+0" """
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.59"
        mock_array.get_volumes.return_value = Mock(
            items=[_priority_volume("deleted_vol", _null_priority())]
        )
        mock_array.get_volumes_tags.return_value = Mock(items=[])

        result = generate_del_vol_dict(mock_array)

        assert result["deleted_vol"]["priority"] == 50
        assert result["deleted_vol"]["priority_adjustment"] == "+0"

    def test_generate_del_vol_dict_priority_bands_forms(self):
        """A destroyed volume keeps the stored "=" form reported by Purity//FA 6.12"""
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.59"
        mock_array.get_volumes.return_value = Mock(
            items=[
                _priority_volume(
                    "pinned",
                    Mock(priority_adjustment_operator="=", priority_adjustment_value=0),
                ),
                _priority_volume(
                    "lowered",
                    Mock(
                        priority_adjustment_operator="=", priority_adjustment_value=-10
                    ),
                ),
            ]
        )
        mock_array.get_volumes_tags.return_value = Mock(items=[])

        result = generate_del_vol_dict(mock_array)

        assert result["pinned"]["priority_adjustment"] == "=0"
        assert result["lowered"]["priority_adjustment"] == "=-10"

    def test_generate_del_vol_dict_success(self):
        """Test deleted volume dict generation"""
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        mock_space = Mock()
        mock_space.total_provisioned = 10737418240
        mock_space.total_physical = 0
        mock_space.total_used = 0
        mock_space.unique = 0
        mock_space.virtual = 0
        mock_space.snapshots = 0
        mock_space.data_reduction = 1.0
        mock_space.thin_provisioning = 0
        mock_space.total_reduction = 1.0
        mock_space.used_provisioned = 0
        mock_space.snapshots_effective = 0
        mock_space.unique_effective = 0

        mock_qos = Mock(bandwidth_limit=0, iops_limit=0)
        mock_priority = Mock()
        mock_priority.priority_adjustment_operator = "+"
        mock_priority.priority_adjustment_value = 0

        mock_vol = Mock()
        mock_vol.name = "deleted_vol"
        mock_vol.provisioned = 10737418240
        mock_vol.source = None
        mock_vol.serial = "ABCD1234567890EF"
        mock_vol.created = 1609459200000
        mock_vol.time_remaining = 86400000
        mock_vol.space = mock_space
        mock_vol.context = None
        mock_vol.subtype = "regular"
        mock_vol.promotion_status = "promoted"
        mock_vol.requested_promotion_state = "promoted"
        mock_vol.host_encryption_key_status = None
        mock_vol.qos = mock_qos
        mock_vol.priority = 50
        mock_vol.priority_adjustment = mock_priority

        mock_array.get_volumes.return_value = Mock(items=[mock_vol])
        mock_array.get_volumes_tags.return_value = Mock(items=[])

        result = generate_del_vol_dict(mock_array)

        assert "deleted_vol" in result
        assert result["deleted_vol"]["priority_adjustment"] == "+0"


class TestGenerateVolDict:
    """Test cases for generate_vol_dict function"""

    def test_generate_vol_dict_null_priority_value(self):
        """A volume with a null priority_adjustment_value (issue 1103) renders "+0" """
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.59"
        mock_array.get_volumes.return_value = Mock(
            items=[_priority_volume("test_vol", _null_priority())]
        )
        mock_array.get_connections.return_value = Mock(items=[])
        mock_array.get_volumes_tags.return_value = Mock(items=[])

        result = generate_vol_dict(mock_array, performance=False)

        assert result["test_vol"]["priority"] == 50
        assert result["test_vol"]["priority_adjustment"] == "+0"

    def test_generate_vol_dict_priority_bands_forms(self):
        """A volume keeps the stored "=" form reported by Purity//FA 6.12"""
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.59"
        mock_array.get_volumes.return_value = Mock(
            items=[
                _priority_volume(
                    "raised",
                    Mock(
                        priority_adjustment_operator="=", priority_adjustment_value=10
                    ),
                ),
                _priority_volume(
                    "pinned",
                    Mock(priority_adjustment_operator="=", priority_adjustment_value=0),
                ),
            ]
        )
        mock_array.get_connections.return_value = Mock(items=[])
        mock_array.get_volumes_tags.return_value = Mock(items=[])

        result = generate_vol_dict(mock_array, performance=False)

        assert result["raised"]["priority_adjustment"] == "=10"
        assert result["pinned"]["priority_adjustment"] == "=0"

    def test_generate_vol_dict_priority_below_safe_mode_version(self):
        """Below SAFE_MODE_VERSION the priority keys are not reported at all"""
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.9"
        mock_array.get_volumes.return_value = Mock(
            items=[_priority_volume("old_vol", _null_priority())]
        )
        mock_array.get_connections.return_value = Mock(items=[])
        mock_array.get_volumes_tags.return_value = Mock(items=[])

        result = generate_vol_dict(mock_array, performance=False)

        assert "priority" not in result["old_vol"]
        assert "priority_adjustment" not in result["old_vol"]

    def test_generate_vol_dict_success(self):
        """Test volume dict generation"""
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        mock_space = Mock()
        mock_space.snapshots = 100000000
        mock_space.unique = 500000000
        mock_space.virtual = 1000000000
        mock_space.total_physical = 600000000
        mock_space.data_reduction = 2.0
        mock_space.total_reduction = 2.5
        mock_space.total_provisioned = 10737418240
        mock_space.thin_provisioning = 0.6
        mock_space.snapshots_effective = 100000000
        mock_space.unique_effective = 500000000
        mock_space.total_effective = 600000000
        mock_space.used_provisioned = 800000000
        mock_space.total_used = 700000000

        mock_qos = Mock(bandwidth_limit=100000000, iops_limit=10000)
        mock_priority = Mock()
        mock_priority.priority_adjustment_operator = "+"
        mock_priority.priority_adjustment_value = 10

        mock_vol = Mock()
        mock_vol.name = "test_vol"
        mock_vol.subtype = "regular"
        mock_vol.provisioned = 10737418240
        mock_vol.source = None
        mock_vol.created = 1609459200000
        mock_vol.serial = "ABCD1234567890EF"
        mock_vol.promotion_status = "promoted"
        mock_vol.requested_promotion_state = "promoted"
        mock_vol.qos = mock_qos
        mock_vol.space = mock_space
        mock_vol.host_encryption_key_status = None
        mock_vol.priority = 50
        mock_vol.priority_adjustment = mock_priority
        mock_vol.protocol_endpoint = None

        mock_array.get_volumes.return_value = Mock(items=[mock_vol])
        mock_array.get_connections.return_value = Mock(items=[])
        mock_array.get_volumes_tags.return_value = Mock(items=[])

        result = generate_vol_dict(mock_array, performance=False)

        assert "test_vol" in result
        assert result["test_vol"]["serial"] == "ABCD1234567890EF"
        assert result["test_vol"]["size"] == 10737418240
        assert result["test_vol"]["priority_adjustment"] == "+10"

    def test_generate_vol_dict_volume_vanished_before_connections(self):
        """A volume deleted between the listing and its connections lookup is
        still reported (with no hosts) instead of crashing on the ErrorResponse"""
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        mock_vol = Mock()
        mock_vol.name = "gone_vol"
        mock_vol.subtype = "regular"
        mock_vol.provisioned = 1073741824
        mock_vol.source = None
        mock_vol.created = 1609459200000
        mock_vol.serial = "ABCD1234567890EF"
        mock_vol.promotion_status = "promoted"
        mock_vol.requested_promotion_state = "promoted"
        mock_vol.qos = Mock(bandwidth_limit=None, iops_limit=None)
        mock_vol.space = Mock()
        mock_vol.host_encryption_key_status = None
        mock_vol.priority = 0
        mock_vol.priority_adjustment = Mock(
            priority_adjustment_operator="+", priority_adjustment_value=0
        )
        mock_vol.protocol_endpoint = None

        mock_array.get_volumes.return_value = Mock(items=[mock_vol])
        # The real ErrorResponse has status_code and errors but no items
        mock_array.get_connections.return_value = Mock(
            spec=["status_code", "errors"],
            status_code=400,
            errors=[Mock(message="Volume does not exist.")],
        )
        mock_array.get_volumes_tags.return_value = Mock(items=[])

        result = generate_vol_dict(mock_array, performance=False)

        assert "gone_vol" in result
        assert result["gone_vol"]["hosts"] == []


class TestItems:
    """_items turns an SDK response into a list and swallows array refusals"""

    def test_items_returns_list_on_success(self):
        res = Mock(status_code=200, items=iter(["a", "b"]))

        assert _items(res) == ["a", "b"]

    def test_items_empty_for_error_response(self):
        res = Mock(
            spec=["status_code", "errors"],
            status_code=400,
            errors=[Mock(message="Volume does not exist.")],
        )

        assert _items(res) == []

    def test_items_tolerates_mocked_status(self):
        """A response without an integer status is read like a success"""
        res = Mock(items=["x"])

        assert _items(res) == ["x"]

    def test_items_empty_when_items_is_none(self):
        res = Mock(status_code=200, items=None)

        assert _items(res) == []


class TestGenerateHostDict:
    """Test cases for generate_host_dict function"""

    def test_generate_host_dict_success(self):
        """Test host dict generation"""
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        mock_chap = Mock(host_user=None, target_user=None)
        mock_host = Mock()
        mock_host.name = "test_host"
        mock_host.host_group = None
        mock_host.nqns = None
        mock_host.iqns = ["iqn.2021-01.com.example:host1"]
        mock_host.wwns = None
        mock_host.personality = "linux"
        mock_host.chap = mock_chap
        mock_host.preferred_arrays = {}
        mock_host.is_local = True
        mock_host.port_connectivity = Mock(details={})
        mock_host.destroyed = False
        mock_host.time_remaining = None
        mock_host.vlan = None

        mock_array.get_hosts.return_value = Mock(items=[mock_host])
        mock_array.get_hosts_performance_balance.return_value = Mock(items=[])
        mock_array.get_connections.return_value = Mock(items=[])
        mock_array.get_hosts_tags.return_value = Mock(items=[])
        mock_array.get_ports_initiators.return_value = Mock(items=[])

        result = generate_host_dict(mock_array, performance=False)

        assert "test_host" in result
        assert result["test_host"]["personality"] == "linux"
        assert result["test_host"]["logged_in_ports"] == {
            "iqn.2021-01.com.example:host1": []
        }

    def test_generate_host_dict_host_vanished_before_connections(self):
        """A host deleted between the listing and its connections lookup is
        still reported (with no volumes) instead of crashing on the ErrorResponse"""
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        mock_host = Mock()
        mock_host.name = "gone_host"
        mock_host.host_group = None
        mock_host.nqns = None
        mock_host.iqns = ["iqn.2021-01.com.example:host1"]
        mock_host.wwns = None
        mock_host.personality = "linux"
        mock_host.chap = Mock(host_user=None, target_user=None)
        mock_host.preferred_arrays = {}
        mock_host.is_local = True
        mock_host.port_connectivity = Mock(details={})
        mock_host.destroyed = False
        mock_host.time_remaining = None
        mock_host.vlan = None

        mock_array.get_hosts.return_value = Mock(items=[mock_host])
        mock_array.get_hosts_performance_balance.return_value = Mock(items=[])
        mock_array.get_connections.return_value = Mock(
            spec=["status_code", "errors"],
            status_code=400,
            errors=[Mock(message="Host does not exist.")],
        )
        mock_array.get_hosts_tags.return_value = Mock(items=[])
        mock_array.get_ports_initiators.return_value = Mock(items=[])

        result = generate_host_dict(mock_array, performance=False)

        assert "gone_host" in result
        assert result["gone_host"]["volumes"] == []

    def test_generate_host_dict_preferred_arrays(self):
        """preferred_arrays is a list of Reference objects, not a dict"""
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        pref1 = Mock()
        pref1.name = "arrayA"
        pref2 = Mock()
        pref2.name = "arrayB"

        mock_host = Mock()
        mock_host.name = "sync_host"
        mock_host.host_group = None
        mock_host.nqns = None
        mock_host.iqns = None
        mock_host.wwns = None
        mock_host.personality = None
        mock_host.chap = Mock(host_user=None, target_user=None)
        mock_host.preferred_arrays = [pref1, pref2]
        mock_host.is_local = True
        mock_host.port_connectivity = Mock(details={})
        mock_host.destroyed = False
        mock_host.time_remaining = None
        mock_host.vlan = None

        mock_array.get_hosts.return_value = Mock(items=[mock_host])
        mock_array.get_hosts_performance_balance.return_value = Mock(items=[])
        mock_array.get_connections.return_value = Mock(items=[])
        mock_array.get_hosts_tags.return_value = Mock(items=[])
        mock_array.get_ports_initiators.return_value = Mock(items=[])

        result = generate_host_dict(mock_array, performance=False)

        assert result["sync_host"]["preferred_array"] == ["arrayA", "arrayB"]

    def test_generate_host_dict_logged_in_ports(self):
        """Test logged_in_ports maps each WWN to the target ports it uses"""

        def _login(init_wwn, target_name):
            login = Mock()
            login.target = Mock()
            login.target.name = target_name
            login.initiator = Mock()
            login.initiator.wwn = init_wwn
            login.initiator.iqn = None
            login.initiator.nqn = None
            return login

        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        mock_host = Mock()
        mock_host.name = "fc_host"
        mock_host.host_group = None
        mock_host.nqns = None
        mock_host.iqns = None
        mock_host.wwns = ["52:4A:93:00:00:00:00:01", "52:4A:93:00:00:00:00:02"]
        mock_host.personality = None
        mock_host.chap = Mock(host_user=None, target_user=None)
        mock_host.preferred_arrays = {}
        mock_host.is_local = True
        mock_host.port_connectivity = Mock(details={})
        mock_host.destroyed = False
        mock_host.time_remaining = None
        mock_host.vlan = None

        mock_array.get_hosts.return_value = Mock(items=[mock_host])
        mock_array.get_hosts_performance_balance.return_value = Mock(items=[])
        mock_array.get_connections.return_value = Mock(items=[])
        mock_array.get_hosts_tags.return_value = Mock(items=[])
        # First WWN logged into two ports (lower-case/colon variant to prove
        # normalisation); second WWN not logged in anywhere.
        mock_array.get_ports_initiators.return_value = Mock(
            items=[
                _login("52:4a:93:00:00:00:00:01", "CT1.FC1"),
                _login("52:4a:93:00:00:00:00:01", "CT0.FC1"),
            ]
        )

        result = generate_host_dict(mock_array, performance=False)

        logged = result["fc_host"]["logged_in_ports"]
        assert logged["52:4A:93:00:00:00:00:01"] == ["CT0.FC1", "CT1.FC1"]
        assert logged["52:4A:93:00:00:00:00:02"] == []


class TestGeneratePgroupsDict:
    """Test cases for generate_pgroups_dict function"""

    def test_generate_pgroups_dict_success(self):
        """Test protection groups dict generation"""
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        mock_space = Mock()
        mock_space.snapshots = 100000000
        mock_space.shared = 50000000
        mock_space.data_reduction = 2.0
        mock_space.thin_provisioning = 0.5
        mock_space.total_physical = 150000000
        mock_space.total_provisioned = 500000000
        mock_space.total_reduction = 2.5
        mock_space.unique = 100000000
        mock_space.virtual = 200000000
        mock_space.replication = 0
        mock_space.used_provisioned = 200000000

        mock_snap_sched = Mock(frequency=3600, enabled=True, at=None)
        mock_repl_sched = Mock(
            frequency=86400, enabled=False, at=None, blackout=Mock(start=None, end=None)
        )
        mock_source_ret = Mock(per_day=2, days=7, all_for_sec=86400)
        mock_target_ret = Mock(per_day=1, days=30, all_for_sec=86400)

        mock_pgroup = Mock()
        mock_pgroup.name = "pg1"
        mock_pgroup.source = Mock(name="local")
        mock_pgroup.snapshot_schedule = mock_snap_sched
        mock_pgroup.replication_schedule = mock_repl_sched
        mock_pgroup.source_retention = mock_source_ret
        mock_pgroup.target_retention = mock_target_ret
        mock_pgroup.space = mock_space

        mock_array.get_protection_groups.return_value = Mock(items=[mock_pgroup])
        mock_array.get_protection_group_snapshots_transfer.return_value = Mock(
            status_code=200, items=[]
        )
        mock_array.get_protection_groups_volumes.return_value = Mock(items=[])
        mock_array.get_protection_groups_hosts.return_value = Mock(items=[])
        mock_array.get_protection_groups_host_groups.return_value = Mock(items=[])
        mock_array.get_protection_groups_targets.return_value = Mock(items=[])
        mock_array.get_protection_groups_tags.return_value = Mock(items=[])

        result = generate_pgroups_dict(mock_array)

        assert "pg1" in result
        assert result["pg1"]["snap_enabled"] is True


class TestGenerateDelPgroupsDict:
    """Test cases for generate_del_pgroups_dict function"""

    def test_generate_del_pgroups_dict_success(self):
        """Test deleted protection groups dict generation"""
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        mock_space = Mock()
        mock_space.snapshots = 0
        mock_space.shared = 0
        mock_space.data_reduction = 1.0
        mock_space.thin_provisioning = 0
        mock_space.total_physical = 0
        mock_space.total_provisioned = 0
        mock_space.total_reduction = 1.0
        mock_space.unique = 0
        mock_space.virtual = 0
        mock_space.replication = 0
        mock_space.used_provisioned = 0

        mock_snap_sched = Mock(frequency=3600, enabled=False, at=None)
        mock_repl_sched = Mock(
            frequency=86400, enabled=False, at=None, blackout=Mock(start=None, end=None)
        )
        mock_source_ret = Mock(per_day=0, days=0, all_for_sec=0)
        mock_target_ret = Mock(per_day=0, days=0, all_for_sec=0)

        mock_pgroup = Mock()
        mock_pgroup.name = "deleted_pg"
        mock_pgroup.source = Mock(name="local")
        mock_pgroup.time_remaining = 86400000
        mock_pgroup.snapshot_schedule = mock_snap_sched
        mock_pgroup.replication_schedule = mock_repl_sched
        mock_pgroup.source_retention = mock_source_ret
        mock_pgroup.target_retention = mock_target_ret
        mock_pgroup.space = mock_space
        mock_pgroup.eradication_config = Mock(manual_eradication=False)
        mock_pgroup.retention_lock = None

        mock_array.get_protection_groups.return_value = Mock(
            status_code=200, items=[mock_pgroup]
        )
        mock_array.get_protection_group_snapshots_transfer.return_value = Mock(
            status_code=200, items=[]
        )
        mock_array.get_protection_groups_volumes.return_value = Mock(items=[])
        mock_array.get_protection_groups_hosts.return_value = Mock(items=[])
        mock_array.get_protection_groups_host_groups.return_value = Mock(items=[])
        mock_array.get_protection_groups_targets.return_value = Mock(items=[])
        mock_array.get_protection_groups_tags.return_value = Mock(items=[])

        result = generate_del_pgroups_dict(mock_array)

        assert "deleted_pg" in result


class TestGeneratePodsDict:
    """Test cases for generate_pods_dict function"""

    def test_generate_pods_dict_success(self):
        """Test pods dict generation"""
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        mock_space = Mock()
        mock_space.snapshots = 100000000
        mock_space.shared = 50000000
        mock_space.data_reduction = 2.0
        mock_space.thin_provisioning = 0.5
        mock_space.total_physical = 150000000
        mock_space.total_provisioned = 500000000
        mock_space.total_reduction = 2.5
        mock_space.unique = 100000000
        mock_space.virtual = 200000000
        mock_space.replication = 0
        mock_space.used_provisioned = 200000000
        mock_space.total_used = 300000000

        mock_array_member = Mock()
        mock_array_member.id = "array-id-1"
        mock_array_member.member = Mock(name="array1", resource_type="arrays")
        mock_array_member.pre_elected = True
        mock_array_member.status = "online"
        mock_array_member.mediator_status = "online"
        mock_array_member.progress = None
        mock_array_member.frozen_at = 1609459200000  # Integer timestamp

        mock_pod = Mock()
        mock_pod.name = "pod1"
        mock_pod.mediator = "mediator.example.com"
        mock_pod.mediator_version = "1.0.0"
        mock_pod.link_source_count = 0
        mock_pod.link_target_count = 0
        mock_pod.promotion_status = "promoted"
        mock_pod.requested_promotion_state = "promoted"
        mock_pod.failover_preferences = []  # Empty list is iterable
        mock_pod.arrays = [mock_array_member]
        mock_pod.space = mock_space
        mock_pod.quota_limit = None
        mock_pod.source = None

        mock_array.get_pods.return_value = Mock(items=[mock_pod])
        mock_array.get_pods_tags.return_value = Mock(items=[])
        mock_array.get_pods_performance.return_value = Mock(items=[])

        result = generate_pods_dict(mock_array, performance=False)

        assert "pod1" in result
        assert result["pod1"]["mediator"] == "mediator.example.com"


class TestGenerateDelPodsDict:
    """Test cases for generate_del_pods_dict function"""

    def test_generate_del_pods_dict_success(self):
        """Test deleted pods dict generation"""
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        mock_space = Mock()
        mock_space.snapshots = 0
        mock_space.shared = 0
        mock_space.data_reduction = 1.0
        mock_space.thin_provisioning = 0
        mock_space.total_physical = 0
        mock_space.total_provisioned = 0
        mock_space.total_reduction = 1.0
        mock_space.unique = 0
        mock_space.virtual = 0
        mock_space.replication = 0
        mock_space.used_provisioned = 0
        mock_space.total_used = 0

        mock_pod = Mock()
        mock_pod.name = "deleted_pod"
        mock_pod.time_remaining = 86400000
        mock_pod.mediator = None
        mock_pod.mediator_version = None
        mock_pod.link_source_count = 0
        mock_pod.link_target_count = 0
        mock_pod.promotion_status = "demoted"
        mock_pod.requested_promotion_state = "demoted"
        mock_pod.failover_preferences = []  # Must be iterable
        mock_pod.arrays = []  # Must be iterable
        mock_pod.space = mock_space
        mock_pod.quota_limit = None

        mock_array.get_pods.return_value = Mock(items=[mock_pod])
        mock_array.get_pods_tags.return_value = Mock(items=[])

        result = generate_del_pods_dict(mock_array)

        assert "deleted_pod" in result


class TestGenerateHgroupsDict:
    """Test cases for generate_hgroups_dict function"""

    def test_generate_hgroups_dict_success(self):
        """Test host groups dict generation"""
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        mock_space = Mock()
        mock_space.snapshots = 100000000
        mock_space.data_reduction = 2.0
        mock_space.thin_provisioning = 0.5
        mock_space.total_physical = 150000000
        mock_space.total_provisioned = 500000000
        mock_space.total_reduction = 2.5
        mock_space.unique = 100000000
        mock_space.virtual = 200000000
        mock_space.used_provisioned = 200000000
        mock_space.total_used = 300000000

        mock_hgroup = Mock()
        mock_hgroup.name = "hg1"
        mock_hgroup.is_local = True
        mock_hgroup.space = mock_space
        mock_hgroup.destroyed = False
        mock_hgroup.time_remaining = None

        mock_array.get_host_groups.return_value = Mock(items=[mock_hgroup])
        mock_array.get_host_groups_tags.return_value = Mock(items=[])
        mock_array.get_connections.return_value = Mock(items=[])
        mock_array.get_host_groups_hosts.return_value = Mock(items=[])
        mock_array.get_host_groups_protection_groups.return_value = Mock(items=[])

        result = generate_hgroups_dict(mock_array, performance=False)

        assert "hg1" in result
        assert result["hg1"]["destroyed"] is False


class TestGenerateVgroupsDict:
    """Test cases for generate_vgroups_dict function"""

    def test_generate_vgroups_dict_success(self):
        """Test volume groups dict generation"""
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        mock_space = Mock()
        mock_space.snapshots = 100000000
        mock_space.data_reduction = 2.0
        mock_space.thin_provisioning = 0.5
        mock_space.total_physical = 150000000
        mock_space.total_provisioned = 500000000
        mock_space.total_reduction = 2.5
        mock_space.unique = 100000000
        mock_space.virtual = 200000000
        mock_space.used_provisioned = 200000000
        mock_space.total_used = 300000000

        mock_qos = Mock(bandwidth_limit=100000000, iops_limit=10000)
        mock_priority = Mock()
        mock_priority.priority_adjustment_operator = "+"
        mock_priority.priority_adjustment_value = 0

        mock_vgroup = Mock()
        mock_vgroup.name = "vg1"
        mock_vgroup.space = mock_space
        mock_vgroup.qos = mock_qos
        mock_vgroup.priority_adjustment = mock_priority

        mock_array.get_volume_groups.return_value = Mock(items=[mock_vgroup])
        mock_array.get_volume_groups_tags.return_value = Mock(items=[])
        mock_array.get_volume_groups_volumes.return_value = Mock(items=[])

        result = generate_vgroups_dict(mock_array, performance=False)

        assert "vg1" in result
        assert result["vg1"]["volumes"] == []  # volumes is a list, not volume_count
        assert result["vg1"]["priority_adjustment"] == "+0"

    def test_generate_vgroups_dict_null_priority_value(self):
        """A volume group with a null priority_adjustment_value (issue 1103) renders "+0" """
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.59"
        mock_array.get_volume_groups.return_value = Mock(
            items=[_priority_vgroup("vg1", _null_priority())]
        )
        mock_array.get_volume_groups_tags.return_value = Mock(items=[])
        mock_array.get_volume_groups_volumes.return_value = Mock(items=[])

        result = generate_vgroups_dict(mock_array, performance=False)

        assert result["vg1"]["priority_adjustment"] == "+0"

    def test_generate_vgroups_dict_priority_bands_forms(self):
        """A volume group keeps the stored "=" form reported by Purity//FA 6.12"""
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.59"
        mock_array.get_volume_groups.return_value = Mock(
            items=[
                _priority_vgroup(
                    "raised",
                    Mock(
                        priority_adjustment_operator="=", priority_adjustment_value=10
                    ),
                ),
                _priority_vgroup(
                    "pinned",
                    Mock(priority_adjustment_operator="=", priority_adjustment_value=0),
                ),
            ]
        )
        mock_array.get_volume_groups_tags.return_value = Mock(items=[])
        mock_array.get_volume_groups_volumes.return_value = Mock(items=[])

        result = generate_vgroups_dict(mock_array, performance=False)

        assert result["raised"]["priority_adjustment"] == "=10"
        assert result["pinned"]["priority_adjustment"] == "=0"

    def test_generate_vgroups_dict_without_priority_adjustment(self):
        """A volume group model without the field reports the unset state"""
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_vgroup = _priority_vgroup("vg1", None)
        del mock_vgroup.priority_adjustment
        mock_array.get_volume_groups.return_value = Mock(items=[mock_vgroup])
        mock_array.get_volume_groups_tags.return_value = Mock(items=[])
        mock_array.get_volume_groups_volumes.return_value = Mock(items=[])

        result = generate_vgroups_dict(mock_array, performance=False)

        assert result["vg1"]["priority_adjustment"] == "+0"


class TestGenerateDelVgroupsDict:
    """Test cases for generate_del_vgroups_dict function"""

    def test_generate_del_vgroups_dict_success(self):
        """Test deleted volume groups dict generation"""
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        mock_space = Mock()
        mock_space.snapshots = 0
        mock_space.unique = 0
        mock_space.virtual = 0
        mock_space.data_reduction = 1.0
        mock_space.total_reduction = 1.0
        mock_space.total_provisioned = 0
        mock_space.thin_provisioning = 0
        mock_space.used_provisioned = 0
        mock_space.total_used = 0

        mock_qos = Mock(bandwidth_limit=0, iops_limit=0)
        mock_priority = Mock()
        mock_priority.priority_adjustment_operator = "+"
        mock_priority.priority_adjustment_value = 0

        mock_vgroup = Mock()
        mock_vgroup.name = "deleted_vg"
        mock_vgroup.time_remaining = 86400000
        mock_vgroup.space = mock_space
        mock_vgroup.qos = mock_qos
        mock_vgroup.priority_adjustment = mock_priority

        mock_array.get_volume_groups.return_value = Mock(items=[mock_vgroup])
        mock_array.get_volume_groups_tags.return_value = Mock(items=[])
        mock_array.get_volume_groups_volumes.return_value = Mock(items=[])

        result = generate_del_vgroups_dict(mock_array)

        assert "deleted_vg" in result
        assert result["deleted_vg"]["priority_adjustment"] == "+0"

    def test_generate_del_vgroups_dict_null_priority_value(self):
        """A destroyed volume group with a null priority_adjustment_value (issue 1103) renders "+0" """
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.59"
        mock_array.get_volume_groups.return_value = Mock(
            items=[_priority_vgroup("deleted_vg", _null_priority())]
        )
        mock_array.get_volume_groups_tags.return_value = Mock(items=[])
        mock_array.get_volume_groups_volumes.return_value = Mock(items=[])

        result = generate_del_vgroups_dict(mock_array)

        assert result["deleted_vg"]["priority_adjustment"] == "+0"

    def test_generate_del_vgroups_dict_priority_bands_forms(self):
        """A destroyed volume group keeps the stored "=" form reported by Purity//FA 6.12"""
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.59"
        mock_array.get_volume_groups.return_value = Mock(
            items=[
                _priority_vgroup(
                    "lowered",
                    Mock(
                        priority_adjustment_operator="=", priority_adjustment_value=-10
                    ),
                )
            ]
        )
        mock_array.get_volume_groups_tags.return_value = Mock(items=[])
        mock_array.get_volume_groups_volumes.return_value = Mock(items=[])

        result = generate_del_vgroups_dict(mock_array)

        assert result["lowered"]["priority_adjustment"] == "=-10"


class TestGenerateAppsDict:
    """Test cases for generate_apps_dict function"""

    def test_generate_apps_dict_success(self):
        """Test apps dict generation"""
        mock_array = Mock()

        mock_app = Mock()
        mock_app.name = "test_app"
        mock_app.description = "Test Application"
        mock_app.enabled = True
        mock_app.status = "healthy"
        mock_app.version = "1.0.0"

        # Mock get_apps().items to return a list
        mock_array.get_apps.return_value = Mock(items=[mock_app])
        # Mock get_apps_nodes().items to return a list with app_node
        mock_app_node = Mock()
        mock_app_node.name = "test_app"
        mock_app_node.index = 0
        mock_app_node.vnc = None
        mock_array.get_apps_nodes.return_value = Mock(items=[mock_app_node])

        result = generate_apps_dict(mock_array)

        assert "test_app" in result
        assert result["test_app"]["status"] == "healthy"


class TestGenerateConnArrayDict:
    """Test cases for generate_conn_array_dict function"""

    def test_generate_conn_array_dict_success(self):
        """Test connected arrays dict generation"""
        mock_array = Mock()

        mock_conn = Mock()
        mock_conn.name = "remote-array"
        mock_conn.id = "array-id-123"
        mock_conn.status = "connected"
        mock_conn.version = "6.3.0"
        mock_conn.replication_transport = "ip"
        mock_conn.management_address = "10.0.0.100"
        mock_conn.replication_addresses = ["10.0.1.100"]

        mock_array.get_array_connections.return_value = Mock(items=[mock_conn])

        result = generate_conn_array_dict(mock_array)

        assert "remote-array" in result
        assert result["remote-array"]["status"] == "connected"


class TestGenerateNetworkDict:
    """Test cases for generate_network_dict function"""

    def test_generate_network_dict_success(self):
        """Test network dict generation"""
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        # The function checks port.interface_type and uses port.eth for eth interfaces
        mock_eth = Mock()
        mock_eth.mac_address = "00:50:56:ab:cd:ef"
        mock_eth.mtu = 1500
        mock_eth.address = "10.0.0.10"
        mock_eth.gateway = "10.0.0.1"
        mock_eth.netmask = "255.255.255.0"
        mock_eth.subtype = "virtual"
        mock_eth.vlan = None
        mock_eth.subinterfaces = []
        mock_eth.subnet = Mock(name="mgmt-subnet")

        mock_port = Mock()
        mock_port.name = "ct0.eth0"
        mock_port.interface_type = "eth"
        mock_port.enabled = True
        mock_port.speed = 10000000000
        mock_port.services = ["management"]
        mock_port.eth = mock_eth
        mock_port.attached_servers = None

        mock_array.get_network_interfaces.return_value = Mock(items=[mock_port])
        mock_array.get_network_interfaces_performance.return_value = Mock(items=[])
        mock_array.get_network_interfaces_neighbors.return_value = Mock(items=[])

        result = generate_network_dict(mock_array, performance=False)

        assert "ct0.eth0" in result
        assert result["ct0.eth0"]["address"] == "10.0.0.10"
        assert result["ct0.eth0"]["attached_server"] is None


class TestGenerateNetworkDictAttachedServer:
    """Issue #1075 - the file server an Ethernet interface is attached to"""

    class FakePort:
        """Stand-in for the SDK interface model

        py-pure-client raises AttributeError for a field the array returned as
        null, and an interface with no file server omits attached_servers
        entirely - which is true of most of them.
        """

        def __init__(self, **fields):
            self._fields = fields

        def __getattr__(self, name):
            value = self._fields.get(name)
            if value is None:
                raise AttributeError(name)
            return value

    def _eth_port(self, **extra):
        eth = Mock()
        eth.mac_address = "00:50:56:ab:cd:ef"
        eth.mtu = 1500
        eth.address = "10.21.200.30"
        eth.gateway = "10.21.200.1"
        eth.netmask = "255.255.255.0"
        eth.subtype = "vif"
        eth.vlan = None
        eth.subinterfaces = []
        eth.subnet = Mock(name="file-subnet")
        return self.FakePort(
            name="filevif1",
            interface_type="eth",
            enabled=True,
            speed=10000000000,
            services=["file"],
            eth=eth,
            **extra,
        )

    def _network_dict(self, port):
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.44"
        mock_array.get_network_interfaces.return_value = Mock(items=[port])
        mock_array.get_network_interfaces_performance.return_value = Mock(items=[])
        mock_array.get_network_interfaces_neighbors.return_value = Mock(items=[])
        return generate_network_dict(mock_array, performance=False)

    def test_unattached_interface_reports_none(self):
        """Reading the field without a default raises on most interfaces"""
        result = self._network_dict(self._eth_port())

        assert result["filevif1"]["attached_server"] is None

    def test_attached_interface_reports_the_server_name(self):
        reference = Mock()
        reference.name = "filesvr1"
        result = self._network_dict(self._eth_port(attached_servers=[reference]))

        assert result["filevif1"]["attached_server"] == "filesvr1"


class TestGenerateRlDict:
    """Test cases for generate_rl_dict function"""

    def test_generate_rl_dict_success(self):
        """Test replica links dict generation"""
        mock_array = Mock()

        mock_link = Mock()
        mock_link.local_pod = Mock(name="local_pod")
        mock_link.remote_pod = Mock(name="remote_pod")
        mock_link.remotes = [Mock(name="remote_array")]  # Must be a list
        mock_link.status = "replicating"
        mock_link.direction = "outbound"
        mock_link.recovery_point = 1609459200000
        mock_link.lag = 1000  # Integer, not Mock
        mock_link.paused = False

        mock_array.get_pod_replica_links.return_value = Mock(items=[mock_link])

        result = generate_rl_dict(mock_array)

        assert len(result) > 0


class TestGenerateOffloadDicts:
    """Test cases for offload dict generation functions"""

    def test_generate_nfs_offload_dict_success(self):
        """Test NFS offload dict generation"""
        mock_array = Mock()

        mock_offload = Mock()
        mock_offload.name = "nfs-offload-1"
        mock_offload.status = "connected"
        mock_offload.nfs = Mock(
            mount_point="/backup",
            mount_options="rw,sync",
            address="nfs.example.com",
            profile=None,
        )
        mock_offload.space = Mock(total_physical=1000000000, virtual=2000000000)
        mock_offload.protocol = "nfs"

        # get_offloads returns a response with status_code and items
        mock_array.get_offloads.return_value = Mock(
            status_code=200, items=[mock_offload]
        )

        result = generate_nfs_offload_dict(mock_array)

        assert "nfs-offload-1" in result
        assert result["nfs-offload-1"]["status"] == "connected"

    def test_generate_s3_offload_dict_success(self):
        """Test S3 offload dict generation"""
        mock_array = Mock()

        mock_offload = Mock()
        mock_offload.name = "s3-offload-1"
        mock_offload.status = "connected"
        mock_offload.s3 = Mock(
            bucket="my-bucket",
            access_key_id="AKIAIOSFODNN7EXAMPLE",
            uri=None,
            auth_region=None,
            profile=None,
            placement_strategy="array-wide",
        )
        mock_offload.space = Mock(total_physical=1000000000, virtual=2000000000)
        mock_offload.protocol = "s3"

        mock_array.get_offloads.return_value = Mock(
            status_code=200, items=[mock_offload]
        )

        result = generate_s3_offload_dict(mock_array)

        assert "s3-offload-1" in result
        assert result["s3-offload-1"]["bucket"] == "my-bucket"

    def test_generate_azure_offload_dict_success(self):
        """Test Azure offload dict generation"""
        mock_array = Mock()

        mock_offload = Mock()
        mock_offload.name = "azure-offload-1"
        mock_offload.status = "connected"
        mock_offload.azure = Mock(
            container_name="backup-container",
            account_name="mystorageaccount",
            secret_access_key=None,
            profile=None,
        )
        mock_offload.space = Mock(total_physical=1000000000, virtual=2000000000)
        mock_offload.protocol = "azure"

        mock_array.get_offloads.return_value = Mock(
            status_code=200, items=[mock_offload]
        )

        result = generate_azure_offload_dict(mock_array)

        assert "azure-offload-1" in result
        assert result["azure-offload-1"]["container_name"] == "backup-container"

    def test_generate_google_offload_dict_success(self):
        """Test Google Cloud offload dict generation"""
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        mock_offload = Mock()
        mock_offload.name = "gcs-offload-1"
        mock_offload.status = "connected"
        mock_offload.google_cloud = Mock(bucket="gcs-backup-bucket", profile=None)
        mock_offload.space = Mock(total_physical=1000000000, virtual=2000000000)
        mock_offload.protocol = "google-cloud"

        mock_array.get_offloads.return_value = Mock(
            status_code=200, items=[mock_offload]
        )

        result = generate_google_offload_dict(mock_array)

        assert "gcs-offload-1" in result
        assert result["gcs-offload-1"]["bucket"] == "gcs-backup-bucket"


class TestGenerateVmDict:
    """Test cases for generate_vm_dict function"""

    def test_generate_vm_dict_success(self):
        """Test virtual machines dict generation"""
        mock_array = Mock()

        mock_vm = Mock()
        mock_vm.name = "vm1"
        mock_vm.vm_type = "vvol"
        mock_vm.vm_id = "vm-12345"
        mock_vm.destroyed = False
        mock_vm.created = 1609459200000
        mock_vm.time_remaining = None
        mock_vm.recover_context = Mock(name="snap1", id="snap-id-1")

        mock_array.get_virtual_machines.return_value = Mock(items=[mock_vm])

        result = generate_vm_dict(mock_array)

        assert "vm1" in result
        assert result["vm1"]["vm_type"] == "vvol"


class TestGenerateVmsnapDict:
    """Test cases for generate_vmsnap_dict function"""

    def test_generate_vmsnap_dict_success(self):
        """Test VM snapshots dict generation"""
        mock_array = Mock()

        mock_snap = Mock()
        mock_snap.name = "vm1.snap1"
        mock_snap.vm_type = "vvol"
        mock_snap.vm_id = "vm-12345"
        mock_snap.destroyed = False
        mock_snap.created = 1609459200000
        mock_snap.time_remaining = None

        mock_array.get_virtual_machine_snapshots.return_value = Mock(items=[mock_snap])

        result = generate_vmsnap_dict(mock_array)

        assert "vm1.snap1" in result


class TestGenerateAlertsDict:
    """Test cases for generate_alerts_dict function"""

    def test_generate_alerts_dict_success(self):
        """Test alerts dict generation"""
        mock_array = Mock()

        mock_alert = Mock()
        mock_alert.name = "alert-001"
        mock_alert.severity = "warning"
        mock_alert.category = "hardware"
        mock_alert.state = "open"
        mock_alert.flagged = False
        mock_alert.issue = "Component degraded"
        mock_alert.code = 1001
        mock_alert.actual = "degraded"
        mock_alert.expected = "healthy"
        mock_alert.component_name = "CT0.FC0"
        mock_alert.component_type = "port"
        mock_alert.knowledge_base_url = "https://kb.example.com/1001"
        mock_alert.summary = "Alert summary"
        mock_alert.id = "alert-id-001"
        # Timestamps must be integers for division operations
        mock_alert.notified = 1609459200000
        mock_alert.closed = 1609545600000
        mock_alert.updated = 1609459200000
        mock_alert.created = 1609459200000

        mock_array.get_alerts.return_value = Mock(items=[mock_alert])

        result = generate_alerts_dict(mock_array)

        assert "alert-001" in result
        assert result["alert-001"]["severity"] == "warning"


class TestGenerateSubsDict:
    """Test cases for generate_subs_dict function"""

    def test_generate_subs_dict_success(self):
        """Test subscriptions dict generation"""
        mock_array = Mock()

        mock_sub = Mock()
        mock_sub.name = "subscription-asset-1"
        mock_sub.subscription = Mock(id="sub-id-123")

        # Function uses get_subscription_assets not get_subscriptions
        mock_array.get_subscription_assets.return_value = Mock(items=[mock_sub])

        result = generate_subs_dict(mock_array)

        assert "subscription-asset-1" in result
        assert result["subscription-asset-1"]["subscription_id"] == "sub-id-123"


class TestGenerateFleetDict:
    """Test cases for generate_fleet_dict function"""

    def test_generate_fleet_dict_success(self):
        """Test fleet dict generation"""
        mock_array = Mock()

        # Fleet info is only returned if there's a fleet
        mock_fleet = Mock()
        mock_fleet.name = "test-fleet"

        mock_member = Mock()
        mock_member.member = Mock(name="fleet-member-1")
        mock_member.status = "healthy"
        mock_member.status_details = None

        # Need both get_fleets() and get_fleets_members()
        mock_fleet = Mock()
        mock_fleet.name = "test-fleet"
        mock_array.get_fleets.return_value = Mock(status_code=200, items=[mock_fleet])
        mock_array.get_fleets_members.return_value = Mock(items=[mock_member])

        result = generate_fleet_dict(mock_array)

        assert "test-fleet" in result
        assert "members" in result["test-fleet"]
        mock_array.get_fleets.assert_called_once_with()

    def test_generate_fleet_dict_non_200_returns_empty(self):
        """GET /fleets is 404 on an array without Fusion: report nothing"""
        mock_array = Mock()
        mock_array.get_fleets.return_value = Mock(status_code=404)

        result = generate_fleet_dict(mock_array)

        assert result == {}
        mock_array.get_fleets_members.assert_not_called()


class TestGenerateTgroupsDict:
    """Test cases for generate_tgroups_dict function"""

    def test_generate_tgroups_dict_success(self):
        """Test topology groups dict generation"""
        from types import SimpleNamespace

        mock_array = Mock()

        mock_tgroup = SimpleNamespace(
            name="app-stack",
            id="tg-1",
            context=SimpleNamespace(name="array-a"),
            parent_topology_group=SimpleNamespace(name="parent-stack"),
        )
        array_member = SimpleNamespace(
            topology_group=SimpleNamespace(name="app-stack"),
            member=SimpleNamespace(name="array-b", resource_type="remote-arrays"),
            status="joined",
            status_details="",
        )
        child_member = SimpleNamespace(
            topology_group=SimpleNamespace(name="app-stack"),
            member=SimpleNamespace(
                name="app-stack-dev", resource_type="topology-groups"
            ),
            status="joined",
            status_details="",
        )

        mock_array.get_topology_groups.return_value = Mock(items=[mock_tgroup])
        mock_array.get_topology_groups_members.return_value = Mock(
            items=[array_member, child_member]
        )

        result = generate_tgroups_dict(mock_array)

        assert "app-stack" in result
        assert result["app-stack"]["id"] == "tg-1"
        assert result["app-stack"]["context"] == "array-a"
        assert result["app-stack"]["parent_topology_group"] == "parent-stack"
        assert result["app-stack"]["arrays"] == [
            {"name": "array-b", "status": "joined", "status_details": ""}
        ]
        assert result["app-stack"]["tgroups"] == [
            {
                "name": "app-stack-dev",
                "status": "joined",
                "status_details": "",
            }
        ]


class TestGeneratePresetDict:
    """Test cases for generate_preset_dict function"""

    def test_generate_preset_dict_success(self):
        """Test preset dict generation"""
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        mock_preset = Mock()
        mock_preset.name = "preset-1"
        mock_preset.description = "Test preset"
        mock_preset.workload_type = "database"
        mock_preset.revision = 1
        mock_preset.context = None
        mock_preset.parameters = []
        mock_preset.volume_configurations = []
        mock_preset.placement_configurations = []
        mock_preset.qos_configurations = []
        mock_preset.snapshot_configurations = []
        mock_preset.periodic_replication_configurations = []
        mock_preset.workload_tags = []

        mock_response = Mock(status_code=200)
        mock_response.items = [mock_preset]
        mock_array.get_presets_workload.return_value = mock_response

        result = generate_preset_dict(mock_array)

        assert "preset-1" in result
        assert result["preset-1"]["workload_type"] == "database"

    def test_generate_preset_dict_non_200_returns_empty(self):
        """A failed read reports no presets instead of raising"""
        mock_array = Mock()
        mock_array.get_presets_workload.return_value = Mock(
            status_code=404, errors=[Mock(message="Not found")]
        )

        result = generate_preset_dict(mock_array)

        assert result == {}


class TestGenerateWorkloadDict:
    """Test cases for generate_workload_dict function"""

    def test_generate_workload_dict_success(self):
        """Test workload dict generation"""
        mock_array = Mock()

        mock_workload = Mock()
        mock_workload.name = "workload-1"
        mock_workload.description = "Test Workload"
        mock_workload.context = Mock(name="context-1")
        mock_workload.destroyed = False
        mock_workload.preset = Mock(name="preset-1")
        mock_workload.status = "healthy"
        mock_workload.status_details = None
        mock_workload.created = 1609459200000  # Timestamp must be integer
        mock_workload.time_remaining = None

        mock_array.get_workloads.return_value = Mock(
            status_code=200, items=[mock_workload]
        )

        result = generate_workload_dict(mock_array)

        assert "workload-1" in result
        assert result["workload-1"]["status"] == "healthy"

    def test_generate_workload_dict_non_200_returns_empty(self):
        """A failed read reports no workloads instead of raising"""
        mock_array = Mock()
        mock_array.get_workloads.return_value = Mock(status_code=404)

        result = generate_workload_dict(mock_array)

        assert result == {}


class TestGenerateRealmsDict:
    """Test cases for generate_realms_dict function"""

    def test_generate_realms_dict_success(self):
        """Test realms dict generation"""
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        mock_space = Mock()
        mock_space.snapshots = 100000000
        mock_space.total_physical = 150000000
        mock_space.total_provisioned = 500000000
        mock_space.unique = 100000000
        mock_space.virtual = 200000000
        mock_space.total_used = 300000000
        mock_space.data_reduction = 2.0
        mock_space.thin_provisioning = 0.5
        mock_space.total_reduction = 2.5
        mock_space.shared = 50000000
        mock_space.used_provisioned = 200000000
        mock_space.footprint = 250000000

        mock_qos = Mock(bandwidth_limit=100000000, iops_limit=10000)

        mock_realm = Mock()
        mock_realm.name = "realm-1"
        mock_realm.quota_limit = None
        mock_realm.space = mock_space
        mock_realm.qos = mock_qos
        mock_realm.created = 1609459200000  # Timestamp must be integer
        mock_realm.destroyed = False

        mock_array.get_realms.return_value = Mock(items=[mock_realm])
        mock_array.get_realms_tags.return_value = Mock(items=[])
        mock_array.get_realms_performance.return_value = Mock(items=[])

        result = generate_realms_dict(mock_array, performance=False)

        assert "realm-1" in result
        assert result["realm-1"]["destroyed"] is False

    @staticmethod
    def _realm_array(rest_version, qos):
        """An array with one realm whose qos object has exactly the given fields"""
        mock_array = Mock()
        mock_array.get_rest_version.return_value = rest_version
        mock_space = Mock()
        for field in (
            "data_reduction",
            "footprint",
            "shared",
            "snapshots",
            "thin_provisioning",
            "total_provisioned",
            "total_reduction",
            "total_used",
            "unique",
            "used_provisioned",
            "virtual",
        ):
            setattr(mock_space, field, 0)
        mock_realm = Mock()
        mock_realm.name = "realm-1"
        mock_realm.quota_limit = None
        mock_realm.space = mock_space
        mock_realm.qos = qos
        mock_realm.created = 1609459200000
        mock_realm.destroyed = False
        mock_array.get_realms.return_value = Mock(items=[mock_realm])
        mock_array.get_realms_tags.return_value = Mock(items=[])
        return mock_array

    def test_generate_realms_dict_reports_floors_at_2_47(self):
        """From REST 2.47 the qos dict carries the floors as well as the limits"""
        qos = Mock(
            spec=["bandwidth_limit", "iops_limit", "bandwidth_floor", "iops_floor"]
        )
        qos.bandwidth_limit = 104857600
        qos.iops_limit = 2000
        qos.bandwidth_floor = 52428800
        qos.iops_floor = 1000
        mock_array = self._realm_array("2.54", qos)

        result = generate_realms_dict(mock_array, performance=False)

        assert result["realm-1"]["qos"] == {
            "iops_limit": 2000,
            "bandwidth_limit": 104857600,
            "iops_floor": 1000,
            "bandwidth_floor": 52428800,
        }

    def test_generate_realms_dict_no_floor_keys_below_2_47(self):
        """Below REST 2.47 the array has no floors and none are reported"""
        qos = Mock(spec=["bandwidth_limit", "iops_limit"])
        qos.bandwidth_limit = 104857600
        qos.iops_limit = 2000
        mock_array = self._realm_array("2.46", qos)

        result = generate_realms_dict(mock_array, performance=False)

        assert result["realm-1"]["qos"] == {
            "iops_limit": 2000,
            "bandwidth_limit": 104857600,
        }


def _config_array():
    """A module and an array that answer every read generate_config_dict makes"""
    mock_module = Mock()
    mock_array = Mock()
    mock_array.get_rest_version.return_value = "2.38"

    # Mock array info
    mock_array_info = Mock()
    mock_array_info.console_lock_enabled = True
    mock_array.get_arrays.return_value = Mock(items=[mock_array_info])

    # Mock alert watchers
    mock_watcher = Mock()
    mock_watcher.name = "admin@example.com"
    mock_watcher.enabled = True
    mock_array.get_alert_watchers.return_value = Mock(items=[mock_watcher])

    # Mock SNMP managers
    mock_snmp_manager = Mock()
    mock_snmp_manager.name = "snmp-manager-1"
    mock_snmp_manager.host = "192.168.1.100"
    mock_snmp_manager.version = "v3"
    mock_snmp_manager.v3 = Mock(
        user="snmpuser",
        auth_password="***",
        auth_protocol="SHA",
        privacy_password="***",
        privacy_protocol="AES",
    )
    mock_snmp_manager.v2c = Mock(community=None)
    mock_snmp_manager.notification = "trap"
    mock_array.get_snmp_managers.return_value = Mock(items=[mock_snmp_manager])

    # Mock SNMP agent
    mock_snmp_agent = Mock()
    mock_snmp_agent.name = "snmp-agent"
    mock_snmp_agent.version = "v3"
    mock_snmp_agent.engine_id = "engine123"
    mock_snmp_agent.v3 = Mock(
        user="agent-user",
        auth_password=None,
        auth_protocol=None,
        privacy_password=None,
        privacy_protocol=None,
    )
    mock_snmp_agent.v2c = Mock(community=None)
    mock_snmp_agent.notification = None
    mock_array.get_snmp_agents.return_value = Mock(items=[mock_snmp_agent])

    # Mock SMTP servers
    mock_smtp = Mock()
    mock_smtp.name = "smtp-server"
    mock_smtp.password = ""
    mock_smtp.user_name = ""
    mock_smtp.encryption_mode = "starttls"
    mock_smtp.relay_host = "smtp.example.com"
    mock_smtp.sender_domain = "example.com"
    mock_array.get_smtp_servers.return_value = Mock(items=[mock_smtp])

    # Mock directory services
    mock_ds = Mock()
    mock_ds.name = "management"
    mock_ds.base_dn = "dc=example,dc=com"
    mock_ds.bind_user = "admin"
    mock_ds.enabled = True
    mock_ds.services = ["management"]
    mock_ds.uris = ["ldap://ldap.example.com"]
    mock_array.get_directory_services.return_value = Mock(items=[mock_ds])

    # Mock directory service roles
    mock_role = Mock()
    mock_role.role = Mock(name="array_admin")
    mock_role.group = "admins"
    mock_role.group_base = "ou=groups"
    mock_role.management_access_policies = [Mock(name="policy1")]
    mock_array.get_directory_services_roles.return_value = Mock(items=[mock_role])

    # Mock SMI-S
    mock_smis = Mock()
    mock_smis.slp_enabled = True
    mock_smis.wbem_https_enabled = True
    mock_array.get_smi_s.return_value = Mock(items=[mock_smis])

    # Mock DNS
    mock_dns = Mock()
    mock_dns.services = ["management"]
    mock_dns.nameservers = ["8.8.8.8"]
    mock_dns.domain = "example.com"
    mock_dns.source = Mock(name="ct0.eth0")
    mock_dns.name = "management"
    # A configuration created for a file server has no service at all
    mock_dns_nosvc = Mock()
    mock_dns_nosvc.name = "filesvr2-dns"
    mock_dns_nosvc.services = []
    mock_dns_nosvc.nameservers = ["10.0.0.53"]
    mock_dns_nosvc.domain = "lab.example.com"
    mock_dns_nosvc.source = Mock()
    mock_dns_nosvc.source.name = "vir0"
    mock_array.get_dns.return_value = Mock(items=[mock_dns, mock_dns_nosvc])

    # Mock SAML2 (not available in older versions)
    mock_array.get_sso_saml2_idps.return_value = Mock(items=[])

    # Mock NTP
    mock_ntp = Mock()
    mock_ntp.ntp_servers = ["time.google.com"]
    mock_ntp.source = Mock(name="ct0.eth0")
    mock_array.get_arrays_ntp_test.return_value = Mock(status_code=400)
    mock_array_info.ntp_symmetric_key = None
    mock_array_info.time_zone = "UTC"
    mock_array.get_arrays.return_value = Mock(items=[mock_array_info])

    # Mock container default protections - must return iterable
    mock_array.get_container_default_protections.return_value = Mock(items=[])

    # Mock syslog servers
    mock_array.get_syslog_servers.return_value = Mock(items=[])

    # Mock support info
    mock_support = Mock()
    mock_support.phonehome_enabled = True
    mock_support.proxy = ""
    mock_array.get_support.return_value = Mock(items=[mock_support])

    # Mock array info with idle/scsi timeout
    mock_array_info.idle_timeout = 600000
    mock_array_info.scsi_timeout = 30000

    # Mock admin settings
    mock_admin_settings = Mock()
    mock_admin_settings.lockout_duration = 0
    mock_admin_settings.max_login_attempts = 5
    mock_admin_settings.min_password_length = 8
    mock_admin_settings.single_sign_on_enabled = False
    mock_array.get_admins_settings.return_value = Mock(items=[mock_admin_settings])
    return mock_module, mock_array


class TestGenerateConfigDict:
    """Test cases for generate_config_dict function"""

    @patch("plugins.modules.purefa_info.LooseVersion", side_effect=LooseVersion)
    def test_generate_config_dict_success(self, mock_lv):
        """Test generate_config_dict returns expected config info"""
        mock_module, mock_array = _config_array()

        result = generate_config_dict(mock_module, mock_array)

        assert "console_lock" in result
        assert result["console_lock"] == "enabled"
        assert "smtp" in result
        # The watcher list was only published under the misleading smtp key
        assert result["alert_watchers"] == [
            {"name": "admin@example.com", "enabled": True}
        ]
        assert result["alert_watchers"] == result["smtp"]
        assert "snmp" in result
        # Keyed by service when there is one, by name when there is not
        assert result["dns"]["management"]["name"] == "management"
        assert result["dns"]["filesvr2-dns"] == {
            "name": "filesvr2-dns",
            "services": [],
            "nameservers": ["10.0.0.53"],
            "domain": "lab.example.com",
            "source": "vir0",
        }


class TestGenerateFilesystemsDict:
    """Test cases for generate_filesystems_dict function"""

    @patch("plugins.modules.purefa_info.LooseVersion", side_effect=LooseVersion)
    def test_generate_filesystems_dict_success(self, mock_lv):
        """Test generate_filesystems_dict returns expected filesystem info"""
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        # Mock filesystem
        mock_fs = Mock()
        mock_fs.name = "fs1"
        mock_fs.destroyed = False
        mock_array.get_file_systems.return_value = Mock(items=[mock_fs])

        # Mock directory
        mock_dir = Mock()
        mock_dir.name = "fs1:dir1"
        mock_dir.directory_name = "dir1"
        mock_dir.path = "/fs1/dir1"
        mock_dir.destroyed = False
        mock_dir.space = Mock(
            data_reduction=2.5,
            snapshots=1000,
            thin_provisioning=0.8,
            total_physical=2000,
            total_provisioned=5000,
            total_reduction=3.0,
            total_used=1500,
            unique=1200,
            virtual=4000,
            used_provisioned=3000,
        )
        mock_dir.limited_by = None
        mock_array.get_directories.return_value = Mock(items=[mock_dir])

        # Mock policies
        mock_array.get_directories_policies.return_value = Mock(items=[])

        # Mock exports
        mock_array.get_directory_exports.return_value = Mock(items=[])

        # Mock performance
        mock_array.get_directories_performance.return_value = Mock(items=[])

        result = generate_filesystems_dict(mock_array, performance=False)

        assert "fs1" in result
        assert result["fs1"]["destroyed"] is False
        assert "directories" in result["fs1"]


class TestGeneratePgsnapsDict:
    """Test cases for generate_pgsnaps_dict function"""

    def test_generate_pgsnaps_dict_success(self):
        """Test generate_pgsnaps_dict returns expected snapshot info"""
        mock_array = Mock()

        # Mock protection group snapshot
        mock_snap = Mock()
        mock_snap.name = "pgroup1.snap1"
        mock_snap.destroyed = False
        mock_source = Mock()
        mock_source.name = "pgroup1"
        mock_snap.source = mock_source
        mock_snap.suffix = "snap1"
        mock_snap.space = Mock(snapshots=5000, used_provisioned=3000)
        mock_snap.eradication_config = Mock(manual_eradication="all-enabled")
        mock_array.get_protection_group_snapshots.return_value = Mock(items=[mock_snap])

        result = generate_pgsnaps_dict(mock_array)

        assert "pgroup1.snap1" in result
        assert result["pgroup1.snap1"]["destroyed"] is False
        assert result["pgroup1.snap1"]["source"] == "pgroup1"
        assert result["pgroup1.snap1"]["suffix"] == "snap1"


class TestGenerateDirSnapsDict:
    """Test cases for generate_dir_snaps_dict function"""

    @patch("plugins.modules.purefa_info.LooseVersion", side_effect=LooseVersion)
    def test_generate_dir_snaps_dict_success(self, mock_lv):
        """Test generate_dir_snaps_dict returns expected snapshot info"""
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        # Mock directory snapshot
        mock_snap = Mock()
        mock_snap.name = "fs1:dir1.snap1"
        mock_snap.destroyed = False
        mock_source = Mock()
        mock_source.name = "fs1:dir1"
        mock_snap.source = mock_source
        mock_snap.suffix = "snap1"
        mock_snap.client_name = "client1"
        mock_snap.space = Mock(
            snapshots=1000,
            total_physical=2000,
            unique=1500,
            used_provisioned=1800,
            total_used=1600,
        )
        mock_policy = Mock()
        mock_policy.name = "snap-policy1"
        mock_snap.policy = mock_policy
        mock_snap.time_remaining = None
        mock_array.get_directory_snapshots.return_value = Mock(items=[mock_snap])

        result = generate_dir_snaps_dict(mock_array)

        assert "fs1:dir1.snap1" in result
        assert result["fs1:dir1.snap1"]["destroyed"] is False
        assert result["fs1:dir1.snap1"]["source"] == "fs1:dir1"


class TestGeneratePoliciesDict:
    """Test cases for generate_policies_dict function"""

    def test_generate_policies_dict_success(self):
        """Test generate_policies_dict returns expected policy info"""
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"

        # Mock policy - using snapshot type to avoid NFS-specific code paths
        mock_policy = Mock()
        mock_policy.name = "snap-policy1"
        mock_policy.policy_type = "snapshot"
        mock_policy.enabled = True
        mock_array.get_policies.return_value = Mock(items=[mock_policy])

        # Mock directories_policies (for policy members) - must return iterable
        mock_array.get_directories_policies.return_value = Mock(items=[])

        # Mock snapshot rules
        mock_rule = Mock()
        mock_rule.at = 3600000  # 1:00
        mock_rule.client_name = "client1"
        mock_rule.every = 3600000  # 60 mins
        mock_rule.keep_for = 86400000  # 24 hours
        mock_rule.suffix = "hourly"
        mock_array.get_policies_snapshot_rules.return_value = Mock(items=[mock_rule])

        result = generate_policies_dict(
            mock_array,
            quota_available=False,
            autodir_available=False,
            nfs_user_mapping=False,
        )

        assert "snap-policy1" in result
        assert result["snap-policy1"]["type"] == "snapshot"
        assert result["snap-policy1"]["enabled"] is True

    @staticmethod
    def _base_array(mock_policy, rest_version="2.56"):
        mock_array = Mock()
        mock_array.get_rest_version.return_value = rest_version
        mock_array.get_policies.return_value = Mock(items=[mock_policy])
        mock_array.get_directories_policies.return_value = Mock(items=[])
        return mock_array

    def test_generate_policies_dict_qos(self):
        """A qos policy reports its aggregate bandwidth and ops limits, and pod"""
        mock_policy = Mock()
        mock_policy.name = "qos-gold"
        mock_policy.policy_type = "qos"
        mock_policy.enabled = True
        mock_array = self._base_array(mock_policy)
        mock_qos_policy = Mock()
        mock_qos_policy.max_total_bytes_per_sec = 107374182400
        mock_qos_policy.max_total_ops_per_sec = 10000
        mock_qos_policy.pod = Mock()
        mock_qos_policy.pod.name = "pod1"
        mock_qos_policy.realms = []
        mock_array.get_policies_qos.return_value = Mock(items=[mock_qos_policy])

        result = generate_policies_dict(
            mock_array,
            quota_available=False,
            autodir_available=False,
            nfs_user_mapping=False,
        )

        assert result["qos-gold"]["max_total_bytes_per_sec"] == 107374182400
        assert result["qos-gold"]["max_total_ops_per_sec"] == 10000
        assert result["qos-gold"]["pod"] == "pod1"
        assert result["qos-gold"]["rules"] == []

    def test_generate_policies_dict_qos_realms_gated_below_2_55(self):
        """realms is omitted below REST 2.55, where the field does not exist"""
        mock_policy = Mock()
        mock_policy.name = "qos-gold"
        mock_policy.policy_type = "qos"
        mock_policy.enabled = True
        mock_array = self._base_array(mock_policy, rest_version="2.54")
        mock_qos_policy = Mock(
            spec=["max_total_bytes_per_sec", "max_total_ops_per_sec", "pod"]
        )
        mock_qos_policy.max_total_bytes_per_sec = None
        mock_qos_policy.max_total_ops_per_sec = None
        mock_qos_policy.pod = None
        mock_array.get_policies_qos.return_value = Mock(items=[mock_qos_policy])

        result = generate_policies_dict(
            mock_array,
            quota_available=False,
            autodir_available=False,
            nfs_user_mapping=False,
        )

        assert "realms" not in result["qos-gold"]

    def test_generate_policies_dict_qos_realms_present_at_2_55(self):
        """realms is reported, as realm names, from REST 2.55 onward"""
        mock_realm = Mock()
        mock_realm.name = "realm1"
        mock_policy = Mock()
        mock_policy.name = "qos-gold"
        mock_policy.policy_type = "qos"
        mock_policy.enabled = True
        mock_array = self._base_array(mock_policy, rest_version="2.55")
        mock_qos_policy = Mock()
        mock_qos_policy.realms = [mock_realm]
        mock_array.get_policies_qos.return_value = Mock(items=[mock_qos_policy])

        result = generate_policies_dict(
            mock_array,
            quota_available=False,
            autodir_available=False,
            nfs_user_mapping=False,
        )

        assert result["qos-gold"]["realms"] == ["realm1"]

    def test_generate_policies_dict_tls(self):
        """A tls policy reports its certificate, cipher, and enforcement fields"""
        mock_policy = Mock()
        mock_policy.name = "tls-policy1"
        mock_policy.policy_type = "tls"
        mock_policy.enabled = True
        mock_array = self._base_array(mock_policy)
        mock_tls_policy = Mock()
        mock_tls_policy.appliance_certificate = Mock()
        mock_tls_policy.appliance_certificate.name = "nfs_server_cert"
        mock_tls_policy.client_certificates_required = True
        mock_tls_policy.disabled_tls_ciphers = None
        mock_tls_policy.enabled_tls_ciphers = ["TLS_AES_128_GCM_SHA256"]
        mock_tls_policy.min_tls_version = "1.3"
        mock_tls_policy.tls_enforced_for = ["nfs"]
        mock_tls_policy.trusted_client_certificate_authority = Mock()
        mock_tls_policy.trusted_client_certificate_authority.name = "nfs_client_ca"
        mock_tls_policy.verify_client_certificate_trust = True
        mock_array.get_policies_tls.return_value = Mock(items=[mock_tls_policy])

        result = generate_policies_dict(
            mock_array,
            quota_available=False,
            autodir_available=False,
            nfs_user_mapping=False,
        )

        assert result["tls-policy1"]["appliance_certificate"] == "nfs_server_cert"
        assert result["tls-policy1"]["client_certificates_required"] is True
        assert result["tls-policy1"]["enabled_tls_ciphers"] == [
            "TLS_AES_128_GCM_SHA256"
        ]
        assert result["tls-policy1"]["min_tls_version"] == "1.3"
        assert result["tls-policy1"]["tls_enforced_for"] == ["nfs"]
        assert (
            result["tls-policy1"]["trusted_client_certificate_authority"]
            == "nfs_client_ca"
        )
        assert result["tls-policy1"]["verify_client_certificate_trust"] is True

    def test_generate_policies_dict_network_access_rules(self):
        """A network-access policy reports its real rules, not an empty list

        Regression guard: this field was previously hardcoded to [] for every
        policy of this type, even when the policy had real rules configured.
        """
        mock_policy = Mock()
        mock_policy.name = "restricted"
        mock_policy.policy_type = "network-access"
        mock_policy.enabled = True
        mock_array = self._base_array(mock_policy)
        mock_rule = Mock()
        mock_rule.name = "rule1"
        mock_rule.index = 1
        mock_rule.effect = "deny"
        mock_rule.client = "10.20.30.0/24"
        mock_rule.interfaces = ["management-ssh"]
        mock_array.get_policies_network_access_rules.return_value = Mock(
            items=[mock_rule]
        )

        result = generate_policies_dict(
            mock_array,
            quota_available=False,
            autodir_available=False,
            nfs_user_mapping=False,
        )

        assert result["restricted"]["rules"] == [
            {
                "name": "rule1",
                "index": 1,
                "effect": "deny",
                "client": "10.20.30.0/24",
                "interfaces": ["management-ssh"],
            }
        ]

    def test_generate_policies_dict_network_access_no_rules(self):
        """A network-access policy with no rules reports an empty list, not an error"""
        mock_policy = Mock()
        mock_policy.name = "allow-all"
        mock_policy.policy_type = "network-access"
        mock_policy.enabled = True
        mock_array = self._base_array(mock_policy)
        mock_array.get_policies_network_access_rules.return_value = Mock(items=[])

        result = generate_policies_dict(
            mock_array,
            quota_available=False,
            autodir_available=False,
            nfs_user_mapping=False,
        )

        assert result["allow-all"]["rules"] == []


class TestGenerateClientsDict:
    """Test cases for generate_clients_dict function"""

    def test_generate_clients_dict_success(self):
        """Test generate_clients_dict returns expected API client info"""
        mock_array = Mock()

        # Mock API client
        mock_client = Mock()
        mock_client.name = "api-client-1"
        mock_client.enabled = True
        mock_client.id = "client-id-123"
        mock_client.key_id = "key-id-456"
        mock_client.issuer = "pure-storage"
        mock_client.max_role = "array_admin"
        mock_client.access_token_ttl_in_ms = 3600000
        mock_client.public_key = "ssh-rsa AAAA..."
        mock_client.access_policies = [Mock(name="full-access")]
        mock_array.get_api_clients.return_value = Mock(items=[mock_client])

        result = generate_clients_dict(mock_array)

        assert "api-client-1" in result
        assert result["api-client-1"]["enabled"] is True
        assert result["api-client-1"]["client_id"] == "client-id-123"
        assert result["api-client-1"]["access_token_ttl_seconds"] == 3600


class TestGenerateSoftwareDict:
    """Tests for generate_software_dict"""

    EMPTY = {
        "versions": {},
        "packages": {},
        "bundles": {},
        "checks": {},
        "patches": {},
        "installations": {},
        "installation_steps": {},
    }
    METHODS = (
        "get_software",
        "get_software_bundle",
        "get_software_check",
        "get_software_installations",
        "get_software_installation_steps",
        "get_software_patches",
        "get_software_patches_catalog",
        "get_software_versions",
    )

    @staticmethod
    def _item(**fields):
        """A record that, like an SDK model, has only the fields it was given"""
        item = Mock(spec=list(fields))
        for field, value in fields.items():
            setattr(item, field, value)
        return item

    @classmethod
    def _array(cls, **responses):
        """An array whose software reads return nothing unless given items"""
        array = Mock()
        for method in cls.METHODS:
            getattr(array, method).return_value = Mock(
                status_code=200, items=responses.get(method, [])
            )
        return array

    def test_each_endpoint_guarded_on_its_own_version(self):
        """Test an array too old for one endpoint still reports the others

        The endpoints arrived in 2.2, 2.5, 2.9 and 2.17, so a single floor
        would hide data an older array can serve.
        """
        from plugins.modules.purefa_info import generate_software_dict

        step = self._item(id="step-1", name="pre-upgrade check", checks=[])
        array = self._array(get_software_installation_steps=[step])

        out = generate_software_dict(array, "2.2")

        assert list(out["installation_steps"]) == ["step-1"]
        array.get_software.assert_called_once()
        array.get_software_installations.assert_called_once()
        array.get_software_bundle.assert_not_called()
        array.get_software_versions.assert_not_called()
        array.get_software_check.assert_not_called()
        array.get_software_patches_catalog.assert_not_called()
        array.get_software_patches.assert_not_called()

        generate_software_dict(array, "2.5")
        array.get_software_bundle.assert_called_once()
        array.get_software_check.assert_not_called()

        generate_software_dict(array, "2.9")
        array.get_software_check.assert_called_once()
        array.get_software_versions.assert_called_once()
        array.get_software_patches.assert_not_called()

    def test_every_group_on_a_current_array(self):
        from plugins.modules.purefa_info import generate_software_dict

        array = self._array(
            get_software_versions=[self._item(name="Purity//FA", version="6.12.5")],
            get_software=[self._item(id="205912", version="6.4.2")],
            get_software_bundle=[self._item(id="bundle-1")],
            get_software_check=[self._item(id="check-1")],
            get_software_patches_catalog=[self._item(name="patch-1")],
            get_software_installations=[self._item(id="install-1")],
            get_software_installation_steps=[self._item(id="step-1")],
        )

        out = generate_software_dict(array, "2.56")

        assert list(out["versions"]) == ["6.12.5"]
        assert list(out["packages"]) == ["205912"]
        assert list(out["bundles"]) == ["bundle-1"]
        assert list(out["checks"]) == ["check-1"]
        assert list(out["patches"]) == ["patch-1"]
        assert list(out["installations"]) == ["install-1"]
        assert list(out["installation_steps"]) == ["step-1"]

    def test_versions_keyed_on_version_not_name(self):
        """Every version is named after the software, so the name is no key"""
        from plugins.modules.purefa_info import generate_software_dict

        array = self._array(
            get_software_versions=[
                self._item(
                    name="Purity//FA",
                    version="6.12.5",
                    release_family="6.12",
                    upgrade_hops=["6.12.4", "6.12.5"],
                ),
                self._item(name="Purity//FA", version="6.12.6"),
            ]
        )

        out = generate_software_dict(array, "2.56")

        assert sorted(out["versions"]) == ["6.12.5", "6.12.6"]
        assert out["versions"]["6.12.5"] == {
            "name": "Purity//FA",
            "version": "6.12.5",
            "release_family": "6.12",
            "details": None,
            "upgrade_hops": ["6.12.4", "6.12.5"],
        }
        assert out["versions"]["6.12.6"]["upgrade_hops"] == []

    def test_packages_keyed_on_id_not_version(self):
        """A cancelled download stays listed, so one version can appear twice"""
        from plugins.modules.purefa_info import generate_software_dict

        plan = self._item(
            step_name="pre-upgrade check",
            hop_version="6.1.0",
            description="Run upgrade checks for pre-upgrade",
        )
        array = self._array(
            get_software=[
                self._item(
                    id="105340", name="Purity//FA", version="6.1.0", status="cancelled"
                ),
                self._item(
                    id="105534",
                    name="Purity//FA",
                    version="6.1.0",
                    status="installed",
                    progress=1.0,
                    upgrade_hops=["6.0.4", "6.1.0"],
                    upgrade_plan=[plan],
                ),
            ]
        )

        out = generate_software_dict(array, "2.56")

        assert sorted(out["packages"]) == ["105340", "105534"]
        assert out["packages"]["105340"]["status"] == "cancelled"
        assert out["packages"]["105340"]["upgrade_plan"] == []
        assert out["packages"]["105534"] == {
            "name": "Purity//FA",
            "version": "6.1.0",
            "status": "installed",
            "progress": 1.0,
            "details": None,
            "payload_id": None,
            "upgrade_hops": ["6.0.4", "6.1.0"],
            "upgrade_plan": [
                {
                    "step_name": "pre-upgrade check",
                    "hop_version": "6.1.0",
                    "description": "Run upgrade checks for pre-upgrade",
                }
            ],
        }

    def test_check_task_reports_each_check(self):
        from plugins.modules.purefa_info import generate_software_dict

        task = self._item(
            id="check-1",
            name="Purity//FA_6.4.4",
            status="failed",
            software_name="Purity//FA",
            software_version="6.4.4",
            software_upgrade_hops=["6.4.2", "6.4.4"],
            start_time=1682443260000,
            end_time=1682443500000,
            details="Finished checks",
            checks=[
                self._item(name="HardwareCheck", status="passed", details="ok"),
                self._item(name="UpgradeBlockerAlerts", status="failed"),
            ],
        )
        array = self._array(get_software_check=[task])

        out = generate_software_dict(array, "2.56")

        assert out["checks"]["check-1"] == {
            "name": "Purity//FA_6.4.4",
            "status": "failed",
            "software_name": "Purity//FA",
            "software_version": "6.4.4",
            "software_upgrade_hops": ["6.4.2", "6.4.4"],
            "start_time": 1682443260000,
            "end_time": 1682443500000,
            "details": "Finished checks",
            "checks": [
                {"name": "HardwareCheck", "status": "passed", "details": "ok"},
                {"name": "UpgradeBlockerAlerts", "status": "failed", "details": None},
            ],
        }

    def test_bundle_fields(self):
        from plugins.modules.purefa_info import generate_software_dict

        bundle = self._item(
            id="bundle-1",
            source="https://repo.example.com/purity.tar",
            status="downloading",
            download_progress=0.5,
            bytes_downloaded=50,
            bytes_total=100,
        )
        array = self._array(get_software_bundle=[bundle])

        out = generate_software_dict(array, "2.56")

        assert out["bundles"]["bundle-1"] == {
            "source": "https://repo.example.com/purity.tar",
            "status": "downloading",
            "software_name": None,
            "software_version": None,
            "download_progress": 0.5,
            "bytes_downloaded": 50,
            "bytes_total": 100,
            "created": None,
            "details": None,
        }

    def test_patch_status_comes_from_the_array_list(self):
        """The catalogue describes a patch but carries no status or progress"""
        from plugins.modules.purefa_info import generate_software_dict

        array = self._array(
            get_software_patches_catalog=[
                self._item(
                    name="patch-1",
                    description="Security patch",
                    alert_code=10283,
                    ha_reduction_required=False,
                ),
                self._item(name="patch-2", description="Not started"),
            ],
            get_software_patches=[
                self._item(name="patch-1", status="installed", progress=1.0),
                self._item(name="patch-3", status="downloading", progress=0.2),
            ],
        )

        out = generate_software_dict(array, "2.56")

        assert sorted(out["patches"]) == ["patch-1", "patch-2", "patch-3"]
        assert out["patches"]["patch-1"] == {
            "description": "Security patch",
            "details": None,
            "status": "installed",
            "progress": 1.0,
            "alert_code": 10283,
            "ha_reduction_required": False,
        }
        assert out["patches"]["patch-2"]["status"] is None
        assert out["patches"]["patch-3"] == {
            "description": None,
            "details": None,
            "status": "downloading",
            "progress": 0.2,
            "alert_code": None,
            "ha_reduction_required": None,
        }

    def test_installation_fields(self):
        from plugins.modules.purefa_info import generate_software_dict

        installation = self._item(
            id="install-1",
            name="Purity//FA_2023-02-23 11:47:13.022",
            status="paused",
            mode="interactive",
            software=self._item(id="205912", name="Purity//FA"),
            current_step_id="step-1",
            start_time=1677181633022,
            override_checks=[
                self._item(name="HostIOCheck", args="host01", persistent=True)
            ],
            upgrade_parameters=[self._item(name="parameter", value="on")],
        )
        array = self._array(get_software_installations=[installation])

        out = generate_software_dict(array, "2.56")

        assert out["installations"]["install-1"] == {
            "name": "Purity//FA_2023-02-23 11:47:13.022",
            "status": "paused",
            "mode": "interactive",
            "software": "205912",
            "current_step_id": "step-1",
            "start_time": 1677181633022,
            "end_time": None,
            "details": None,
            "override_checks": [
                {"name": "HostIOCheck", "args": "host01", "persistent": True}
            ],
            "upgrade_parameters": [{"name": "parameter", "value": "on"}],
        }

    def test_installation_steps_keyed_on_id_not_name(self):
        """Step names repeat across upgrades, so the id is the key"""
        from plugins.modules.purefa_info import generate_software_dict

        first = self._item(id="a", name="pre-upgrade check", checks=[])
        second = self._item(id="b", name="pre-upgrade check", checks=[])
        array = self._array(get_software_installation_steps=[first, second])

        out = generate_software_dict(array, "2.2")

        assert sorted(out["installation_steps"]) == ["a", "b"]

    def test_installation_step_reports_check_status_and_overridable(self):
        from plugins.modules.purefa_info import generate_software_dict

        step = self._item(
            id="step-1",
            name="pre-upgrade check",
            status="finished",
            hop_version="6.4.2",
            installation=self._item(id="install-1", name="Purity//FA_2023-02-23"),
            checks=[
                self._item(
                    name="HostIOCheck",
                    status="failed",
                    overridable=True,
                    details="No I/O to CT1.",
                ),
            ],
        )
        array = self._array(get_software_installation_steps=[step])

        out = generate_software_dict(array, "2.56")

        assert out["installation_steps"]["step-1"] == {
            "name": "pre-upgrade check",
            "description": None,
            "details": None,
            "status": "finished",
            "hop_version": "6.4.2",
            "installation": "Purity//FA_2023-02-23",
            "installation_id": "install-1",
            "start_time": None,
            "end_time": None,
            "checks": [
                {
                    "name": "HostIOCheck",
                    "status": "failed",
                    "overridable": True,
                    "details": "No I/O to CT1.",
                }
            ],
        }

    def test_a_failed_read_is_not_fatal(self):
        from plugins.modules.purefa_info import generate_software_dict

        array = Mock()
        for method in self.METHODS:
            getattr(array, method).return_value = Mock(status_code=400, items=[])

        out = generate_software_dict(array, "2.56")

        assert out == self.EMPTY
        for method in self.METHODS:
            getattr(array, method).assert_called_once()


class TestGenerateSupportDict:
    """Tests for generate_support_dict"""

    @staticmethod
    def _manifest_array(raw):
        array = Mock()
        item = Mock()
        item.system_manifest = raw
        array.get_support_system_manifest.return_value = Mock(
            status_code=200, items=[item]
        )
        array.get_support_diagnostics_details.return_value = Mock(
            status_code=200, items=[]
        )
        return array

    def test_manifest_is_summarised_not_copied(self):
        """Test only the header fields are kept

        The manifest is a single JSON document of tens of kilobytes, so the
        bulk of it is deliberately left out.
        """
        import json

        from plugins.modules.purefa_info import generate_support_dict

        raw = json.dumps(
            {
                "manifest_version": 1.0,
                "purity_version": "6.10.6",
                "array_name": "arrayone",
                "components": [{"a": 1}, {"b": 2}, {"c": 3}],
                "licensed_features": ["one"],
                "space": {"lots": "of detail"},
            }
        )

        out = generate_support_dict(self._manifest_array(raw), "2.56")

        assert out["manifest"]["purity_version"] == "6.10.6"
        assert out["manifest"]["array_name"] == "arrayone"
        assert out["manifest"]["component_count"] == 3
        assert out["manifest"]["raw_length"] == len(raw)
        # the bulky members are not carried through
        assert "components" not in out["manifest"]
        assert "space" not in out["manifest"]

    def test_unparseable_manifest_does_not_raise(self):
        from plugins.modules.purefa_info import generate_support_dict

        out = generate_support_dict(self._manifest_array("not json at all"), "2.56")

        assert out["manifest"]["purity_version"] is None
        assert out["manifest"]["raw_length"] == len("not json at all")

    def test_manifest_skipped_on_an_older_array(self):
        from plugins.modules.purefa_info import generate_support_dict

        array = self._manifest_array("{}")

        out = generate_support_dict(array, "2.40")

        assert out["manifest"] == {}
        array.get_support_system_manifest.assert_not_called()
        array.get_support_diagnostics_details.assert_called_once()

    def test_diagnostics_keyed_on_test_name(self):
        from plugins.modules.purefa_info import generate_support_dict

        diag = Mock()
        diag.test_name = "a check"
        diag.test_type = "hardware"
        diag.severity = "info"
        diag.result_details = "all good"
        array = Mock()
        array.get_support_diagnostics_details.return_value = Mock(
            status_code=200, items=[diag]
        )
        array.get_support_system_manifest.return_value = Mock(status_code=200, items=[])

        out = generate_support_dict(array, "2.56")

        assert out["diagnostics"]["a check"]["severity"] == "info"


class FakeModel:
    """Stands in for an SDK model, including its habit of raising on null"""

    def __init__(self, **fields):
        self._values = fields
        type(self).__fields__ = {k: None for k in fields}

    def __getattr__(self, name):
        values = self.__dict__.get("_values", {})
        if name in values:
            if values[name] is _NULL:
                raise AttributeError(name)
            return values[name]
        raise AttributeError(name)


_NULL = object()


class TestPlain:
    """Tests for _plain, which keeps SDK objects out of the module result"""

    def test_primitives_pass_through(self):
        from plugins.modules.purefa_info import _plain

        for value in (None, True, 1, 1.5, "text"):
            assert _plain(value) == value

    def test_nested_model_becomes_a_dict(self):
        """An SDK model cannot be serialised, so it has to be walked

        This is what took the replication gather down twice: lag is an object,
        and so is each of a pod's replication rates.
        """
        from plugins.modules.purefa_info import _plain

        lag = FakeModel(avg=1500, max=1500)

        assert _plain(lag) == {"avg": 1500, "max": 1500}

    def test_reference_reduces_to_its_name(self):
        from plugins.modules.purefa_info import _plain

        assert _plain(FakeModel(id="abc", name="pod1")) == "pod1"

    def test_null_field_does_not_raise(self):
        from plugins.modules.purefa_info import _plain

        assert _plain(FakeModel(avg=1, max=_NULL)) == {"avg": 1, "max": None}

    def test_lists_are_walked(self):
        from plugins.modules.purefa_info import _plain

        out = _plain([FakeModel(id="a", name="one"), FakeModel(id="b", name="two")])

        assert out == ["one", "two"]


class TestDirectoryQuotas:
    """Tests for add_directory_quotas"""

    @staticmethod
    def _files_info():
        return {"fs1": {"directories": {"dir1": {}}}}

    @staticmethod
    def _array(**responses):
        array = Mock()
        empty = Mock(status_code=200, items=[])
        for name in (
            "get_directory_quotas",
            "get_directory_user_quotas",
            "get_directory_group_quotas",
            "get_directories_users",
            "get_directories_groups",
        ):
            getattr(array, name).return_value = responses.get(name, empty)
        return array

    def test_quota_lands_on_the_right_directory(self):
        """A quota names its directory as filesystem colon directory"""
        from plugins.modules.purefa_info import add_directory_quotas

        quota = Mock()
        quota.directory = Mock()
        quota.directory.name = "fs1:dir1"
        quota.quota_limit = 1024
        quota.usage = 512
        quota.policy = Mock()
        quota.policy.name = "pol1"
        files_info = self._files_info()

        add_directory_quotas(
            self._array(get_directory_quotas=Mock(status_code=200, items=[quota])),
            files_info,
            "2.56",
        )

        quotas = files_info["fs1"]["directories"]["dir1"]["quotas"]
        assert len(quotas) == 1
        assert quotas[0]["quota_limit"] == 1024
        assert quotas[0]["policy"] == "pol1"

    def test_a_quota_for_an_unreported_directory_is_dropped(self):
        """Test a row that matches nothing does not invent a directory"""
        from plugins.modules.purefa_info import add_directory_quotas

        quota = Mock()
        quota.directory = Mock()
        quota.directory.name = "otherfs:otherdir"
        files_info = self._files_info()

        add_directory_quotas(
            self._array(get_directory_quotas=Mock(status_code=200, items=[quota])),
            files_info,
            "2.56",
        )

        assert files_info == {"fs1": {"directories": {"dir1": {}}}}

    def test_identity_views_skipped_on_an_older_array(self):
        """The user and group views arrived in 2.44"""
        from plugins.modules.purefa_info import add_directory_quotas

        array = self._array()

        add_directory_quotas(array, self._files_info(), "2.40")

        array.get_directory_quotas.assert_called_once()
        array.get_directory_user_quotas.assert_not_called()
        array.get_directories_users.assert_not_called()


class TestReplicationPerf:
    """Tests for generate_replication_perf_dict"""

    @staticmethod
    def _array(**responses):
        array = Mock()
        empty = Mock(status_code=200, items=[])
        for name in (
            "get_pod_replica_links_lag",
            "get_pod_replica_links_performance_replication",
            "get_pods_performance_replication",
            "get_protection_groups_performance_replication",
            "get_remote_protection_group_snapshots_transfer",
            "get_volume_snapshots_transfer",
        ):
            getattr(array, name).return_value = responses.get(name, empty)
        return array

    def test_lag_and_throughput_merge_on_the_same_link(self):
        """Both come from separate endpoints keyed on the same link id"""
        from plugins.modules.purefa_info import generate_replication_perf_dict

        lag = Mock()
        lag.id = "link-1"
        lag.lag = FakeModel(avg=1500, max=1500)
        throughput = Mock()
        throughput.id = "link-1"
        throughput.bytes_per_sec_total = 99

        out = generate_replication_perf_dict(
            self._array(
                get_pod_replica_links_lag=Mock(status_code=200, items=[lag]),
                get_pod_replica_links_performance_replication=Mock(
                    status_code=200, items=[throughput]
                ),
            ),
            "2.56",
        )

        link = out["pod_replica_links"]["link-1"]
        assert link["lag"] == {"avg": 1500, "max": 1500}
        assert link["bytes_per_sec_total"] == 99

    def test_local_and_remote_transfers_are_distinguished(self):
        from plugins.modules.purefa_info import generate_replication_perf_dict

        remote, local = Mock(), Mock()
        remote.name = "pgroup.snap"
        local.name = "vol.snap"

        out = generate_replication_perf_dict(
            self._array(
                get_remote_protection_group_snapshots_transfer=Mock(
                    status_code=200, items=[remote]
                ),
                get_volume_snapshots_transfer=Mock(status_code=200, items=[local]),
            ),
            "2.56",
        )

        assert out["snapshot_transfers"]["pgroup.snap"]["remote"] is True
        assert out["snapshot_transfers"]["vol.snap"]["remote"] is False

    def test_a_failed_read_is_not_fatal(self):
        from plugins.modules.purefa_info import generate_replication_perf_dict

        array = self._array(
            get_pod_replica_links_lag=Mock(status_code=400, items=[]),
            get_pods_performance_replication=Mock(status_code=400, items=[]),
        )

        out = generate_replication_perf_dict(array, "2.56")

        assert out["pod_replica_links"] == {}
        assert out["pods"] == {}


class TestGenerateServersDict:
    """Test cases for generate_servers_dict function"""

    def test_generate_servers_dict_success(self):
        """Test file server dict generation with all references and an attached interface"""
        mock_array = Mock()
        mock_module = Mock()

        mock_dns_ref = Mock()
        mock_dns_ref.name = "dns-config"
        mock_ds_ref = Mock()
        mock_ds_ref.name = "ds-config"
        mock_lds_ref = Mock()
        mock_lds_ref.name = "lds-config"

        mock_server = Mock()
        mock_server.name = "server1"
        mock_server.dns = [mock_dns_ref]
        mock_server.directory_services = [mock_ds_ref]
        mock_server.local_directory_service = mock_lds_ref

        mock_iface_ref = Mock()
        mock_iface_ref.name = "server1"
        mock_iface = Mock()
        mock_iface.name = "eth0"
        mock_iface.attached_servers = [mock_iface_ref]

        mock_array.get_servers.return_value = Mock(status_code=200, items=[mock_server])
        mock_array.get_network_interfaces.return_value = Mock(
            status_code=200, items=[mock_iface]
        )

        result = generate_servers_dict(mock_module, mock_array)

        assert "server1" in result
        assert result["server1"]["dns"] == "dns-config"
        assert result["server1"]["directory_service"] == "ds-config"
        assert result["server1"]["local_directory_service"] == "lds-config"
        assert result["server1"]["network_interfaces"] == ["eth0"]

    def test_generate_servers_dict_no_references(self):
        """Test file server with no DNS, DS, or LDS returns None for each"""
        mock_array = Mock()
        mock_module = Mock()

        mock_server = Mock()
        mock_server.name = "server1"
        mock_server.dns = []
        mock_server.directory_services = []
        mock_server.local_directory_service = None

        mock_iface = Mock()
        mock_iface.name = "eth0"
        mock_iface.attached_servers = []

        mock_array.get_servers.return_value = Mock(status_code=200, items=[mock_server])
        mock_array.get_network_interfaces.return_value = Mock(
            status_code=200, items=[mock_iface]
        )

        result = generate_servers_dict(mock_module, mock_array)

        assert result["server1"]["dns"] is None
        assert result["server1"]["directory_service"] is None
        assert result["server1"]["local_directory_service"] is None
        assert result["server1"]["network_interfaces"] == []

    def test_generate_servers_dict_interfaces_sorted(self):
        """Test that attached interfaces are returned in sorted order"""
        mock_array = Mock()
        mock_module = Mock()

        mock_server = Mock()
        mock_server.name = "server1"
        mock_server.dns = []
        mock_server.directory_services = []
        mock_server.local_directory_service = None

        def _iface(name):
            ref = Mock()
            ref.name = "server1"
            iface = Mock()
            iface.name = name
            iface.attached_servers = [ref]
            return iface

        mock_array.get_servers.return_value = Mock(status_code=200, items=[mock_server])
        mock_array.get_network_interfaces.return_value = Mock(
            status_code=200, items=[_iface("eth2"), _iface("eth0"), _iface("eth1")]
        )

        result = generate_servers_dict(mock_module, mock_array)

        assert result["server1"]["network_interfaces"] == ["eth0", "eth1", "eth2"]

    def test_generate_servers_dict_empty_list_skips_interface_call(self):
        """Test that get_network_interfaces is not called when no servers are configured"""
        mock_array = Mock()
        mock_module = Mock()
        mock_array.get_servers.return_value = Mock(status_code=200, items=[])

        generate_servers_dict(mock_module, mock_array)

        mock_array.get_network_interfaces.assert_not_called()
        mock_module.warn.assert_called_once()

    def test_generate_servers_dict_non_200_returns_empty(self):
        """Test that a non-200 response from get_servers returns an empty dict"""
        mock_array = Mock()
        mock_module = Mock()
        mock_array.get_servers.return_value = Mock(status_code=403, items=[])

        result = generate_servers_dict(mock_module, mock_array)

        assert result == {}
        mock_array.get_network_interfaces.assert_not_called()


class FakePgSnapshot:
    """Stand-in for the SDK's ProtectionGroupSnapshot model

    py-pure-client raises AttributeError for a field the array returned as
    null rather than returning None. Mock returns a value for every attribute,
    so a Mock-based test cannot tell a populated time_remaining from an absent
    one - which is the whole of issue #1078.
    """

    def __init__(self, name, **fields):
        self.name = name
        self._fields = fields

    def __getattr__(self, item):
        value = self._fields.get(item)
        if value is None:
            raise AttributeError(item)
        return value


class FakePgSnapshotTransfer:
    """Stand-in for the SDK's ProtectionGroupSnapshotTransfer model

    Its declared fields are id, name, completed, data_transferred, destroyed,
    physical_bytes_written, progress, started and context - neither created nor
    time_remaining is among them, at any REST version.
    """

    def __init__(self, name, **fields):
        self.name = name
        self._fields = fields

    def __getattr__(self, item):
        value = self._fields.get(item)
        if value is None:
            raise AttributeError(item)
        return value


def _snapshot_array(snapshots=None, transfers=None, snapshots_status=200):
    """A mock array answering the two protection group snapshot endpoints"""
    array = Mock()
    array.get_protection_group_snapshots.return_value = Mock(
        status_code=snapshots_status, items=snapshots or []
    )
    array.get_protection_group_snapshots_transfer.return_value = Mock(
        status_code=200, items=transfers or []
    )
    return array


class TestPgroupSnapshotsByName:
    """Issue #1078 - indexing the snapshots that carry created"""

    def test_snapshots_are_indexed_by_name(self):
        array = _snapshot_array(
            snapshots=[FakePgSnapshot("pg1.1"), FakePgSnapshot("pg1.2")]
        )

        index = _pgroup_snapshots_by_name(array)

        assert sorted(index) == ["pg1.1", "pg1.2"]

    def test_a_non_200_gives_an_empty_index(self):
        """An array with no protection group snapshots answers 400"""
        array = _snapshot_array(snapshots=[], snapshots_status=400)

        assert _pgroup_snapshots_by_name(array) == {}

    def test_the_read_is_unfiltered(self):
        """Destroyed snapshots are the only ones carrying time_remaining"""
        array = _snapshot_array(snapshots=[])

        _pgroup_snapshots_by_name(array)

        array.get_protection_group_snapshots.assert_called_once_with()


class TestPgroupSnapsDict:
    """Issue #1078 - created and time_remaining come from the snapshot"""

    def test_created_is_reported_from_the_snapshot(self):
        """The regression: it was hardcoded to None from 1.37.0 onwards"""
        snapshot = FakePgSnapshot("pg1.1", created=1717443224368, destroyed=False)
        array = _snapshot_array(snapshots=[snapshot])

        snaps = _pgroup_snaps_dict(array, "pg1", {"pg1.1": snapshot})

        assert snaps["pg1.1"]["created"] == 1717443224368

    def test_a_live_snapshot_has_no_time_remaining(self):
        """The array omits it until the snapshot is destroyed"""
        snapshot = FakePgSnapshot("pg1.1", created=1717443224368, destroyed=False)

        snaps = _pgroup_snaps_dict(
            _snapshot_array(snapshots=[snapshot]), "pg1", {"pg1.1": snapshot}
        )

        assert snaps["pg1.1"]["time_remaining"] is None

    def test_a_destroyed_snapshot_reports_time_remaining(self):
        snapshot = FakePgSnapshot(
            "pg1.1", created=1717443224368, destroyed=True, time_remaining=86400000
        )

        snaps = _pgroup_snaps_dict(
            _snapshot_array(snapshots=[snapshot]), "pg1", {"pg1.1": snapshot}
        )

        assert snaps["pg1.1"]["time_remaining"] == 86400000
        assert snaps["pg1.1"]["destroyed"] is True

    def test_a_snapshot_with_no_transfer_record_is_still_reported(self):
        """A protection group with no replication target has none of them"""
        snapshot = FakePgSnapshot("pg1.1", created=1717443224368, destroyed=False)
        array = _snapshot_array(snapshots=[snapshot], transfers=[])

        snaps = _pgroup_snaps_dict(array, "pg1", {"pg1.1": snapshot})

        assert "pg1.1" in snaps
        assert snaps["pg1.1"]["created"] == 1717443224368
        for field in (
            "started",
            "completed",
            "data_transferred",
            "physical_bytes_written",
            "progress",
        ):
            assert snaps["pg1.1"][field] is None, field

    def test_transfer_detail_is_merged_in(self):
        snapshot = FakePgSnapshot("pg1.1", created=1717443224368, destroyed=False)
        transfer = FakePgSnapshotTransfer(
            "pg1.1",
            started=1773870567000,
            completed=1773870570000,
            data_transferred=184,
            physical_bytes_written=0,
            progress=1.0,
            destroyed=False,
        )
        array = _snapshot_array(snapshots=[snapshot], transfers=[transfer])

        snaps = _pgroup_snaps_dict(array, "pg1", {"pg1.1": snapshot})

        assert snaps["pg1.1"] == {
            "time_remaining": None,
            "created": 1717443224368,
            "started": 1773870567000,
            "completed": 1773870570000,
            "physical_bytes_written": 0,
            "data_transferred": 184,
            "progress": 1.0,
            "destroyed": False,
        }

    def test_an_unreplicated_transfer_record_reports_nulls_not_errors(self):
        """Every transfer field raises AttributeError until it replicates"""
        snapshot = FakePgSnapshot("pg1.1", created=1717443224368, destroyed=False)
        transfer = FakePgSnapshotTransfer("pg1.1", destroyed=False)
        array = _snapshot_array(snapshots=[snapshot], transfers=[transfer])

        snaps = _pgroup_snaps_dict(array, "pg1", {"pg1.1": snapshot})

        assert snaps["pg1.1"]["progress"] is None
        assert snaps["pg1.1"]["created"] == 1717443224368

    def test_destroyed_falls_back_to_the_snapshot(self):
        """The transfer record used to be read without a default"""
        snapshot = FakePgSnapshot("pg1.1", created=1, destroyed=True, time_remaining=5)
        transfer = FakePgSnapshotTransfer("pg1.1")
        array = _snapshot_array(snapshots=[snapshot], transfers=[transfer])

        snaps = _pgroup_snaps_dict(array, "pg1", {"pg1.1": snapshot})

        assert snaps["pg1.1"]["destroyed"] is True

    def test_another_groups_snapshots_are_not_claimed(self):
        """A pod or realm name means one group name can prefix another"""
        mine = FakePgSnapshot("test.1", created=1, destroyed=False)
        theirs = FakePgSnapshot("test::simon.1", created=2, destroyed=False)
        index = {"test.1": mine, "test::simon.1": theirs}
        array = _snapshot_array(snapshots=[mine, theirs])

        snaps = _pgroup_snaps_dict(array, "test", index)

        assert sorted(snaps) == ["test.1"]

    def test_a_transfer_with_no_snapshot_still_appears(self):
        """Neither endpoint is assumed to be a superset of the other"""
        transfer = FakePgSnapshotTransfer("pg1.1", progress=0.5, destroyed=False)
        array = _snapshot_array(snapshots=[], transfers=[transfer])

        snaps = _pgroup_snaps_dict(array, "pg1", {})

        assert snaps["pg1.1"]["progress"] == 0.5
        assert snaps["pg1.1"]["created"] is None


class TestPgroupsDictSnaps:
    """Issue #1078 through the two dict builders that report snaps"""

    def _array(self, snapshot, transfers=None):
        array = Mock()
        array.get_rest_version.return_value = "2.38"
        space = Mock(
            snapshots=0,
            shared=0,
            data_reduction=1.0,
            thin_provisioning=0,
            total_physical=0,
            total_provisioned=0,
            total_reduction=1.0,
            unique=0,
            virtual=0,
            replication=0,
            used_provisioned=0,
        )
        pgroup = Mock()
        pgroup.name = "pg1"
        pgroup.source = Mock(name="local")
        pgroup.snapshot_schedule = Mock(frequency=3600, enabled=True, at=None)
        pgroup.replication_schedule = Mock(
            frequency=86400, enabled=False, at=None, blackout=Mock(start=None, end=None)
        )
        pgroup.source_retention = Mock(per_day=2, days=7, all_for_sec=86400)
        pgroup.target_retention = Mock(per_day=1, days=30, all_for_sec=86400)
        pgroup.space = space
        pgroup.time_remaining = 86400000
        pgroup.eradication_config = Mock(manual_eradication=False)
        pgroup.retention_lock = None
        array.get_protection_groups.return_value = Mock(status_code=200, items=[pgroup])
        array.get_protection_group_snapshots.return_value = Mock(
            status_code=200, items=[snapshot]
        )
        array.get_protection_group_snapshots_transfer.return_value = Mock(
            status_code=200, items=transfers or []
        )
        for endpoint in (
            "get_protection_groups_volumes",
            "get_protection_groups_hosts",
            "get_protection_groups_host_groups",
            "get_protection_groups_targets",
            "get_protection_groups_tags",
        ):
            getattr(array, endpoint).return_value = Mock(items=[])
        return array

    def test_live_pgroups_report_created(self):
        """With a transfer record present, the entry existed all along - it
        was created that came back null, which is what issue #1078 reported"""
        snapshot = FakePgSnapshot("pg1.1", created=1717443224368, destroyed=False)
        transfer = FakePgSnapshotTransfer("pg1.1", progress=1.0, destroyed=False)

        result = generate_pgroups_dict(self._array(snapshot, [transfer]))

        snap = result["pg1"]["snaps"]["pg1.1"]
        assert snap["created"] == 1717443224368
        assert snap["progress"] == 1.0

    def test_live_pgroups_report_a_snapshot_with_no_transfer(self):
        """A group with no replication target has no transfer records at all"""
        snapshot = FakePgSnapshot("pg1.1", created=1717443224368, destroyed=False)

        result = generate_pgroups_dict(self._array(snapshot))

        assert result["pg1"]["snaps"]["pg1.1"]["created"] == 1717443224368

    def test_deleted_pgroups_report_created_and_time_remaining(self):
        """The same bug existed in the deleted protection group builder"""
        snapshot = FakePgSnapshot(
            "pg1.1", created=1717443224368, destroyed=True, time_remaining=86400000
        )

        transfer = FakePgSnapshotTransfer("pg1.1", destroyed=True)

        result = generate_del_pgroups_dict(self._array(snapshot, [transfer]))

        snap = result["pg1"]["snaps"]["pg1.1"]
        assert snap["created"] == 1717443224368
        assert snap["time_remaining"] == 86400000


class TestMainDefaultSection:
    """The default section is kept whenever minimum or all was asked for"""

    @staticmethod
    def _run(subset):
        mock_module = Mock()
        mock_module.params = {"gather_subset": subset}
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        with patch(
            "plugins.modules.purefa_info.AnsibleModule", return_value=mock_module
        ), patch(
            "plugins.modules.purefa_info.get_array", return_value=mock_array
        ), patch(
            "plugins.modules.purefa_info.LooseVersion", side_effect=float
        ), patch(
            "plugins.modules.purefa_info.generate_default_dict",
            return_value={"array_model": "FA-X70R3"},
        ), patch(
            "plugins.modules.purefa_info.generate_apps_dict", return_value={}
        ):
            main()
        return mock_module.exit_json.call_args[1]["purefa_info"]

    def test_minimum_and_apps_keeps_default(self):
        """[minimum, apps] used to lose the default section it asked for"""
        info = self._run(["minimum", "apps"])
        assert "default" in info
        assert "apps" in info

    def test_apps_alone_drops_default(self):
        info = self._run(["apps"])
        assert "default" not in info
        assert "apps" in info


class TestMainFusionVersionGates:
    """fleet is read from REST 2.38, presets and workloads only from 2.40

    py-pure-client defines get_presets_workload and get_workloads from
    FA_2_40, so dispatching them at 2.38 or 2.39 was an AttributeError.
    """

    @staticmethod
    def _run(rest_version):
        mock_module = Mock()
        mock_module.params = {"gather_subset": ["fleet", "presets", "workloads"]}
        mock_array = Mock()
        mock_array.get_rest_version.return_value = rest_version
        mock_array.get_fleets.return_value = Mock(status_code=200, items=[])
        mock_array.get_presets_workload.return_value = Mock(status_code=200, items=[])
        mock_array.get_workloads.return_value = Mock(status_code=200, items=[])
        with patch(
            "plugins.modules.purefa_info.AnsibleModule", return_value=mock_module
        ), patch("plugins.modules.purefa_info.get_array", return_value=mock_array):
            main()
        return mock_array, mock_module.exit_json.call_args[1]["purefa_info"]

    def test_presets_and_workloads_skipped_at_2_39(self):
        mock_array, info = self._run("2.39")
        mock_array.get_fleets.assert_called_once_with()
        mock_array.get_presets_workload.assert_not_called()
        mock_array.get_workloads.assert_not_called()
        assert "fleet" in info
        assert "presets" not in info
        assert "workloads" not in info

    def test_presets_and_workloads_gathered_at_2_40(self):
        mock_array, info = self._run("2.40")
        mock_array.get_fleets.assert_called_once_with()
        mock_array.get_presets_workload.assert_called_once_with()
        mock_array.get_workloads.assert_called_once_with()
        assert info["fleet"] == {}
        assert info["presets"] == {}
        assert info["workloads"] == {}


class TestPerformanceAttributesAreOptional:
    """Performance models on Purity 6.10 lack the usec_per_mirrored_write_op
    family, which raised AttributeError when read directly
    """

    @staticmethod
    def _perf(name):
        # Only a few of the fields the module reports are present
        perf = Mock(
            spec=["name", "reads_per_sec", "writes_per_sec", "usec_per_read_op"]
        )
        perf.name = name
        perf.reads_per_sec = 10
        perf.writes_per_sec = 20
        perf.usec_per_read_op = 300
        return perf

    def test_hgroups_performance_tolerates_missing_fields(self):
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_hgroup = Mock()
        mock_hgroup.name = "hg1"
        mock_hgroup.space = Mock()
        mock_array.get_host_groups.return_value = Mock(items=[mock_hgroup])
        mock_array.get_host_groups_tags.return_value = Mock(items=[])
        mock_array.get_host_groups_performance.return_value = Mock(
            items=[self._perf("hg1")]
        )
        mock_array.get_connections.return_value = Mock(items=[])
        mock_array.get_host_groups_hosts.return_value = Mock(items=[])
        mock_array.get_host_groups_protection_groups.return_value = Mock(items=[])

        result = generate_hgroups_dict(mock_array, performance=True)

        performance = result["hg1"]["performance"]
        assert performance["reads_per_sec"] == 10
        assert performance["usec_per_read_op"] == 300
        assert performance["usec_per_mirrored_write_op"] is None
        assert performance["san_usec_per_mirrored_write_op"] is None

    def test_array_performance_tolerates_missing_fields(self):
        mock_array = Mock()
        mock_array.get_arrays_performance.return_value = Mock(
            items=[self._perf("array")]
        )

        result = generate_perf_dict(mock_array)

        assert result["reads_per_sec"] == 10
        assert result["usec_per_mirrored_write_op"] is None
        assert result["queue_depth"] == 0


class TestPerformanceKeysReadMatchingAttributes:
    """Each performance key reads the attribute of the same name

    The qos_rate_limit_usec_per_read_op / _write_op keys used to read the
    _mirrored_write_op / _read_op attributes, and local_queue_usec_per_op
    read bytes_per_write (copy-paste errors).
    """

    @staticmethod
    def _perf(name):
        perf = Mock()
        perf.name = name
        perf.qos_rate_limit_usec_per_mirrored_write_op = 1
        perf.qos_rate_limit_usec_per_read_op = 2
        perf.qos_rate_limit_usec_per_write_op = 3
        perf.local_queue_usec_per_op = 4
        perf.bytes_per_write = 5
        return perf

    def test_array_performance_keys(self):
        mock_array = Mock()
        mock_array.get_arrays_performance.return_value = Mock(
            items=[self._perf("array")]
        )

        result = generate_perf_dict(mock_array)

        assert result["qos_rate_limit_usec_per_mirrored_write_op"] == 1
        assert result["qos_rate_limit_usec_per_read_op"] == 2
        assert result["qos_rate_limit_usec_per_write_op"] == 3
        assert result["local_queue_usec_per_op"] == 4
        assert result["bytes_per_write"] == 5

    def test_hgroups_performance_keys(self):
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.38"
        mock_hgroup = Mock()
        mock_hgroup.name = "hg1"
        mock_hgroup.space = Mock()
        mock_array.get_host_groups.return_value = Mock(items=[mock_hgroup])
        mock_array.get_host_groups_tags.return_value = Mock(items=[])
        mock_array.get_host_groups_performance.return_value = Mock(
            items=[self._perf("hg1")]
        )
        mock_array.get_connections.return_value = Mock(items=[])
        mock_array.get_host_groups_hosts.return_value = Mock(items=[])
        mock_array.get_host_groups_protection_groups.return_value = Mock(items=[])

        result = generate_hgroups_dict(mock_array, performance=True)

        performance = result["hg1"]["performance"]
        assert performance["qos_rate_limit_usec_per_mirrored_write_op"] == 1
        assert performance["qos_rate_limit_usec_per_read_op"] == 2
        assert performance["qos_rate_limit_usec_per_write_op"] == 3


class TestGenerateRlDictRecoveryPoint:
    def test_recovery_point_is_reported(self):
        """hasattr was tested on the list of links, so this was always None"""
        mock_array = Mock()
        mock_link = Mock()
        mock_link.local_pod = Mock()
        mock_link.local_pod.name = "pod1"
        mock_link.remote_pod = Mock()
        mock_link.remote_pod.name = "pod1"
        mock_link.remotes = [Mock()]
        mock_link.status = "replicating"
        mock_link.direction = "outbound"
        mock_link.recovery_point = 1609459200000
        mock_link.lag = 1000
        mock_array.get_pod_replica_links.return_value = Mock(items=[mock_link])

        result = generate_rl_dict(mock_array)

        assert result["pod1"]["recovery_point"] is not None
        assert result["pod1"]["recovery_point"].startswith("202")

    def test_link_without_recovery_point_reports_none(self):
        mock_array = Mock()
        mock_link = Mock(
            spec=["local_pod", "remote_pod", "remotes", "status", "direction"]
        )
        mock_link.local_pod = Mock()
        mock_link.local_pod.name = "pod1"
        mock_link.remote_pod = Mock()
        mock_link.remote_pod.name = "pod1"
        mock_link.remotes = [Mock()]
        mock_link.status = "replicating"
        mock_link.direction = "outbound"
        mock_array.get_pod_replica_links.return_value = Mock(items=[mock_link])

        result = generate_rl_dict(mock_array)

        assert result["pod1"]["recovery_point"] is None


class TestGenerateDefaultDictBanner:
    @patch("plugins.modules.purefa_info.LooseVersion")
    def test_banner_is_reported(self, mock_loose_version):
        """purefa_banner's text can be read back"""
        mock_loose_version.side_effect = float
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.0"
        for method in (
            "get_virtual_machines",
            "get_virtual_machine_snapshots",
            "get_policies_snapshot",
            "get_policies_nfs",
            "get_policies_smb",
            "get_file_systems",
            "get_directories",
            "get_directory_exports",
            "get_directory_snapshots",
            "get_volume_groups",
            "get_array_connections",
            "get_pods",
            "get_hosts",
            "get_volume_snapshots",
            "get_volumes",
            "get_protection_groups",
            "get_host_groups",
            "get_admins",
            "get_maintenance_windows",
        ):
            getattr(mock_array, method).return_value = Mock(items=[])
        mock_array.get_array_connections_connection_key.return_value = Mock(
            items=[Mock(connection_key="ABC123")]
        )
        mock_array.get_controllers.return_value = Mock(items=[Mock(model="FA-X70R3")])
        array_data = Mock(version="6.10.6", banner="Authorised users only")
        array_data.name = "test-array"
        mock_array.get_arrays.return_value = Mock(items=[array_data])
        mock_array.get_support.return_value = Mock(
            items=[Mock(remote_assist_status="enabled")]
        )
        mock_array.get_fleets.return_value = Mock(status_code=404, items=[])

        result = generate_default_dict(mock_array)

        assert result["banner"] == "Authorised users only"


class TestGeneratePoliciesDictManagementAccess:
    def test_management_access_rules_and_strategy_reported(self):
        """management-access policies got rules: [] and no strategy"""
        mock_policy = Mock()
        mock_policy.name = "realm_admins"
        mock_policy.policy_type = "management-access"
        mock_policy.enabled = True
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.56"
        mock_array.get_policies.return_value = Mock(items=[mock_policy])
        mock_array.get_directories_policies.return_value = Mock(items=[])
        rule = Mock()
        rule.role = Mock()
        rule.role.name = "storage"
        rule.scope = Mock()
        rule.scope.name = "myrealm"
        rule.scope.resource_type = "realms"
        ma_policy = Mock()
        ma_policy.aggregation_strategy = "least-common-permissions"
        ma_policy.rules = [rule]
        mock_array.get_policies_management_access.return_value = Mock(
            status_code=200, items=[ma_policy]
        )

        result = generate_policies_dict(
            mock_array,
            quota_available=False,
            autodir_available=False,
            nfs_user_mapping=False,
        )

        mock_array.get_policies_management_access.assert_called_once_with(
            names=["realm_admins"]
        )
        assert result["realm_admins"]["aggregation_strategy"] == (
            "least-common-permissions"
        )
        assert result["realm_admins"]["rules"] == [
            {"role": "storage", "scope": "myrealm", "resource_type": "realms"}
        ]

    def test_management_access_lookup_failure_leaves_empty_rules(self):
        mock_policy = Mock()
        mock_policy.name = "realm_admins"
        mock_policy.policy_type = "management-access"
        mock_policy.enabled = True
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.56"
        mock_array.get_policies.return_value = Mock(items=[mock_policy])
        mock_array.get_directories_policies.return_value = Mock(items=[])
        mock_array.get_policies_management_access.return_value = Mock(
            status_code=400, items=[]
        )

        result = generate_policies_dict(
            mock_array,
            quota_available=False,
            autodir_available=False,
            nfs_user_mapping=False,
        )

        assert result["realm_admins"]["rules"] == []
        assert "aggregation_strategy" not in result["realm_admins"]


class TestDirectoryExports:
    """Exports are read once, unfiltered, and grouped by directory

    Seen on hardware: get_directory_exports(directory_names=[...]) returned
    nothing for every directory on an array serving live NFS exports.
    """

    @staticmethod
    def _export(name, directory, server=None):
        export = Mock()
        export.export_name = name
        export.enabled = True
        export.directory = Mock()
        export.directory.name = directory
        export.policy = Mock()
        export.policy.name = "nfs-policy"
        export.policy.resource_type = "policies/nfs"
        export.server = Mock()
        export.server.name = server
        return export

    def test_exports_grouped_by_directory(self):
        mock_array = Mock()
        mock_array.get_directory_exports.return_value = Mock(
            status_code=200,
            items=[
                self._export("share1", "fs1:dir1", "server1"),
                self._export("share2", "fs1:dir1", "server2"),
                self._export("other", "fs1:dir2"),
            ],
        )

        result = _directory_exports_by_name(mock_array)

        mock_array.get_directory_exports.assert_called_once_with()
        assert [e["export_name"] for e in result["fs1:dir1"]] == ["share1", "share2"]
        assert result["fs1:dir1"][0] == {
            "enabled": True,
            "export_name": "share1",
            "policy": {"name": "nfs-policy", "type": "policies/nfs"},
            "server": "server1",
        }
        assert result["fs1:dir2"][0]["server"] is None

    def test_error_response_yields_no_exports(self):
        mock_array = Mock()
        mock_array.get_directory_exports.return_value = Mock(status_code=400)

        assert _directory_exports_by_name(mock_array) == {}

    @patch("plugins.modules.purefa_info.LooseVersion", side_effect=LooseVersion)
    def test_filesystems_dict_reports_exports(self, mock_lv):
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.54"
        mock_fs = Mock()
        mock_fs.name = "fs1"
        mock_fs.destroyed = False
        mock_array.get_file_systems.return_value = Mock(items=[mock_fs])
        mock_dir = Mock()
        mock_dir.name = "fs1:dir1"
        mock_dir.directory_name = "dir1"
        mock_dir.path = "/dir1"
        mock_dir.destroyed = False
        mock_dir.limited_by = None
        mock_array.get_directories.return_value = Mock(items=[mock_dir])
        mock_array.get_directories_policies.return_value = Mock(items=[])
        mock_array.get_directory_exports.return_value = Mock(
            status_code=200, items=[self._export("share1", "fs1:dir1", "server1")]
        )

        result = generate_filesystems_dict(mock_array, performance=False)

        exports = result["fs1"]["directories"]["dir1"]["exports"]
        assert [e["export_name"] for e in exports] == ["share1"]
        # No per-directory filtered read any more
        mock_array.get_directory_exports.assert_called_once_with()


class TestSaml2SsoDict:
    """config.saml2sso reports every IdP keyed by name, not only the first"""

    @staticmethod
    def _idp(name, enabled, url):
        idp = Mock()
        idp.name = name
        idp.enabled = enabled
        idp.array_url = "https://array.example.com"
        idp.idp = Mock()
        idp.idp.url = url
        idp.idp.encrypt_assertion_enabled = False
        idp.idp.sign_request_enabled = True
        idp.idp.metadata_url = url + "/metadata"
        idp.sp = Mock()
        idp.sp.decryption_credential = None
        idp.sp.signing_credential = Mock()
        idp.sp.signing_credential.name = "sign-cred"
        return idp

    def test_all_idps_reported(self):
        result = _saml2sso_dict(
            [
                self._idp("okta", True, "https://okta.example.com"),
                self._idp("azure", False, "https://login.example.com"),
            ]
        )

        assert sorted(result) == ["azure", "okta"]
        assert result["okta"]["enabled"] is True
        assert result["okta"]["idp"]["url"] == "https://okta.example.com"
        assert result["okta"]["idp"]["sign_enabled"] is True
        assert result["okta"]["sp"] == {"decrypt_cred": None, "sign_cred": "sign-cred"}
        assert result["azure"]["enabled"] is False

    def test_no_idps(self):
        assert _saml2sso_dict([]) == {}


class TestPolicyFieldsAdded:
    """Password and smb policies report the fields they used to omit"""

    @staticmethod
    def _base_array(mock_policy):
        mock_array = Mock()
        mock_array.get_rest_version.return_value = "2.54"
        mock_array.get_policies.return_value = Mock(items=[mock_policy])
        mock_array.get_directories_policies.return_value = Mock(items=[])
        return mock_array

    def test_password_policy_ages_and_attempts(self):
        mock_policy = Mock()
        mock_policy.name = "pwd"
        mock_policy.policy_type = "password"
        mock_policy.enabled = True
        mock_array = self._base_array(mock_policy)
        pwd = Mock()
        pwd.enabled = True
        pwd.enforce_dictionary_check = True
        pwd.enforce_username_check = False
        pwd.lockout_duration = 60000
        pwd.password_history = 5
        pwd.min_character_groups = 3
        pwd.min_characters_per_group = 1
        pwd.min_password_length = 12
        pwd.max_login_attempts = 5
        pwd.min_password_age = 86400000
        pwd.max_password_age = 7776000000
        mock_array.get_policies_password.return_value = Mock(items=[pwd])

        result = generate_policies_dict(
            mock_array,
            quota_available=False,
            autodir_available=False,
            nfs_user_mapping=False,
        )

        assert result["pwd"]["max_login_attempts"] == 5
        assert result["pwd"]["min_password_age"] == 86400000
        assert result["pwd"]["max_password_age"] == 7776000000
        assert result["pwd"]["min_password_length"] == 12

    def test_password_policy_fields_default_when_absent(self):
        mock_policy = Mock()
        mock_policy.name = "pwd"
        mock_policy.policy_type = "password"
        mock_policy.enabled = True
        mock_array = self._base_array(mock_policy)
        pwd = Mock(
            spec=[
                "enabled",
                "enforce_dictionary_check",
                "enforce_username_check",
                "min_character_groups",
                "min_characters_per_group",
                "min_password_length",
            ]
        )
        pwd.enabled = True
        pwd.enforce_dictionary_check = True
        pwd.enforce_username_check = False
        pwd.min_character_groups = 3
        pwd.min_characters_per_group = 1
        pwd.min_password_length = 12
        mock_array.get_policies_password.return_value = Mock(items=[pwd])

        result = generate_policies_dict(
            mock_array,
            quota_available=False,
            autodir_available=False,
            nfs_user_mapping=False,
        )

        assert result["pwd"]["max_login_attempts"] is None
        assert result["pwd"]["min_password_age"] is None
        assert result["pwd"]["max_password_age"] is None

    def test_smb_policy_enumeration_and_availability(self):
        mock_policy = Mock()
        mock_policy.name = "smb1"
        mock_policy.policy_type = "smb"
        mock_policy.enabled = True
        mock_array = self._base_array(mock_policy)
        smb = Mock()
        smb.access_based_enumeration_enabled = True
        smb.continuous_availability_enabled = False
        mock_array.get_policies_smb.return_value = Mock(status_code=200, items=[smb])
        rule = Mock()
        rule.client = "*"
        rule.smb_encryption_required = True
        rule.anonymous_access_allowed = False
        mock_array.get_policies_smb_client_rules.return_value = Mock(items=[rule])

        result = generate_policies_dict(
            mock_array,
            quota_available=False,
            autodir_available=False,
            nfs_user_mapping=False,
        )

        assert result["smb1"]["access_based_enumeration_enabled"] is True
        assert result["smb1"]["continuous_availability_enabled"] is False
        assert result["smb1"]["rules"] == [
            {
                "client": "*",
                "smb_encryption_required": True,
                "anonymous_access_allowed": False,
            }
        ]

    def test_smb_policy_error_response_keeps_rules(self):
        mock_policy = Mock()
        mock_policy.name = "smb1"
        mock_policy.policy_type = "smb"
        mock_policy.enabled = True
        mock_array = self._base_array(mock_policy)
        mock_array.get_policies_smb.return_value = Mock(status_code=400)
        mock_array.get_policies_smb_client_rules.return_value = Mock(items=[])

        result = generate_policies_dict(
            mock_array,
            quota_available=False,
            autodir_available=False,
            nfs_user_mapping=False,
        )

        assert "access_based_enumeration_enabled" not in result["smb1"]
        assert result["smb1"]["rules"] == []


def _unset(**fields):
    """An SDK model with only these fields set

    py-pure-client raises AttributeError when a field the array left out is
    read; a plain Mock answers every attribute and hides that.
    """
    model = Mock(spec=list(fields))
    for key, value in fields.items():
        setattr(model, key, value)
    return model


def _pgroup_array(source_retention, target_retention, rest_version="2.54"):
    """An array with one protection group that has the given retention"""
    array = Mock()
    array.get_rest_version.return_value = rest_version
    pgroup = Mock()
    pgroup.name = "pg1"
    pgroup.source = None
    pgroup.snapshot_schedule = Mock(frequency=3600, enabled=True, at=None)
    pgroup.replication_schedule = Mock(
        frequency=86400, enabled=False, at=None, blackout=Mock(start=None, end=None)
    )
    pgroup.source_retention = source_retention
    pgroup.target_retention = target_retention
    array.get_protection_groups.return_value = Mock(items=[pgroup])
    array.get_protection_group_snapshots_transfer.return_value = Mock(
        status_code=200, items=[]
    )
    array.get_protection_groups_volumes.return_value = Mock(items=[])
    array.get_protection_groups_hosts.return_value = Mock(items=[])
    array.get_protection_groups_host_groups.return_value = Mock(items=[])
    array.get_protection_groups_targets.return_value = Mock(items=[])
    array.get_protection_groups_tags.return_value = Mock(items=[])
    return array


class TestUnsetFieldsDoNotCrash:
    """Fields the array leaves out, each seen to end a gather in a traceback"""

    DAILY = dict(per_day=1, days=7, all_for_sec=86400)

    def test_pgroup_with_a_retention_period_other_than_a_day(self):
        """The array returns no per_day for such a group"""
        source = _unset(
            days=7, all_for_sec=86400, per_period=4, period_length_ms=3600000
        )
        array = _pgroup_array(source, _unset(**self.DAILY))

        result = generate_pgroups_dict(array)["pg1"]

        assert result["per_day"] is None
        assert result["per_period"] == 4
        assert result["period_length_ms"] == 3600000
        assert result["days"] == 7
        assert result["target_per_day"] == 1
        assert result["target_days"] == 7
        assert result["target_all_for"] == 86400

    def test_pgroup_that_keeps_snapshots_forever(self):
        """days -1 is returned as no days at all"""
        target = _unset(per_day=1, all_for_sec=86400)
        array = _pgroup_array(_unset(**self.DAILY), target)

        result = generate_pgroups_dict(array)["pg1"]

        assert result["days"] == 7
        assert result["target_days"] == -1

    def test_destroyed_pgroup_with_unset_retention(self):
        array = _pgroup_array(_unset(all_for_sec=86400), _unset(**self.DAILY))

        result = generate_del_pgroups_dict(array)["pg1"]

        assert result["per_day"] is None
        assert result["days"] == -1

    def test_days_stay_unset_before_keep_forever_existed(self):
        from plugins.modules.purefa_info import _retention

        assert _retention(_unset(per_day=1, all_for_sec=1), "2.46")["days"] is None
        assert _retention(None, "2.54") == {
            "per_day": None,
            "days": -1,
            "all_for": None,
            "per_period": None,
            "period_length_ms": None,
        }

    def _pod_array(self, pod_arrays, rest_version="2.35"):
        array = Mock()
        array.get_rest_version.return_value = rest_version
        pod = Mock()
        pod.name = "pod1"
        pod.failover_preferences = []
        pod.arrays = pod_arrays
        pod.source = None
        array.get_pods.return_value = Mock(items=[pod])
        array.get_pods_tags.return_value = Mock(items=[])
        return array

    def test_pod_array_without_member_before_rest_2_36(self):
        """PodArrayStatus has no member below REST 2.36"""
        pod_array = _unset(id="id-1", name="array1", pre_elected=False, status="online")

        live = generate_pods_dict(self._pod_array([pod_array]), performance=False)
        gone = generate_del_pods_dict(self._pod_array([pod_array]))

        for result in (live, gone):
            assert result["pod1"]["arrays"][0]["name"] == "array1"
            assert result["pod1"]["arrays"][0]["type"] == "arrays"

    def test_pod_array_member_is_used_when_present(self):
        member = _unset(name="array1", resource_type="remote-arrays")
        pod_array = _unset(id="id-1", name="ignored", member=member, status="online")

        result = generate_pods_dict(
            self._pod_array([pod_array], "2.54"), performance=False
        )

        assert result["pod1"]["arrays"][0]["name"] == "array1"
        assert result["pod1"]["arrays"][0]["type"] == "remote-arrays"
        assert result["pod1"]["arrays"][0]["pre_elected"] is False

    def test_each_pod_array_reports_its_own_mediator_status(self):
        """Both entries used to carry the first array's status"""
        first = _unset(id="1", name="a", status="online", mediator_status="online")
        second = _unset(
            id="2", name="b", status="online", mediator_status="unreachable"
        )

        result = generate_pods_dict(
            self._pod_array([first, second], "2.54"), performance=False
        )

        assert [entry["mediator_status"] for entry in result["pod1"]["arrays"]] == [
            "online",
            "unreachable",
        ]

    def test_app_node_is_named_by_its_app(self):
        """AppNode has no name; a second node does not replace the first"""
        array = Mock()
        app = _unset(name="offload", enabled=True, version="1.0")
        array.get_apps.return_value = Mock(items=[app])
        array.get_apps_nodes.return_value = Mock(
            items=[
                _unset(app=_unset(name="offload"), index=0, vnc=["10.0.0.1:5900"]),
                _unset(app=_unset(name="offload"), index=1),
                _unset(app=_unset(name="not-listed"), index=0),
            ]
        )

        result = generate_apps_dict(array)

        assert list(result) == ["offload"]
        assert result["offload"]["index"] == 0
        assert result["offload"]["vnc"] == ["10.0.0.1:5900"]

    def test_capacity_before_rest_2_9_has_no_replication_field(self):
        array = Mock()
        array.get_rest_version.return_value = "2.8"
        array.get_arrays.return_value = Mock(items=[Mock(capacity=1000)])
        space = _unset(
            data_reduction=2.0,
            shared=1,
            snapshots=2,
            system=3,
            thin_provisioning=0.5,
            total_physical=400,
            total_provisioned=5000,
            total_reduction=4.0,
            unique=5,
        )
        array.get_arrays_space.return_value = Mock(
            items=[_unset(space=space, parity=1.0)]
        )

        result = generate_capacity_dict(array)

        assert result["free_space"] == 600
        assert result["provisioned_space"] == 5000
        assert result["replication"] == 0
        assert result["capacity_installed"] is None

    def test_alert_without_a_created_time(self):
        """The fallback set updated instead of created: UnboundLocalError"""
        array = Mock()
        array.get_alerts.return_value = Mock(
            items=[_unset(name="alert1", updated=1700000000000, state="open")]
        )

        result = generate_alerts_dict(array)["alert1"]

        assert result["created"] == ""
        assert result["updated"] != ""
        assert result["state"] == "open"
        assert result["severity"] is None

    def test_topology_group_without_context_or_parent(self):
        array = Mock()
        array.get_topology_groups.return_value = Mock(
            status_code=200, items=[_unset(name="tg1", id="id-1")]
        )
        array.get_topology_groups_members.return_value = Mock(status_code=200, items=[])

        result = generate_tgroups_dict(array)

        assert result["tg1"]["context"] is None
        assert result["tg1"]["parent_topology_group"] is None

    def test_refused_topology_group_read_is_no_groups(self):
        array = Mock()
        array.get_topology_groups.return_value = Mock(status_code=403, spec=[])

        assert generate_tgroups_dict(array) == {}

    def test_tag_of_an_object_that_was_not_listed(self):
        """Created, renamed or destroyed between the listing and the tag read"""
        from plugins.modules.purefa_info import _add_tag

        info = {"vol1": {"tags": []}}
        _add_tag(info, Mock(resource=Mock(name="x"), key="k", value="v"))
        known = Mock(key="k", value="v", copyable=True, namespace="default")
        known.resource.name = "vol1"
        _add_tag(info, known)

        assert info == {
            "vol1": {
                "tags": [
                    {"key": "k", "value": "v", "copyable": True, "namespace": "default"}
                ]
            }
        }

    def test_realm_tags_are_not_read_before_rest_2_41(self):
        """The getter does not exist at REST 2.39 and 2.40"""
        for rest_version, called in (("2.40", False), ("2.41", True)):
            array = Mock()
            array.get_rest_version.return_value = rest_version
            array.get_realms.return_value = Mock(items=[])
            array.get_realms_tags.return_value = Mock(items=[])

            assert generate_realms_dict(array, performance=False) == {}
            assert array.get_realms_tags.called is called

    def test_directory_quotas_are_not_read_before_rest_2_7(self):
        from plugins.modules.purefa_info import add_directory_quotas

        array = Mock()

        add_directory_quotas(array, {}, "2.6")

        array.get_directory_quotas.assert_not_called()

    def test_missing_transfer_time_is_none(self):
        from plugins.modules.purefa_info import _utc_time

        assert _utc_time(None) is None
        assert _utc_time(0) == "1970-01-01 00:00:00 UTC"


class TestConfigRoleMappings:
    """config.directory_service_roles, which crashed on a custom policy"""

    @patch("plugins.modules.purefa_info.LooseVersion", side_effect=LooseVersion)
    def test_mapping_bound_to_a_custom_policy_has_no_role(self, mock_lv):
        module, array = _config_array()
        array.get_directory_services_roles.return_value = Mock(
            items=[
                _unset(
                    name="realm-admins",
                    group="realm-admins",
                    group_base="ou=groups",
                    role=_unset(),
                    management_access_policies=[_unset(name="realm-policy")],
                )
            ]
        )

        result = generate_config_dict(module, array)

        assert result["directory_service_roles"] == {
            "realm-admins": {
                "group": "realm-admins",
                "group_base": "ou=groups",
                "role": None,
                "management_access_policies": ["realm-policy"],
            }
        }

    @patch("plugins.modules.purefa_info.LooseVersion", side_effect=LooseVersion)
    def test_mapping_before_rest_2_30_is_keyed_by_its_role(self, mock_lv):
        module, array = _config_array()
        array.get_directory_services_roles.return_value = Mock(
            items=[_unset(group="admins", role=_unset(name="array_admin"))]
        )

        result = generate_config_dict(module, array)

        assert result["directory_service_roles"] == {
            "array_admin": {
                "group": "admins",
                "group_base": None,
                "role": "array_admin",
                "management_access_policies": [],
            }
        }

    @patch("plugins.modules.purefa_info.LooseVersion", side_effect=LooseVersion)
    def test_dns_before_rest_2_15_has_no_name_or_service(self, mock_lv):
        module, array = _config_array()
        array.get_dns.return_value = Mock(
            items=[_unset(domain="example.com", nameservers=["8.8.8.8"])]
        )

        result = generate_config_dict(module, array)

        assert result["dns"] == {
            "management": {
                "name": None,
                "services": [],
                "nameservers": ["8.8.8.8"],
                "domain": "example.com",
                "source": None,
            }
        }


REFUSED = AttributeError("'ErrorResponse' object has no attribute 'items'")


class TestRefusedReadsLeaveSubsetsOut:
    """A read the array refuses leaves a subset out instead of ending the run

    Seen on hardware: a realm-scoped administrator got a traceback for the
    default subset and thirteen others.
    """

    def _run(self, subsets, hardware_status=200, **effects):
        from plugins.modules.purefa_info import main as info_main

        module = Mock()
        module.params = {"gather_subset": subsets}
        array = Mock()
        array.get_rest_version.return_value = "2.54"
        array.get_hardware.return_value = Mock(status_code=hardware_status)
        names = (
            "generate_default_dict",
            "generate_restricted_default_dict",
            "generate_capacity_dict",
            "generate_interfaces_dict",
        )
        patches = [
            patch("plugins.modules.purefa_info.AnsibleModule", return_value=module),
            patch("plugins.modules.purefa_info.get_array", return_value=array),
        ]
        for name in names:
            effect = effects.get(name, {"ok": name})
            if isinstance(effect, Exception):
                patches.append(
                    patch("plugins.modules.purefa_info." + name, side_effect=effect)
                )
            else:
                patches.append(
                    patch("plugins.modules.purefa_info." + name, return_value=effect)
                )
        for item in patches:
            item.start()
        try:
            info_main()
        finally:
            for item in patches:
                item.stop()
        return module, array, module.exit_json.call_args[1]["purefa_info"]

    def test_nothing_refused_means_no_warning_and_no_extra_request(self):
        module, array, info = self._run(["capacity", "interfaces"])

        assert sorted(info) == ["capacity", "interfaces"]
        module.warn.assert_not_called()
        array.get_hardware.assert_not_called()

    def test_refused_read_leaves_the_subset_out(self):
        module, array, info = self._run(
            ["capacity", "interfaces"], generate_capacity_dict=REFUSED
        )

        assert sorted(info) == ["interfaces"]
        assert "Left out: capacity." in module.warn.call_args[0][0]

    def test_missing_field_is_still_a_defect_for_an_array_administrator(self):
        import pytest

        with pytest.raises(AttributeError):
            self._run(
                ["capacity"],
                hardware_status=200,
                generate_capacity_dict=AttributeError("encryption"),
            )

    def test_missing_field_is_expected_for_a_realm_scoped_identity(self):
        """It is shown records with fields left out"""
        module, array, info = self._run(
            ["capacity", "interfaces"],
            hardware_status=403,
            generate_capacity_dict=AttributeError("encryption"),
        )

        assert sorted(info) == ["interfaces"]
        array.get_hardware.assert_called_once_with(limit=1)

    def test_default_falls_back_to_what_the_identity_can_read(self):
        module, array, info = self._run(
            ["minimum"],
            generate_default_dict=REFUSED,
            generate_restricted_default_dict={"array_name": "array1"},
        )

        assert info == {"default": {"array_name": "array1"}}
        warning = module.warn.call_args[0][0]
        assert "Left out: nothing." in warning
        assert "Reduced: default." in warning

    def test_restricted_default_counts_what_can_be_listed(self):
        from plugins.modules.purefa_info import generate_restricted_default_dict

        array = Mock()
        array.get_rest_version.return_value = "2.54"
        record = Mock(spec=["name", "version"])
        record.name = "array1"
        record.version = "6.10.6"
        array.get_arrays.return_value = Mock(status_code=200, items=[record])
        for getter in (
            "get_hosts",
            "get_host_groups",
            "get_volume_snapshots",
            "get_volume_groups",
            "get_protection_groups",
        ):
            getattr(array, getter).return_value = Mock(
                status_code=403, spec=["status_code"]
            )
        array.get_volumes.return_value = Mock(status_code=200, items=[Mock(), Mock()])
        array.get_pods.return_value = Mock(status_code=200, items=[Mock()])

        assert generate_restricted_default_dict(array) == {
            "api_versions": "2.54",
            "array_name": "array1",
            "purity_version": "6.10.6",
            "hosts": 0,
            "hostgroups": 0,
            "volumes": 2,
            "snapshots": 0,
            "volume_groups": 0,
            "protection_groups": 0,
            "pods": 1,
        }


ANTIVIRUS = {
    "antivirus_policy_evaluation_usec_per_read_op": 1,
    "antivirus_queue_usec_per_read_op": 2,
    "antivirus_scan_usec_per_read_op": 3,
    "antivirus_usec_per_read_op": 6,
}


def _host(**fields):
    host = Mock(spec=["name", "host_group", "chap", "preferred_arrays", "is_local"])
    host.name = "host1"
    host.host_group = None
    host.chap = Mock(spec=[])
    host.preferred_arrays = []
    host.is_local = False
    for key, value in fields.items():
        setattr(host, key, value)
    return host


def _host_array(host):
    array = Mock()
    array.get_rest_version.return_value = "2.38"
    array.get_hosts.return_value = Mock(items=[host])
    array.get_hosts_performance_balance.return_value = Mock(items=[])
    array.get_ports_initiators.return_value = Mock(items=[])
    array.get_connections.return_value = Mock(status_code=200, items=[])
    return array


class TestRest260:
    """The fields and the endpoint that REST 2.60 added"""

    def test_array_performance_reports_antivirus_latency(self):
        array = Mock()
        array.get_arrays_performance.return_value = Mock(items=[Mock(**ANTIVIRUS)])

        result = generate_perf_dict(array)

        assert {key: result[key] for key in ANTIVIRUS} == ANTIVIRUS

    def test_antivirus_latency_is_none_where_the_array_does_not_report_it(self):
        array = Mock()
        array.get_arrays_performance.return_value = Mock(
            items=[Mock(spec=["reads_per_sec"], reads_per_sec=5)]
        )

        result = generate_perf_dict(array)

        assert result["reads_per_sec"] == 5
        assert {key: result[key] for key in ANTIVIRUS} == dict.fromkeys(ANTIVIRUS)

    def test_pod_performance_reports_antivirus_latency(self):
        array = Mock()
        array.get_rest_version.return_value = "2.38"
        pod = Mock(failover_preferences=[], arrays=[])
        pod.name = "pod1"
        perf = Mock(**ANTIVIRUS)
        perf.name = "pod1"
        array.get_pods.return_value = Mock(items=[pod])
        array.get_pods_performance.return_value = Mock(items=[perf])

        result = generate_pods_dict(array, performance=True)

        performance = result["pod1"]["performance"]
        assert {key: performance[key] for key in ANTIVIRUS} == ANTIVIRUS

    @patch("plugins.modules.purefa_info.LooseVersion", side_effect=LooseVersion)
    def test_directory_performance_reports_antivirus_latency(self, mock_lv):
        array = Mock()
        array.get_rest_version.return_value = "2.38"
        filesystem = Mock(destroyed=False)
        filesystem.name = "fs1"
        directory = Mock(directory_name="dir1", destroyed=False)
        directory.name = "fs1:dir1"
        array.get_file_systems.return_value = Mock(items=[filesystem])
        array.get_directories.return_value = Mock(status_code=200, items=[directory])
        array.get_directories_policies.return_value = Mock(status_code=200, items=[])
        array.get_directory_exports.return_value = Mock(status_code=200, items=[])
        array.get_directories_performance.return_value = Mock(
            status_code=200, items=[Mock(**ANTIVIRUS)]
        )

        result = generate_filesystems_dict(array, performance=True)

        performance = result["fs1"]["directories"]["dir1"]["performance"]
        assert {key: performance[key] for key in ANTIVIRUS} == ANTIVIRUS
        array.get_directories_performance.assert_called_once_with(names=["fs1:dir1"])

    def test_host_reports_nvme_stretch(self):
        array = _host_array(_host(nvme_stretch="allow-only-with-fleet"))

        result = generate_host_dict(array, performance=False)

        assert result["host1"]["nvme_stretch"] == "allow-only-with-fleet"

    def test_host_nvme_stretch_is_none_where_the_array_does_not_report_it(self):
        array = _host_array(_host())

        result = generate_host_dict(array, performance=False)

        assert result["host1"]["nvme_stretch"] is None

    @patch("plugins.modules.purefa_info.LooseVersion", side_effect=LooseVersion)
    def test_config_reports_the_nvme_configuration(self, mock_lv):
        module, array = _config_array()
        array.get_rest_version.return_value = "2.60"
        stretch = Mock(status="enabling", status_details="Synchronizing")
        array.get_arrays_nvme_config.return_value = Mock(
            status_code=200,
            items=[Mock(nvme_stretch_allow_only_with_fleet=stretch)],
        )

        result = generate_config_dict(module, array)

        assert result["nvme"] == {
            "stretch_allow_only_with_fleet": {
                "status": "enabling",
                "status_details": "Synchronizing",
            }
        }

    @patch("plugins.modules.purefa_info.LooseVersion", side_effect=LooseVersion)
    def test_config_has_no_nvme_configuration_before_rest_2_60(self, mock_lv):
        module, array = _config_array()
        array.get_rest_version.return_value = "2.59"

        result = generate_config_dict(module, array)

        assert "nvme" not in result
        array.get_arrays_nvme_config.assert_not_called()

    @patch("plugins.modules.purefa_info.LooseVersion", side_effect=LooseVersion)
    def test_config_leaves_out_an_nvme_configuration_the_array_refuses(self, mock_lv):
        module, array = _config_array()
        array.get_rest_version.return_value = "2.60"
        array.get_arrays_nvme_config.return_value = Mock(
            status_code=403, spec=["status_code"]
        )

        result = generate_config_dict(module, array)

        assert "nvme" not in result
