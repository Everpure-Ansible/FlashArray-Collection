#!/usr/bin/python
# -*- coding: utf-8 -*-

# (c) 2019, Simon Dodsley (simon@everpuredata.com)
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function

__metaclass__ = type

ANSIBLE_METADATA = {
    "metadata_version": "1.1",
    "status": ["preview"],
    "supported_by": "community",
}

DOCUMENTATION = r"""
---
module: purefa_info
version_added: '1.0.0'
short_description: Collect information from Everpure FlashArray
description:
  - Collect information from a Everpure Flasharray running the
    Purity//FA operating system. By default, the module will collect basic
    information including hosts, host groups, protection
    groups and volume counts. Additional information can be collected
    based on the configured set of arguments.
author:
  - Everpure ansible Team (@sdodsley) <pure-ansible-team@everpuredata.com>
options:
  gather_subset:
    description:
      - When supplied, this argument will define the information to be collected.
        Possible values for this include all, minimum, config, performance,
        capacity, network, subnet, interfaces, hgroups, pgroups, hosts,
        admins, volumes, snapshots, pods, replication, vgroups, offload, apps,
        arrays, certs, kmip, clients, policies, dir_snaps, filesystems,
        alerts, virtual_machines, subscriptions, realms, fleet, presets,
        workloads, tgroups, servers, software and support.
    type: list
    elements: str
    required: false
    default: minimum
notes:
  - An identity that is scoped to a realm may not read array-level objects.
    The subsets that need them are left out of the result, C(default) is
    reduced to the array name, version and object counts, and a warning names
    both. The subsets C(hosts), C(hgroups), C(volumes), C(vgroups), C(pgroups),
    C(pods), C(realms) and C(admins) report the objects of the realm.
  - The C(minimum), C(apps) and C(all) subsets return the array's replication
    connection key in C(default.connection_key). Treat the result as a secret
    and set C(no_log) on any task that prints it.
extends_documentation_fragment:
  - everpure.flasharray.everpure.fa
"""

EXAMPLES = r"""
- name: collect default set of information
  everpure.flasharray.purefa_info:
    fa_url: 10.10.10.2
    api_token: e31060a7-21fc-e277-6240-25983c6c4592
  register: array_info
- name: show the Purity//FA version from the default information
  debug:
    msg: "{{ array_info['purefa_info']['default']['purity_version'] }}"

- name: collect configuration and capacity information
  everpure.flasharray.purefa_info:
    gather_subset:
      - config
    fa_url: 10.10.10.2
    api_token: e31060a7-21fc-e277-6240-25983c6c4592
  register: array_info
- name: show configuration information
  debug:
    msg: "{{ array_info['purefa_info']['config'] }}"

- name: collect all information
  everpure.flasharray.purefa_info:
    gather_subset:
      - all
    fa_url: 10.10.10.2
    api_token: e31060a7-21fc-e277-6240-25983c6c4592
- name: show all information
  debug:
    msg: "{{ array_info['purefa_info'] }}"
"""

RETURN = r"""
purefa_info:
  description: Returns the information collected from the FlashArray
  returned: always
  type: dict
"""


from ansible.module_utils.basic import AnsibleModule
from ansible_collections.everpure.flasharray.plugins.module_utils.purefa import (
    get_array,
    purefa_argument_spec,
)
from ansible_collections.everpure.flasharray.plugins.module_utils.version import (
    LooseVersion,
)

from datetime import datetime
import json
import time

SEC_TO_DAY = 86400000
ENCRYPTION_STATUS_API_VERSION = "2.6"
DIR_QUOTA_API_VERSION = "2.7"
SHARED_CAP_API_VERSION = "2.9"
PURE_OUI = "naa.624a9370"
SAFE_MODE_VERSION = "2.10"
PER_PG_VERSION = "2.13"
SAML2_VERSION = "2.11"
NFS_USER_MAP_VERSION = "2.15"
DEFAULT_PROT_API_VERSION = "2.16"
VM_VERSION = "2.14"
VLAN_VERSION = "2.17"
NEIGHBOR_API_VERSION = "2.22"
POD_QUOTA_VERSION = "2.23"
AUTODIR_API_VERSION = "2.24"
SUBS_API_VERSION = "2.26"
NSID_API_VERSION = "2.27"
NFS_SECURITY_VERSION = "2.29"
UPTIME_API_VERSION = "2.30"
TLS_CONNECTION_API_VERSION = "2.33"
PWD_POLICY_API_VERSION = "2.34"
RA_API_VERSION = "2.35"
DSROLE_POLICY_API_VERSION = "2.36"
CONTEXT_API_VERSION = "2.38"
# Fusion presets and workloads arrived two versions after fleets
WORKLOAD_API_VERSION = "2.40"
QUOTA_API_VERSION = "2.42"
TAGS_API_VERSION = "2.39"
REALM_TAGS_API_VERSION = "2.41"
RETENTION_PERIOD_API_VERSION = "2.47"
TGROUP_API_VERSION = "2.54"
# QoS realms arrived one version after the QoS policy endpoint itself
POLICY_REALMS_API_VERSION = "2.55"
# bandwidth_floor and iops_floor joined the realm QoS object in this version
FLOOR_API_VERSION = "2.47"
# The support and software read endpoints each arrived separately
SOFTWARE_API_VERSION = "2.2"
SOFTWARE_BUNDLE_API_VERSION = "2.5"
SOFTWARE_CHECK_API_VERSION = "2.9"
SOFTWARE_PATCHES_API_VERSION = "2.17"
SUPPORT_DIAGS_API_VERSION = "2.36"
SUPPORT_MANIFEST_API_VERSION = "2.51"
# Directory user and group quotas, and the directory identity views,
# arrived together with the local users and groups they report on
DIR_IDENTITY_API_VERSION = "2.44"
SERVER_API_VERSION = "2.44"
# Replication throughput and lag, each on its own release
REPL_LAG_API_VERSION = "2.2"
PGROUP_REPL_PERF_API_VERSION = "2.1"
SNAP_TRANSFER_API_VERSION = "2.0"
NVME_CONFIG_API_VERSION = "2.60"
# Read latency added by antivirus scanning, reported from REST 2.60
ANTIVIRUS_PERF_FIELDS = (
    "antivirus_policy_evaluation_usec_per_read_op",
    "antivirus_queue_usec_per_read_op",
    "antivirus_scan_usec_per_read_op",
    "antivirus_usec_per_read_op",
)


def _is_cbs(array):
    """Is the selected array a Cloud Block Store"""
    model = list(array.get_hardware(filter="type='controller'").items)[0].model
    is_cbs = bool("CBS" in model)
    return is_cbs


def _items(res):
    """Return the items of an SDK response, or [] when the array refused it.

    Per-object lookups (the connections of a volume, the directories of a
    file system, the rules of a policy, ...) run after the listing that named
    the object.  On a busy array the object can be gone by then and the array
    answers 400, which the SDK returns as an ErrorResponse that has no
    ``items``; the gather then reports the object as it was listed instead
    of crashing.
    """
    status = getattr(res, "status_code", None)
    if isinstance(status, int) and status != 200:
        return []
    return list(getattr(res, "items", None) or [])


def _retention(retention, api_version):
    """The retention settings of a protection group, source or target side.

    The array leaves ``per_day`` unset for a group whose retention period is
    not one day, and ``days`` unset for a group that keeps its snapshots
    forever (set as ``days: -1``, reported here the same way). The SDK raises
    AttributeError when an unset field is read.
    """
    days = getattr(retention, "days", None)
    if days is None and LooseVersion(RETENTION_PERIOD_API_VERSION) <= LooseVersion(
        api_version
    ):
        days = -1
    return {
        "per_day": getattr(retention, "per_day", None),
        "days": days,
        "all_for": getattr(retention, "all_for_sec", None),
        "per_period": getattr(retention, "per_period", None),
        "period_length_ms": getattr(retention, "period_length_ms", None),
    }


def _add_tag(info, tag):
    """Attach a tag to the object it belongs to, if that object was listed.

    The tags are read after the objects, so a tagged object created, renamed
    or destroyed in between has no entry to attach to.
    """
    entry = info.get(tag.resource.name)
    if entry is not None:
        entry["tags"].append(
            {
                "key": tag.key,
                "value": tag.value,
                "copyable": tag.copyable,
                "namespace": tag.namespace,
            }
        )


def _pgroup_retention(pgroup, api_version):
    """Source and target retention of a protection group, as result keys"""
    keys = _retention(getattr(pgroup, "source_retention", None), api_version)
    target = _retention(getattr(pgroup, "target_retention", None), api_version)
    keys.update(("target_" + key, value) for key, value in target.items())
    return keys


def _utc_time(milliseconds):
    """A millisecond timestamp as text, None when the array reported none"""
    if milliseconds is None:
        return None
    return time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime(milliseconds / 1000)) + " UTC"


def _priority_adjustment(obj):
    """Return (operator, value) of an object's priority adjustment.

    Both fields are read with a default: Purity//FA 6.12 reports an unset
    adjustment as operator "=" with a null value, and the SDK raises
    AttributeError when a null field is read. An unset adjustment is
    reported as ("+", 0), which is how older Purity reports the same state,
    so the module's output does not change between releases.
    """
    adjustment = getattr(obj, "priority_adjustment", None)
    operator = getattr(adjustment, "priority_adjustment_operator", None)
    value = getattr(adjustment, "priority_adjustment_value", None)
    if value is None:
        return "+", 0
    return operator or "+", value


def generate_restricted_default_dict(array):
    """The default section for an identity that may not read array-level objects

    A realm-scoped administrator is refused the hardware, support, network
    and file listings and is shown only part of the array record, so this
    reports the array, the REST version and the counts of what it can list.
    """
    arrays = _items(array.get_arrays())
    array_data = arrays[0] if arrays else None
    default_info = {
        "api_versions": array.get_rest_version(),
        "array_name": getattr(array_data, "name", None),
        "purity_version": getattr(array_data, "version", None),
    }
    for key, getter in (
        ("hosts", "get_hosts"),
        ("hostgroups", "get_host_groups"),
        ("volumes", "get_volumes"),
        ("snapshots", "get_volume_snapshots"),
        ("volume_groups", "get_volume_groups"),
        ("protection_groups", "get_protection_groups"),
        ("pods", "get_pods"),
    ):
        default_info[key] = len(_items(getattr(array, getter)()))
    return default_info


def generate_default_dict(array):
    default_info = {}
    api_version = array.get_rest_version()
    default_info["api_versions"] = api_version
    if LooseVersion(VM_VERSION) <= LooseVersion(api_version):
        default_info["virtual_machines"] = len(
            getattr(array.get_virtual_machines(vm_type="vvol"), "items", [])
        )
        default_info["virtual_machine_snaps"] = len(
            getattr(array.get_virtual_machine_snapshots(vm_type="vvol"), "items", [])
        )
    default_info["snapshot_policies"] = len(
        getattr(array.get_policies_snapshot(), "items", []) or []
    )
    default_info["nfs_policies"] = len(
        getattr(array.get_policies_nfs(), "items", []) or []
    )
    default_info["smb_policies"] = len(
        getattr(array.get_policies_smb(), "items", []) or []
    )
    default_info["filesystems"] = len(
        getattr(array.get_file_systems(), "items", []) or []
    )
    default_info["directories"] = len(
        getattr(array.get_directories(), "items", []) or []
    )
    default_info["exports"] = len(
        getattr(array.get_directory_exports(), "items", []) or []
    )
    default_info["directory_snapshots"] = len(
        getattr(array.get_directory_snapshots(), "items", []) or []
    )
    if LooseVersion(DIR_QUOTA_API_VERSION) <= LooseVersion(api_version):
        default_info["quota_policies"] = len(
            getattr(array.get_policies_quota(), "items", []) or []
        )
    if LooseVersion(PWD_POLICY_API_VERSION) <= LooseVersion(api_version):
        default_info["password_policies"] = len(
            getattr(array.get_policies_password(), "items", []) or []
        )
    array_data = list(array.get_arrays().items)[0]
    # The login banner, as set by purefa_banner; absent when none is set
    default_info["banner"] = getattr(array_data, "banner", None)
    if LooseVersion(ENCRYPTION_STATUS_API_VERSION) <= LooseVersion(api_version):
        encryption = array_data.encryption
        default_info["encryption_enabled"] = encryption.data_at_rest.enabled
        if default_info["encryption_enabled"]:
            default_info["encryption_algorithm"] = encryption.data_at_rest.algorithm
            default_info["encryption_module_version"] = encryption.module_version
        eradication = array_data.eradication_config
        if LooseVersion(SUBS_API_VERSION) <= LooseVersion(api_version):
            default_info["service_mode"] = list(array.get_subscriptions().items)[
                0
            ].service
            default_info["eradication_disabled_days_timer"] = int(
                eradication.disabled_delay / SEC_TO_DAY
            )
            default_info["eradication_enabled_days_timer"] = int(
                eradication.enabled_delay / SEC_TO_DAY
            )
        eradication_delay = getattr(eradication, "eradication_delay", None)
        if eradication_delay is not None:
            default_info["eradication_days_timer"] = int(eradication_delay / SEC_TO_DAY)
        if LooseVersion(SAFE_MODE_VERSION) <= LooseVersion(api_version):
            if eradication.manual_eradication == "all-enabled":
                default_info["safe_mode"] = "Disabled"
            else:
                default_info["safe_mode"] = "Enabled"
        if LooseVersion(UPTIME_API_VERSION) <= LooseVersion(api_version):
            default_info["controller_uptime"] = []
            controllers = list(
                array.get_controllers(filter="type='array_controller'").items
            )
            timenow = datetime.fromtimestamp(time.time())
            for controller in controllers:
                mode_since = getattr(controller, "mode_since", None)
                if mode_since is not None:
                    boottime = datetime.fromtimestamp(mode_since / 1000)
                    delta = timenow - boottime
                    uptime = str(delta)
                else:
                    uptime = "unknown"
                default_info["controller_uptime"].append(
                    {
                        "controller": controller.name,
                        "uptime": uptime,
                    }
                )
    default_info["volume_groups"] = len(list(array.get_volume_groups().items))
    default_info["connected_arrays"] = len(list(array.get_array_connections().items))
    default_info["pods"] = len(list(array.get_pods().items))
    default_info["connection_key"] = list(
        array.get_array_connections_connection_key().items
    )[0].connection_key
    if (
        LooseVersion(TLS_CONNECTION_API_VERSION) <= LooseVersion(api_version)
        and default_info["connected_arrays"] > 0
    ):
        default_info["connection_paths"] = []
        connection_paths = list(array.get_array_connections_path().items)
        for path in connection_paths:
            default_info["connection_paths"].append(
                {
                    path.name: {
                        "local_port": getattr(path, "local_port", None),
                        "local_address": getattr(path, "local_address", None),
                        "remote_port": getattr(path, "remote_port", None),
                        "remote_address": getattr(path, "remote_address", None),
                        "status": getattr(path, "status", None),
                        "transport": getattr(path, "replication_transport", None),
                        "encryption": getattr(path, "encryption", None),
                        "encryption_mode": getattr(path, "encryption_mode", None),
                    }
                }
            )
    default_info["array_model"] = list(array.get_controllers().items)[0].model
    default_info["array_name"] = list(array.get_arrays().items)[0].name
    default_info["purity_version"] = list(array.get_arrays().items)[0].version
    default_info["hosts"] = len(list(array.get_hosts().items))
    default_info["snapshots"] = len(list(array.get_volume_snapshots().items))
    default_info["volumes"] = len(list(array.get_volumes().items))
    default_info["protection_groups"] = len(list(array.get_protection_groups().items))
    default_info["hostgroups"] = len(list(array.get_host_groups().items))
    default_info["admins"] = len(list(array.get_admins().items))
    support_info = list(array.get_support().items)[0]
    default_info["remote_assist"] = support_info.remote_assist_status
    if LooseVersion(RA_API_VERSION) <= LooseVersion(api_version):
        default_info["remote_assist_detail"] = {
            "remote_assist_duration": str(
                int(support_info.remote_assist_duration / 3600000)
            )
            + " hours",
        }
        if support_info.remote_assist_expires != 0:
            default_info["remote_assist_detail"]["remote_assist_expires"] = (
                time.strftime(
                    "%Y-%m-%d %H:%M:%S %Z",
                    time.gmtime(support_info.remote_assist_expires / 1000),
                )
            )
        else:
            default_info["remote_assist_detail"]["remote_assist_expires"] = None
        if support_info.remote_assist_opened != 0:
            default_info["remote_assist_detail"]["remote_assist_opened"] = (
                time.strftime(
                    "%Y-%m-%d %H:%M:%S %Z",
                    time.gmtime(support_info.remote_assist_opened / 1000),
                )
            )
        else:
            default_info["remote_assist_detail"]["remote_assist_opened"] = None

    maint_info = list(array.get_maintenance_windows().items)
    if maint_info:
        default_info["maintenance_window"] = [
            {
                "name": maint_info[0].name,
                "created": time.strftime(
                    "%a, %d %b %Y %H:%M:%S %Z",
                    time.localtime(maint_info[0].created / 1000),
                ),
                "expires": time.strftime(
                    "%a, %d %b %Y %H:%M:%S %Z",
                    time.localtime(maint_info[0].expires / 1000),
                ),
            }
        ]
    else:
        default_info["maintenance_window"] = []
    if LooseVersion(CONTEXT_API_VERSION) <= LooseVersion(api_version):
        res = array.get_fleets()
        if res.status_code == 200:
            if len(res.items) > 0:
                default_info["fleet"] = getattr(list(res.items)[0], "name", None)
    else:
        default_info["fleet"] = "Fusion not supported"
    return default_info


def _antivirus_perf(perf):
    """Antivirus read latency of a performance record, None where not reported"""
    return {field: getattr(perf, field, None) for field in ANTIVIRUS_PERF_FIELDS}


def generate_perf_dict(array):
    perf_data = list(array.get_arrays_performance().items)[0]
    perf_info = {
        "bytes_per_mirrored_write": getattr(
            perf_data, "bytes_per_mirrored_write", None
        ),
        "bytes_per_op": getattr(perf_data, "bytes_per_op", None),
        "bytes_per_read": getattr(perf_data, "bytes_per_read", None),
        "bytes_per_write": getattr(perf_data, "bytes_per_write", None),
        "local_queue_usec_per_op": getattr(perf_data, "local_queue_usec_per_op", None),
        "mirrored_write_bytes_per_sec": getattr(
            perf_data, "mirrored_write_bytes_per_sec", None
        ),
        "mirrored_writes_per_sec": getattr(perf_data, "mirrored_writes_per_sec", None),
        "others_per_sec": getattr(perf_data, "others_per_sec", None),
        "qos_rate_limit_usec_per_mirrored_write_op": getattr(
            perf_data, "qos_rate_limit_usec_per_mirrored_write_op", None
        ),
        "qos_rate_limit_usec_per_read_op": getattr(
            perf_data, "qos_rate_limit_usec_per_read_op", None
        ),
        "qos_rate_limit_usec_per_write_op": getattr(
            perf_data, "qos_rate_limit_usec_per_write_op", None
        ),
        "queue_usec_per_mirrored_write_op": getattr(
            perf_data, "queue_usec_per_mirrored_write_op", None
        ),
        "queue_usec_per_read_op": getattr(perf_data, "queue_usec_per_read_op", None),
        "queue_usec_per_write_op": getattr(perf_data, "queue_usec_per_write_op", None),
        "read_bytes_per_sec": getattr(perf_data, "read_bytes_per_sec", None),
        "reads_per_sec": getattr(perf_data, "reads_per_sec", None),
        "san_usec_per_mirrored_write_op": getattr(
            perf_data, "san_usec_per_mirrored_write_op", None
        ),
        "san_usec_per_read_op": getattr(perf_data, "san_usec_per_read_op", None),
        "san_usec_per_write_op": getattr(perf_data, "san_usec_per_write_op", None),
        "service_usec_per_mirrored_write_op": getattr(
            perf_data, "service_usec_per_mirrored_write_op", None
        ),
        "service_usec_per_read_op": getattr(
            perf_data, "service_usec_per_read_op", None
        ),
        "service_usec_per_write_op": getattr(
            perf_data, "service_usec_per_write_op", None
        ),
        "usec_per_mirrored_write_op": getattr(
            perf_data, "usec_per_mirrored_write_op", None
        ),
        "usec_per_other_op": getattr(perf_data, "usec_per_other_op", None),
        "usec_per_read_op": getattr(perf_data, "usec_per_read_op", None),
        "usec_per_write_op": getattr(perf_data, "usec_per_write_op", None),
        "write_bytes_per_sec": getattr(perf_data, "write_bytes_per_sec", None),
        "writes_per_sec": getattr(perf_data, "writes_per_sec", None),
        # These are legacy values. Return 0 for backwards compatibility
        "input_per_sec": 0,
        "output_per_sec": 0,
        "queue_depth": 0,
    }
    perf_info.update(_antivirus_perf(perf_data))
    return perf_info


def _saml2sso_dict(idps):
    """Report every SAML2 IdP, keyed by name"""
    saml_info = {}
    for idp in idps:
        entry = {
            "enabled": idp.enabled,
            "array_url": idp.array_url,
            "name": idp.name,
            "idp": {},
            "sp": {},
        }
        if hasattr(idp, "idp"):
            entry["idp"] = {
                "url": getattr(idp.idp, "url", None),
                "encrypt_enabled": idp.idp.encrypt_assertion_enabled,
                "sign_enabled": idp.idp.sign_request_enabled,
                "metadata_url": idp.idp.metadata_url,
            }
        if hasattr(idp, "sp"):
            entry["sp"] = {
                "decrypt_cred": getattr(
                    getattr(idp.sp, "decryption_credential", None), "name", None
                ),
                "sign_cred": getattr(
                    getattr(idp.sp, "signing_credential", None), "name", None
                ),
            }
        saml_info[idp.name] = entry
    return saml_info


def generate_config_dict(module, array):
    config_info = {}
    api_version = array.get_rest_version()
    array_info = list(array.get_arrays().items)[0]
    config_info["console_lock"] = ("disabled", "enabled")[
        array_info.console_lock_enabled
    ]
    alert_info = list(array.get_alert_watchers().items)
    config_info["smtp"] = []
    for watcher in alert_info:
        config_info["smtp"].append({"name": watcher.name, "enabled": watcher.enabled})
    # These are the alert watchers, not SMTP settings (those are in
    # smtp_servers). The smtp key stays for compatibility.
    config_info["alert_watchers"] = config_info["smtp"]
    snmp_info = list(array.get_snmp_managers().items)
    config_info["snmp"] = []
    snmp_agent = list(array.get_snmp_agents().items)[0]
    config_info["snmp"].append(
        {
            "name": snmp_agent.name,
            "host": "localhost",
            "version": snmp_agent.version,
            "user": getattr(snmp_agent.v3, "user", None),
            "auth_password": getattr(snmp_agent.v3, "auth_password", None),
            "auth_protocol": getattr(snmp_agent.v3, "auth_protocol", None),
            "privacy_password": getattr(snmp_agent.v3, "privacy_password", None),
            "privacy_protocol": getattr(snmp_agent.v3, "privacy_protocol", None),
            "notification": getattr(snmp_agent, "notification", None),
            "community": getattr(snmp_agent.v2c, "community", None),
        }
    )
    for manager in snmp_info:
        config_info["snmp"].append(
            {
                "name": manager.name,
                "host": manager.host,
                "version": manager.version,
                "user": getattr(manager.v3, "user", None),
                "auth_password": getattr(manager.v3, "auth_password", None),
                "auth_protocol": getattr(manager.v3, "auth_protocol", None),
                "privacy_password": getattr(manager.v3, "privacy_password", None),
                "privacy_protocol": getattr(manager.v3, "privacy_protocol", None),
                "notification": manager.notification,
                "community": getattr(manager.v2c, "community", None),
            }
        )
    config_info["snmp_v3_engine_id"] = snmp_agent.engine_id
    smtp_info = list(array.get_smtp_servers().items)[0]
    config_info["smtp_servers"] = {
        "name": smtp_info.name,
        "password": getattr(smtp_info, "password", ""),
        "user_name": getattr(smtp_info, "user_name", ""),
        "encryption_mode": getattr(smtp_info, "encryption_mode", ""),
        "relay_host": getattr(smtp_info, "relay_host", ""),
        "sender_domain": getattr(smtp_info, "sender_domain", ""),
    }
    smi_s = list(array.get_smi_s().items)[0]
    config_info["smi-s"] = {
        "slp_enabled": smi_s.slp_enabled,
        "wbem_https_enabled": smi_s.wbem_https_enabled,
    }
    # Add additional SMI-S section to help with formatting
    # issues caused by `-` in the dict name.
    config_info["smi_s"] = {
        "slp_enabled": smi_s.slp_enabled,
        "wbem_https_enabled": smi_s.wbem_https_enabled,
    }
    config_info["dns"] = {}
    dns_configs = list(array.get_dns().items)
    for config in dns_configs:
        # Keyed by service for the configurations that have one, and by name
        # for the ones created for file servers, which have no service
        # and neither before REST 2.15, where there is one configuration
        services = list(getattr(config, "services", None) or [])
        name = getattr(config, "name", None)
        key = services[0] if services else name or "management"
        config_info["dns"][key] = {
            "name": name,
            "services": services,
            "nameservers": getattr(config, "nameservers", None),
            "domain": getattr(config, "domain", None),
            "source": getattr(getattr(config, "source", None), "name", None),
        }
    if LooseVersion(SAML2_VERSION) <= LooseVersion(api_version):
        config_info["saml2sso"] = _saml2sso_dict(list(array.get_sso_saml2_idps().items))
    config_info["active_directory"] = {}
    res = array.get_active_directory()
    if res.status_code != 200:
        module.warn("FA-Files is not enabled on this array")
    else:
        ad_accounts = list(res.items)
        for ad_account in ad_accounts:
            ad_name = ad_account.name
            config_info["active_directory"][ad_name] = {
                "computer_name": ad_account.computer_name,
                "domain": ad_account.domain,
                "directory_servers": getattr(ad_account, "directory_servers", None),
                "kerberos_servers": getattr(ad_account, "kerberos_servers", None),
                "service_principal_names": getattr(
                    ad_account, "service_principal_names", None
                ),
                "tls": getattr(ad_account, "tls", None),
            }
    if LooseVersion(DEFAULT_PROT_API_VERSION) <= LooseVersion(api_version):
        config_info["default_protections"] = {}
        default_prots = list(array.get_container_default_protections().items)
        for prot in default_prots:
            container = getattr(prot, "name", "-")
            config_info["default_protections"][container] = {
                "protections": [],
                "type": getattr(prot, "type", "array"),
            }
            for container_prot in prot.default_protections:
                config_info["default_protections"][container]["protections"].append(
                    {
                        "type": container_prot.type,
                        "name": container_prot.name,
                    }
                )
    if LooseVersion(SUBS_API_VERSION) <= LooseVersion(api_version):
        array_info = list(array.get_arrays().items)[0]
        config_info["ntp_keys"] = bool(getattr(array_info, "ntp_symmetric_key", None))
        config_info["timezone"] = array_info.time_zone
    config_info["directory_service"] = {}
    ds_info = list(array.get_directory_services().items)
    for dss in ds_info:
        config_info["directory_service"][dss.name] = {
            "base_dn": getattr(dss, "base_dn", None),
            "bind_user": getattr(dss, "bind_user", None),
            "check_peer": getattr(dss, "check_peer", None),
            "enabled": getattr(dss, "enabled", None),
            "services": getattr(dss, "services", None),
            "uri": getattr(dss, "uris", None),
        }
    config_info["directory_service_roles"] = {}
    roles = list(array.get_directory_services_roles().items)
    for role in roles:
        # A mapping has a name from REST 2.30; before that it is known by the
        # built-in role it grants. A mapping bound to a custom management
        # access policy has no role at all.
        builtin_role = getattr(getattr(role, "role", None), "name", None)
        role_name = getattr(role, "name", None) or builtin_role
        if role_name:
            config_info["directory_service_roles"][role_name] = {
                "group": getattr(role, "group", None),
                "group_base": getattr(role, "group_base", None),
                "role": builtin_role,
                "management_access_policies": [
                    policy.name
                    for policy in getattr(role, "management_access_policies", None)
                    or []
                ],
            }
    config_info["ntp"] = array_info.ntp_servers
    syslog_info = list(array.get_syslog_servers().items)
    config_info["syslog"] = {}
    for syslog in syslog_info:
        config_info["syslog"][syslog.name] = {
            "uri": getattr(syslog, "uri", None),
            "services": getattr(syslog, "services", None),
        }
    support_info = list(array.get_support().items)[0]
    config_info["phonehome"] = ("disabled", "enabled")[support_info.phonehome_enabled]
    config_info["proxy"] = support_info.proxy
    config_info["relayhost"] = getattr(smtp_info, "relay_host", "")
    config_info["senderdomain"] = getattr(smtp_info, "sender_domain", "")
    config_info["idle_timeout"] = array_info.idle_timeout
    config_info["scsi_timeout"] = array_info.scsi_timeout
    admin_info = list(array.get_admins_settings().items)[0]
    config_info["global_admin"] = {
        "lockout_duration": getattr(admin_info, "lockout_duration", None),
        "max_login_attempts": getattr(admin_info, "max_login_attempts", None),
        "min_password_length": getattr(admin_info, "min_password_length", None),
        "single_sign_on_enabled": getattr(admin_info, "single_sign_on_enabled", None),
        "active_management_enabled": None,
        "active_management_role": None,
    }
    if (
        config_info["global_admin"]["lockout_duration"]
        and config_info["global_admin"]["lockout_duration"] > 0
    ):
        config_info["global_admin"]["lockout_duration"] = int(
            config_info["global_admin"]["lockout_duration"] / 1000
        )
    if LooseVersion(NVME_CONFIG_API_VERSION) <= LooseVersion(api_version):
        res = array.get_arrays_nvme_config()
        if getattr(res, "status_code", None) == 200:
            nvme_config = (_items(res) or [None])[0]
            stretch = getattr(nvme_config, "nvme_stretch_allow_only_with_fleet", None)
            config_info["nvme"] = {
                "stretch_allow_only_with_fleet": {
                    "status": getattr(stretch, "status", None),
                    "status_details": getattr(stretch, "status_details", None),
                }
            }
    return config_info


def _directory_exports_by_name(array):
    """Map full managed-directory name -> list of its exports

    Exports are read once, unfiltered, and grouped here: filtering the call
    by directory_names returned nothing for every directory on an array
    serving live exports.
    """
    exports_by_dir = {}
    res = array.get_directory_exports()
    if getattr(res, "status_code", None) != 200:
        return exports_by_dir
    for export in list(getattr(res, "items", None) or []):
        dir_name = getattr(getattr(export, "directory", None), "name", None)
        exports_by_dir.setdefault(dir_name, []).append(
            {
                "enabled": export.enabled,
                "export_name": export.export_name,
                "policy": {
                    "name": export.policy.name,
                    "type": export.policy.resource_type,
                },
                "server": getattr(getattr(export, "server", None), "name", None),
            }
        )
    return exports_by_dir


def generate_filesystems_dict(array, performance):
    files_info = {}
    exports_by_dir = _directory_exports_by_name(array)
    filesystems = list(array.get_file_systems().items)
    for filesystem in filesystems:
        fs_name = filesystem.name
        files_info[fs_name] = {
            "destroyed": filesystem.destroyed,
            "directories": {},
        }
        directories = _items(array.get_directories(file_system_names=[fs_name]))
        for directory in directories:
            d_name = directory.directory_name
            files_info[fs_name]["directories"][d_name] = {
                "path": directory.path,
                "data_reduction": getattr(directory.space, "data_reduction", None),
                "snapshots_space": getattr(directory.space, "snapshots", None),
                "thin_provisioning": getattr(
                    directory.space, "thin_provisioning", None
                ),
                "total_physical_space": getattr(
                    directory.space, "total_physical", None
                ),
                "total_provisioned_space": getattr(
                    directory.space, "total_provisioned", None
                ),
                "total_reduction": getattr(directory.space, "total_reduction", None),
                "total_used": getattr(directory.space, "total_used", None),
                "unique_space": getattr(directory.space, "unique", None),
                "virtual_space": getattr(directory.space, "virtual", None),
                "destroyed": directory.destroyed,
                "full_name": directory.name,
                "used_provisioned": getattr(directory.space, "used_provisioned", None),
                "exports": list(exports_by_dir.get(directory.name, [])),
                "policies": [],
                "limited_by": None,
                "performance": [],
            }
            if LooseVersion(QUOTA_API_VERSION) <= LooseVersion(
                array.get_rest_version()
            ):
                if hasattr(directory.limited_by, "member"):
                    files_info[fs_name]["directories"][d_name]["limited_by"] = getattr(
                        directory.limited_by.member, "name", None
                    )
            policies = _items(
                array.get_directories_policies(
                    member_names=[
                        files_info[fs_name]["directories"][d_name]["full_name"]
                    ]
                )
            )
            for policy in policies:
                files_info[fs_name]["directories"][d_name]["policies"].append(
                    {
                        "enabled": policy.enabled,
                        "policy": {
                            "name": policy.policy.name,
                            "type": policy.policy.resource_type,
                        },
                    }
                )
            if (
                performance
                and not files_info[fs_name]["directories"][d_name]["destroyed"]
            ):
                perf_rows = _items(
                    array.get_directories_performance(
                        names=[files_info[fs_name]["directories"][d_name]["full_name"]]
                    )
                )
                perf_stats = perf_rows[0] if perf_rows else None
                files_info[fs_name]["directories"][d_name]["performance"] = {
                    "bytes_per_op": getattr(perf_stats, "bytes_per_op", None),
                    "bytes_per_read": getattr(perf_stats, "bytes_per_read", None),
                    "bytes_per_write": getattr(perf_stats, "bytes_per_write", None),
                    "others_per_sec": getattr(perf_stats, "others_per_sec", None),
                    "read_bytes_per_sec": getattr(
                        perf_stats, "read_bytes_per_sec", None
                    ),
                    "reads_per_sec": getattr(perf_stats, "reads_per_sec", None),
                    "usec_per_other_op": getattr(perf_stats, "usec_per_other_op", None),
                    "usec_per_read_op": getattr(perf_stats, "usec_per_read_op", None),
                    "usec_per_write_op": getattr(perf_stats, "usec_per_write_op", None),
                    "write_bytes_per_sec": getattr(
                        perf_stats, "write_bytes_per_sec", None
                    ),
                    "writes_per_sec": getattr(perf_stats, "writes_per_sec", None),
                }
                files_info[fs_name]["directories"][d_name]["performance"].update(
                    _antivirus_perf(perf_stats)
                )
    return files_info


def generate_pgsnaps_dict(array):
    pgsnaps_info = {}
    snapshots = list(array.get_protection_group_snapshots().items)
    for snapshot in snapshots:
        s_name = snapshot.name
        pgsnaps_info[s_name] = {
            "destroyed": snapshot.destroyed,
            "source": snapshot.source.name,
            "suffix": snapshot.suffix,
            "snapshot_space": getattr(snapshot.space, "snapshots", None),
            "used_provisioned": getattr(snapshot.space, "used_provisioned", None),
        }
        try:
            if pgsnaps_info[s_name]["destroyed"]:
                pgsnaps_info[s_name]["time_remaining"] = snapshot.time_remaining
        except AttributeError:
            pass
        try:
            pgsnaps_info[s_name][
                "manual_eradication"
            ] = snapshot.eradication_config.manual_eradication
        except AttributeError:
            pass
    return pgsnaps_info


def generate_dir_snaps_dict(array):
    dir_snaps_info = {}
    snapshots = list(array.get_directory_snapshots().items)
    for snapshot in snapshots:
        s_name = snapshot.name
        if hasattr(snapshot, "suffix"):
            suffix = snapshot.suffix
        else:
            suffix = snapshot.name.split(".")[-1]
        dir_snaps_info[s_name] = {
            "destroyed": snapshot.destroyed,
            "source": snapshot.source.name,
            "suffix": suffix,
            "client_name": snapshot.client_name,
            "snapshot_space": getattr(snapshot.space, "snapshots", None),
            "total_physical_space": getattr(snapshot.space, "total_physical", None),
            "unique_space": getattr(snapshot.space, "unique", None),
            "used_provisioned": getattr(snapshot.space, "used_provisioned", None),
        }
        if LooseVersion(SUBS_API_VERSION) <= LooseVersion(array.get_rest_version()):
            dir_snaps_info[s_name]["total_used"] = getattr(
                snapshot.space, "total_used", None
            )
        if hasattr(snapshot, "policy"):
            dir_snaps_info[s_name]["policy"] = getattr(snapshot.policy, "name", None)
        if dir_snaps_info[s_name]["destroyed"] or hasattr(snapshot, "time_remaining"):
            dir_snaps_info[s_name]["time_remaining"] = snapshot.time_remaining
    return dir_snaps_info


def generate_policies_dict(array, quota_available, autodir_available, nfs_user_mapping):
    policy_info = {}
    policies = list(array.get_policies().items)
    for policy in policies:
        p_name = policy.name
        policy_info[p_name] = {
            "type": policy.policy_type,
            "enabled": policy.enabled,
            "members": [],
            "rules": [],
        }
        members = _items(array.get_directories_policies(policy_names=[p_name]))
        for member in members:
            m_name = member.member.name
            policy_info[p_name]["members"].append(m_name)
        if policy.policy_type == "smb":
            smb_res = array.get_policies_smb(names=[p_name])
            smb_policies = (
                list(getattr(smb_res, "items", None) or [])
                if getattr(smb_res, "status_code", None) == 200
                else []
            )
            if smb_policies:
                policy_info[p_name]["access_based_enumeration_enabled"] = getattr(
                    smb_policies[0], "access_based_enumeration_enabled", None
                )
                policy_info[p_name]["continuous_availability_enabled"] = getattr(
                    smb_policies[0], "continuous_availability_enabled", None
                )
            rules = _items(array.get_policies_smb_client_rules(policy_names=[p_name]))
            for rule in rules:
                smb_rules_dict = {
                    "client": rule.client,
                    "smb_encryption_required": rule.smb_encryption_required,
                    "anonymous_access_allowed": rule.anonymous_access_allowed,
                }
                policy_info[p_name]["rules"].append(smb_rules_dict)
        if policy.policy_type == "nfs":
            nfs_policies = (
                _items(array.get_policies_nfs(names=[p_name]))
                if nfs_user_mapping
                else []
            )
            if nfs_policies:
                nfs_policy = nfs_policies[0]
                policy_info[p_name][
                    "user_mapping_enabled"
                ] = nfs_policy.user_mapping_enabled
                if LooseVersion(SUBS_API_VERSION) <= LooseVersion(
                    array.get_rest_version()
                ):
                    policy_info[p_name]["nfs_version"] = getattr(
                        nfs_policy, "nfs_version", None
                    )
                if LooseVersion(NFS_SECURITY_VERSION) <= LooseVersion(
                    array.get_rest_version()
                ):
                    policy_info[p_name]["security"] = getattr(
                        nfs_policy, "security", None
                    )
            rules = _items(array.get_policies_nfs_client_rules(policy_names=[p_name]))
            for rule in rules:
                nfs_rules_dict = {
                    "access": rule.access,
                    "permission": rule.permission,
                    "client": rule.client,
                }
                if LooseVersion(SUBS_API_VERSION) <= LooseVersion(
                    array.get_rest_version()
                ):
                    nfs_rules_dict["nfs_version"] = rule.nfs_version
                policy_info[p_name]["rules"].append(nfs_rules_dict)
        if policy.policy_type == "snapshot":
            suffix_enabled = bool(
                LooseVersion(array.get_rest_version())
                >= LooseVersion(SHARED_CAP_API_VERSION)
            )
            rules = _items(array.get_policies_snapshot_rules(policy_names=[p_name]))
            for rule in rules:
                try:
                    snap_rules_dict = {
                        "at": str(int(rule.at / 3600000)).zfill(2) + ":00",
                        "client_name": rule.client_name,
                        "every": str(int(rule.every / 60000)) + " mins",
                        "keep_for": str(int(rule.keep_for / 60000)) + " mins",
                    }
                except AttributeError:
                    snap_rules_dict = {
                        "at": None,
                        "client_name": rule.client_name,
                        "every": str(int(rule.every / 60000)) + " mins",
                        "keep_for": str(int(rule.keep_for / 60000)) + " mins",
                    }
                if suffix_enabled:
                    try:
                        snap_rules_dict["suffix"] = rule.suffix
                    except AttributeError:
                        snap_rules_dict["suffix"] = ""
                policy_info[p_name]["rules"].append(snap_rules_dict)
        if policy.policy_type == "quota" and quota_available:
            rules = _items(array.get_policies_quota_rules(policy_names=[p_name]))
            for rule in rules:
                quota_rules_dict = {
                    "enforced": rule.enforced,
                    "quota_limit": rule.quota_limit,
                    "notifications": rule.notifications,
                }
                policy_info[p_name]["rules"].append(quota_rules_dict)
        if policy.policy_type == "autodir" and autodir_available:
            pass  # there are currently no rules for autodir policies
        pwd_policies = (
            _items(array.get_policies_password(names=[p_name]))
            if policy.policy_type == "password"
            else []
        )
        if pwd_policies:
            pwd_policy = pwd_policies[0]
            policy_info[p_name] |= {
                "enabled": pwd_policy.enabled,
                "enforce_dictionary_check": pwd_policy.enforce_dictionary_check,
                "enforce_username_check": pwd_policy.enforce_username_check,
                "lockout_duration": getattr(pwd_policy, "lockout_duration", None),
                "password_history": getattr(pwd_policy, "password_history", None),
                "min_character_groups": pwd_policy.min_character_groups,
                "min_characters_per_group": pwd_policy.min_characters_per_group,
                "min_password_length": pwd_policy.min_password_length,
                "max_login_attempts": getattr(pwd_policy, "max_login_attempts", None),
                "min_password_age": getattr(pwd_policy, "min_password_age", None),
                "max_password_age": getattr(pwd_policy, "max_password_age", None),
            }
        qos_policies = (
            _items(array.get_policies_qos(names=[p_name]))
            if policy.policy_type == "qos"
            else []
        )
        if qos_policies:
            qos_policy = qos_policies[0]
            policy_info[p_name] |= {
                "max_total_bytes_per_sec": getattr(
                    qos_policy, "max_total_bytes_per_sec", None
                ),
                "max_total_ops_per_sec": getattr(
                    qos_policy, "max_total_ops_per_sec", None
                ),
                "pod": getattr(getattr(qos_policy, "pod", None), "name", None),
            }
            if LooseVersion(POLICY_REALMS_API_VERSION) <= LooseVersion(
                array.get_rest_version()
            ):
                policy_info[p_name]["realms"] = [
                    getattr(realm, "name", None)
                    for realm in getattr(qos_policy, "realms", None) or []
                ]
        tls_policies = (
            _items(array.get_policies_tls(names=[p_name]))
            if policy.policy_type == "tls"
            else []
        )
        if tls_policies:
            tls_policy = tls_policies[0]
            policy_info[p_name] |= {
                "appliance_certificate": getattr(
                    getattr(tls_policy, "appliance_certificate", None), "name", None
                ),
                "client_certificates_required": getattr(
                    tls_policy, "client_certificates_required", None
                ),
                "disabled_tls_ciphers": getattr(
                    tls_policy, "disabled_tls_ciphers", None
                ),
                "enabled_tls_ciphers": getattr(tls_policy, "enabled_tls_ciphers", None),
                "min_tls_version": getattr(tls_policy, "min_tls_version", None),
                "tls_enforced_for": getattr(tls_policy, "tls_enforced_for", None),
                "trusted_client_certificate_authority": getattr(
                    getattr(tls_policy, "trusted_client_certificate_authority", None),
                    "name",
                    None,
                ),
                "verify_client_certificate_trust": getattr(
                    tls_policy, "verify_client_certificate_trust", None
                ),
            }
        if policy.policy_type == "network-access":
            rules = _items(
                array.get_policies_network_access_rules(policy_names=[p_name])
            )
            for rule in rules:
                na_rules_dict = {
                    "name": rule.name,
                    "index": rule.index,
                    "effect": rule.effect,
                    "client": rule.client,
                    "interfaces": rule.interfaces,
                }
                policy_info[p_name]["rules"].append(na_rules_dict)
        if policy.policy_type == "management-access":
            ma_res = array.get_policies_management_access(names=[p_name])
            ma_policies = (
                list(getattr(ma_res, "items", None) or [])
                if ma_res.status_code == 200
                else []
            )
            if ma_policies:
                ma_policy = ma_policies[0]
                policy_info[p_name]["aggregation_strategy"] = getattr(
                    ma_policy, "aggregation_strategy", None
                )
                for rule in getattr(ma_policy, "rules", None) or []:
                    scope = getattr(rule, "scope", None)
                    policy_info[p_name]["rules"].append(
                        {
                            "role": getattr(getattr(rule, "role", None), "name", None),
                            "scope": getattr(scope, "name", None),
                            "resource_type": getattr(scope, "resource_type", None),
                        }
                    )
    return policy_info


def generate_clients_dict(array):
    clients_info = {}
    clients = list(array.get_api_clients().items)
    for client in clients:
        clients_info[client.name] = {
            "name": client.name,
            "enabled": client.enabled,
            "client_id": client.id,
            "key_id": client.key_id,
            "issuer": getattr(client, "issuer", None),
            "max_role": getattr(client, "max_role", None),
            "access_token_ttl_ms": client.access_token_ttl_in_ms,
            "access_token_ttl_seconds": (
                client.access_token_ttl_in_ms / 1000
                if client.access_token_ttl_in_ms is not None
                else None
            ),
            # For backwards compatability
            "TTL(seconds)": (
                client.access_token_ttl_in_ms / 1000
                if client.access_token_ttl_in_ms is not None
                else None
            ),
            "public_key": getattr(client, "public_key", None),
            "access_policies": [
                {
                    "name": policy.name,
                }
                for policy in getattr(client, "access_policies", []) or []
            ],
        }
    return clients_info


def generate_admin_dict(array):
    """Return the array's administrators

    Every field here is read through getattr, because the SDK models raise
    AttributeError for anything the array returned as null rather than giving
    back None. An admin with no public key - which is every admin by default -
    used to take the whole gather down with it, and a remote user whose role
    comes back as an empty reference did the same on role.name.
    """
    admin_info = {}
    admins = list(array.get_admins().items)
    for admin in admins:
        admin_name = admin.name
        admin_info[admin_name] = {
            "public_key": getattr(admin, "public_key", None),
            "local": getattr(admin, "is_local", None),
            "role": getattr(getattr(admin, "role", None), "name", None),
            "locked": getattr(admin, "locked", None),
            "lockout_remaining": getattr(admin, "lockout_remaining", None),
        }
        token = getattr(admin, "api_token", None)
        for field, key in (
            ("expires_at", "token_expires"),
            ("created_at", "token_created"),
        ):
            stamp = getattr(token, field, None)
            if stamp:
                admin_info[admin_name][key] = datetime.fromtimestamp(
                    stamp / 1000
                ).strftime("%Y-%m-%d %H:%M:%S")
            else:
                admin_info[admin_name][key] = None
    return admin_info


def generate_subnet_dict(array):
    sub_info = {}
    subnets = list(array.get_subnets().items)
    for subnet in subnets:
        sub_name = subnet.name
        sub_info[sub_name] = {
            "enabled": subnet.enabled,
            "gateway": getattr(subnet, "gateway", None),
            "mtu": subnet.mtu,
            "vlan": getattr(subnet, "vlan", None),
            "prefix": subnet.prefix,
            "interfaces": [],
            "services": subnet.services,
        }
        if subnet.interfaces:
            for iface in subnet.interfaces:
                sub_info[sub_name]["interfaces"].append(iface.name)
    return sub_info


def generate_network_dict(array, performance):
    net_info = {}
    ports = list(array.get_network_interfaces().items)
    for port in ports:
        int_name = port.name
        if port.interface_type == "eth":
            # An interface reports at most one attached file server, and reports
            # no attachment by leaving the field out entirely - which is most of
            # them, so this has to be read with a default
            attached_server = next(
                iter(getattr(port, "attached_servers", None) or []), None
            )
            net_info[int_name] = {
                "attached_server": getattr(attached_server, "name", None),
                "hwaddr": getattr(port.eth, "mac_address", None),
                "mac_address": getattr(port.eth, "mac_address", None),
                "mtu": getattr(port.eth, "mtu", None),
                "enabled": port.enabled,
                "speed": port.speed,
                "address": getattr(port.eth, "address", None),
                "subinterfaces": [],
                "slaves": [],
                "subnet": getattr(port.eth.subnet, "name", None),
                "services": port.services,
                "gateway": getattr(port.eth, "gateway", None),
                "netmask": getattr(port.eth, "netmask", None),
                "subtype": getattr(port.eth, "subtype", None),
                "vlan": getattr(port.eth, "vlan", None),
                "performance": [],
            }
            if port.eth.subinterfaces:
                for subi in port.eth.subinterfaces:
                    net_info[int_name]["subinterfaces"].append(subi.name)
                net_info[int_name]["slaves"] = net_info[int_name]["subinterfaces"]
        else:
            net_info[int_name] = {
                "port_name": port.fc.wwn,
                "services": port.services,
                "enabled": port.enabled,
                "performance": [],
            }
    if performance:
        perf_stats = list(array.get_network_interfaces_performance().items)
        for perf_stat in perf_stats:
            try:
                if perf_stat.interface_type == "fc":
                    net_info[perf_stat.name]["performance"] = {
                        "received_bytes_per_sec": getattr(
                            perf_stat.fc, "received_bytes_per_sec", 0
                        ),
                        "received_crc_errors_per_sec": getattr(
                            perf_stat.fc, "received_crc_errors_per_sec", 0
                        ),
                        "received_frames_per_sec": getattr(
                            perf_stat.fc, "received_frames_per_sec", 0
                        ),
                        "received_link_failures_per_sec": getattr(
                            perf_stat.fc,
                            "received_link_failures_per_sec",
                            0,
                        ),
                        "received_loss_of_signal_per_sec": getattr(
                            perf_stat.fc,
                            "received_loss_of_signal_per_sec",
                            0,
                        ),
                        "received_loss_of_sync_per_sec": getattr(
                            perf_stat.fc, "received_loss_of_sync_per_sec", 0
                        ),
                        "total_errors_per_sec": getattr(
                            perf_stat.fc, "total_errors_per_sec", 0
                        ),
                        "transmitted_bytes_per_sec": getattr(
                            perf_stat.fc, "transmitted_bytes_per_sec", 0
                        ),
                        "transmitted_frames_per_sec": getattr(
                            perf_stat.fc, "transmitted_frames_per_sec", 0
                        ),
                        "transmitted_invalid_words_per_sec": getattr(
                            perf_stat.fc,
                            "transmitted_invalid_words_per_sec",
                            0,
                        ),
                    }
                else:
                    net_info[perf_stat.name]["performance"] = {
                        "received_bytes_per_sec": getattr(
                            perf_stat.eth, "received_bytes_per_sec", 0
                        ),
                        "received_crc_errors_per_sec": getattr(
                            perf_stat.eth, "received_crc_errors_per_sec", 0
                        ),
                        "received_frame_errors_per_sec": getattr(
                            perf_stat.eth,
                            "received_frame_errors_per_sec",
                            0,
                        ),
                        "received_packets_per_sec": getattr(
                            perf_stat.eth, "received_packets_per_sec", 0
                        ),
                        "total_errors_per_sec": getattr(
                            perf_stat.eth, "total_errors_per_sec", 0
                        ),
                        "transmitted_bytes_per_sec": getattr(
                            perf_stat.eth, "transmitted_bytes_per_sec", 0
                        ),
                        "transmitted_dropped_errors_per_sec": getattr(
                            perf_stat.eth,
                            "transmitted_dropped_errors_per_sec",
                            0,
                        ),
                        "transmitted_packets_per_sec": getattr(
                            perf_stat.eth, "transmitted_packets_per_sec", 0
                        ),
                        "rdma_received_req_cqe_errors_per_sec": getattr(
                            perf_stat.eth,
                            "rdma_received_req_cqe_errors_per_sec",
                            0,
                        ),
                        "rdma_received_sequence_errors_per_sec": getattr(
                            perf_stat.eth,
                            "rdma_received_sequence_errors_per_sec",
                            0,
                        ),
                        "rdma_transmitted_local_ack_timeout_errors_per_sec": getattr(
                            perf_stat.eth,
                            "rdma_transmitted_local_ack_timeout_errors_per_sec",
                            0,
                        ),
                        "flow_control_received_congestion_packets_per_sec": getattr(
                            perf_stat.eth,
                            "flow_control_received_congestion_packets_per_sec",
                            0,
                        ),
                        "flow_control_received_discarded_packets_per_sec": getattr(
                            perf_stat.eth,
                            "flow_control_received_discarded_packets_per_sec",
                            0,
                        ),
                        "flow_control_received_lossless_bytes_per_sec": getattr(
                            perf_stat.eth,
                            "flow_control_received_lossless_bytes_per_sec",
                            0,
                        ),
                        "flow_control_received_pause_frames_per_sec": getattr(
                            perf_stat.eth,
                            "flow_control_received_pause_frames_per_sec",
                            0,
                        ),
                        "flow_control_transmitted_congestion_packets_per_sec": getattr(
                            perf_stat.eth,
                            "flow_control_transmitted_congestion_packets_per_sec",
                            0,
                        ),
                        "flow_control_transmitted_discarded_packets_per_sec": getattr(
                            perf_stat.eth,
                            "flow_control_transmitted_discarded_packets_per_sec",
                            0,
                        ),
                        "flow_control_transmitted_lossless_bytes_per_sec": getattr(
                            perf_stat.eth,
                            "flow_control_transmitted_lossless_bytes_per_sec",
                            0,
                        ),
                        "flow_control_transmitted_pause_frames_per_sec": getattr(
                            perf_stat.eth,
                            "flow_control_transmitted_pause_frames_per_sec",
                            0,
                        ),
                    }
            except KeyError:
                net_info[perf_stat.name] = {
                    "hwaddr": None,
                    "mtu": None,
                    "enabled": None,
                    "speed": None,
                    "address": None,
                    "slaves": None,
                    "services": None,
                    "gateway": None,
                    "netmask": None,
                    "subnet": None,
                    "performance": {
                        "received_bytes_per_sec": getattr(
                            perf_stat.eth, "received_bytes_per_sec", 0
                        ),
                        "received_crc_errors_per_sec": getattr(
                            perf_stat.eth, "received_crc_errors_per_sec", 0
                        ),
                        "received_frame_errors_per_sec": getattr(
                            perf_stat.eth,
                            "received_frame_errors_per_sec",
                            0,
                        ),
                        "received_packets_per_sec": getattr(
                            perf_stat.eth, "received_packets_per_sec", 0
                        ),
                        "total_errors_per_sec": getattr(
                            perf_stat.eth, "total_errors_per_sec", 0
                        ),
                        "transmitted_bytes_per_sec": getattr(
                            perf_stat.eth, "transmitted_bytes_per_sec", 0
                        ),
                        "transmitted_dropped_errors_per_sec": getattr(
                            perf_stat.eth,
                            "transmitted_dropped_errors_per_sec",
                            0,
                        ),
                        "transmitted_packets_per_sec": getattr(
                            perf_stat.eth, "transmitted_packets_per_sec", 0
                        ),
                        "rdma_received_req_cqe_errors_per_sec": getattr(
                            perf_stat.eth,
                            "rdma_received_req_cqe_errors_per_sec",
                            0,
                        ),
                        "rdma_received_sequence_errors_per_sec": getattr(
                            perf_stat.eth,
                            "rdma_received_sequence_errors_per_sec",
                            0,
                        ),
                        "rdma_transmitted_local_ack_timeout_errors_per_sec": getattr(
                            perf_stat.eth,
                            "rdma_transmitted_local_ack_timeout_errors_per_sec",
                            0,
                        ),
                        "flow_control_received_congestion_packets_per_sec": getattr(
                            perf_stat.eth,
                            "flow_control_received_congestion_packets_per_sec",
                            0,
                        ),
                        "flow_control_received_discarded_packets_per_sec": getattr(
                            perf_stat.eth,
                            "flow_control_received_discarded_packets_per_sec",
                            0,
                        ),
                        "flow_control_received_lossless_bytes_per_sec": getattr(
                            perf_stat.eth,
                            "flow_control_received_lossless_bytes_per_sec",
                            0,
                        ),
                        "flow_control_received_pause_frames_per_sec": getattr(
                            perf_stat.eth,
                            "flow_control_received_pause_frames_per_sec",
                            0,
                        ),
                        "flow_control_transmitted_congestion_packets_per_sec": getattr(
                            perf_stat.eth,
                            "flow_control_transmitted_congestion_packets_per_sec",
                            0,
                        ),
                        "flow_control_transmitted_discarded_packets_per_sec": getattr(
                            perf_stat.eth,
                            "flow_control_transmitted_discarded_packets_per_sec",
                            0,
                        ),
                        "flow_control_transmitted_lossless_bytes_per_sec": getattr(
                            perf_stat.eth,
                            "flow_control_transmitted_lossless_bytes_per_sec",
                            0,
                        ),
                        "flow_control_transmitted_pause_frames_per_sec": getattr(
                            perf_stat.eth,
                            "flow_control_transmitted_pause_frames_per_sec",
                            0,
                        ),
                    },
                }
    if LooseVersion(NEIGHBOR_API_VERSION) <= LooseVersion(array.get_rest_version()):
        neighbors = list(array.get_network_interfaces_neighbors().items)
        for neighbor in neighbors:
            int_name = neighbor.local_port.name
            try:
                net_info[int_name].update(
                    {
                        "neighbor": {
                            "initial_ttl_in_sec": neighbor.initial_ttl_in_sec,
                            "neighbor_port": {
                                "description": getattr(
                                    neighbor.neighbor_port, "description", None
                                ),
                                "name": getattr(
                                    neighbor.neighbor_chassis, "name", None
                                ),
                                "id": getattr(neighbor.neighbor_port.id, "value", None),
                            },
                            "neighbor_chassis": {
                                "addresses": getattr(
                                    neighbor.neighbor_chassis, "addresses", None
                                ),
                                "description": getattr(
                                    neighbor.neighbor_chassis, "description", None
                                ),
                                "name": getattr(
                                    neighbor.neighbor_chassis, "name", None
                                ),
                                "bridge": {
                                    "enabled": getattr(
                                        neighbor.neighbor_chassis.bridge,
                                        "enabled",
                                        False,
                                    ),
                                    "supported": getattr(
                                        neighbor.neighbor_chassis.bridge,
                                        "supported",
                                        False,
                                    ),
                                },
                                "repeater": {
                                    "enabled": getattr(
                                        neighbor.neighbor_chassis.repeater,
                                        "enabled",
                                        False,
                                    ),
                                    "supported": getattr(
                                        neighbor.neighbor_chassis.repeater,
                                        "supported",
                                        False,
                                    ),
                                },
                                "router": {
                                    "enabled": getattr(
                                        neighbor.neighbor_chassis.router,
                                        "enabled",
                                        False,
                                    ),
                                    "supported": getattr(
                                        neighbor.neighbor_chassis.router,
                                        "supported",
                                        False,
                                    ),
                                },
                                "station_only": {
                                    "enabled": getattr(
                                        neighbor.neighbor_chassis.station_only,
                                        "enabled",
                                        False,
                                    ),
                                    "supported": getattr(
                                        neighbor.neighbor_chassis.station_only,
                                        "supported",
                                        False,
                                    ),
                                },
                                "telephone": {
                                    "enabled": getattr(
                                        neighbor.neighbor_chassis.telephone,
                                        "enabled",
                                        False,
                                    ),
                                    "supported": getattr(
                                        neighbor.neighbor_chassis.telephone,
                                        "supported",
                                        False,
                                    ),
                                },
                                "wlan_access_point": {
                                    "enabled": getattr(
                                        neighbor.neighbor_chassis.wlan_access_point,
                                        "enabled",
                                        False,
                                    ),
                                    "supported": getattr(
                                        neighbor.neighbor_chassis.wlan_access_point,
                                        "supported",
                                        False,
                                    ),
                                },
                                "docsis_cable_device": {
                                    "enabled": getattr(
                                        neighbor.neighbor_chassis.docsis_cable_device,
                                        "enabled",
                                        False,
                                    ),
                                    "supported": getattr(
                                        neighbor.neighbor_chassis.docsis_cable_device,
                                        "supported",
                                        False,
                                    ),
                                },
                                "id": {
                                    "type": getattr(
                                        neighbor.neighbor_chassis.id,
                                        "type",
                                        None,
                                    ),
                                    "value": getattr(
                                        neighbor.neighbor_chassis.id,
                                        "value",
                                        None,
                                    ),
                                },
                            },
                        }
                    }
                )
            except KeyError:
                net_info[int_name] = {
                    "hwaddr": None,
                    "mtu": None,
                    "enabled": None,
                    "speed": None,
                    "address": None,
                    "slaves": None,
                    "services": None,
                    "gateway": None,
                    "netmask": None,
                    "subnet": None,
                    "neighbor": {
                        "initial_ttl_in_sec": neighbor.initial_ttl_in_sec,
                        "neighbor_port": {
                            "description": getattr(
                                neighbor.neighbor_port, "description", None
                            ),
                            "name": getattr(neighbor.neighbor_chassis, "name", None),
                            "id": getattr(neighbor.neighbor_port.id, "value", None),
                        },
                        "neighbor_chassis": {
                            "addresses": getattr(
                                neighbor.neighbor_chassis, "addresses", None
                            ),
                            "description": getattr(
                                neighbor.neighbor_chassis, "description", None
                            ),
                            "name": getattr(neighbor.neighbor_chassis, "name", None),
                            "bridge": {
                                "enabled": getattr(
                                    neighbor.neighbor_chassis.bridge,
                                    "enabled",
                                    False,
                                ),
                                "supported": getattr(
                                    neighbor.neighbor_chassis.bridge,
                                    "supported",
                                    False,
                                ),
                            },
                            "repeater": {
                                "enabled": getattr(
                                    neighbor.neighbor_chassis.repeater,
                                    "enabled",
                                    False,
                                ),
                                "supported": getattr(
                                    neighbor.neighbor_chassis.repeater,
                                    "supported",
                                    False,
                                ),
                            },
                            "router": {
                                "enabled": getattr(
                                    neighbor.neighbor_chassis.router,
                                    "enabled",
                                    False,
                                ),
                                "supported": getattr(
                                    neighbor.neighbor_chassis.router,
                                    "supported",
                                    False,
                                ),
                            },
                            "station_only": {
                                "enabled": getattr(
                                    neighbor.neighbor_chassis.station_only,
                                    "enabled",
                                    False,
                                ),
                                "supported": getattr(
                                    neighbor.neighbor_chassis.station_only,
                                    "supported",
                                    False,
                                ),
                            },
                            "telephone": {
                                "enabled": getattr(
                                    neighbor.neighbor_chassis.telephone,
                                    "enabled",
                                    False,
                                ),
                                "supported": getattr(
                                    neighbor.neighbor_chassis.telephone,
                                    "supported",
                                    False,
                                ),
                            },
                            "wlan_access_point": {
                                "enabled": getattr(
                                    neighbor.neighbor_chassis.wlan_access_point,
                                    "enabled",
                                    False,
                                ),
                                "supported": getattr(
                                    neighbor.neighbor_chassis.wlan_access_point,
                                    "supported",
                                    False,
                                ),
                            },
                            "docsis_cable_device": {
                                "enabled": getattr(
                                    neighbor.neighbor_chassis.docsis_cable_device,
                                    "enabled",
                                    False,
                                ),
                                "supported": getattr(
                                    neighbor.neighbor_chassis.docsis_cable_device,
                                    "supported",
                                    False,
                                ),
                            },
                            "id": {
                                "type": getattr(
                                    neighbor.neighbor_chassis.id,
                                    "type",
                                    None,
                                ),
                                "value": getattr(
                                    neighbor.neighbor_chassis.id,
                                    "value",
                                    None,
                                ),
                            },
                        },
                    },
                }

    return net_info


def generate_capacity_dict(array):
    capacity_info = {}
    total_capacity = list(array.get_arrays().items)[0].capacity
    capacity = list(array.get_arrays_space().items)[0]
    capacity_info["total_capacity"] = total_capacity
    capacity_info["parity"] = getattr(capacity, "parity", None)
    capacity_info["capacity_installed"] = getattr(capacity, "capacity_installed", None)
    if LooseVersion(SHARED_CAP_API_VERSION) <= LooseVersion(array.get_rest_version()):
        capacity_info["provisioned_space"] = getattr(
            capacity.space, "total_provisioned", 0
        )
        capacity_info["free_space"] = total_capacity - getattr(
            capacity.space, "total_physical", 0
        )
        capacity_info["data_reduction"] = getattr(capacity.space, "data_reduction", 0)
        capacity_info["system_space"] = getattr(capacity.space, "system", 0)
        capacity_info["volume_space"] = getattr(capacity.space, "unique", 0)
        capacity_info["shared_space"] = getattr(capacity.space, "shared", 0)
        capacity_info["snapshot_space"] = getattr(capacity.space, "snapshots", 0)
        capacity_info["thin_provisioning"] = getattr(
            capacity.space, "thin_provisioning", 0
        )
        capacity_info["total_reduction"] = getattr(capacity.space, "total_reduction", 0)
        capacity_info["replication"] = getattr(capacity.space, "replication", 0)
        capacity_info["shared_effective"] = getattr(
            capacity.space, "shared_effective", 0
        )
        capacity_info["snapshots_effective"] = getattr(
            capacity.space, "snapshots_effective", 0
        )
        capacity_info["unique_effective"] = getattr(
            capacity.space, "total_effective", 0
        )
        capacity_info["total_effective"] = getattr(capacity.space, "total_effective", 0)
        capacity_info["used_provisioned"] = getattr(
            capacity.space, "used_provisioned", 0
        )
        if LooseVersion(SUBS_API_VERSION) <= LooseVersion(array.get_rest_version()):
            capacity_info["total_used"] = getattr(capacity.space, "total_used", None)
    else:
        space = capacity.space
        capacity_info["provisioned_space"] = getattr(space, "total_provisioned", 0)
        capacity_info["free_space"] = total_capacity - getattr(
            space, "total_physical", 0
        )
        capacity_info["data_reduction"] = getattr(space, "data_reduction", 0)
        capacity_info["system_space"] = getattr(space, "system", 0)
        capacity_info["volume_space"] = getattr(space, "unique", 0)
        capacity_info["shared_space"] = getattr(space, "shared", 0)
        capacity_info["snapshot_space"] = getattr(space, "snapshots", 0)
        capacity_info["thin_provisioning"] = getattr(space, "thin_provisioning", 0)
        capacity_info["total_reduction"] = getattr(space, "total_reduction", 0)
        capacity_info["replication"] = getattr(space, "replication", 0)
    if LooseVersion(NFS_SECURITY_VERSION) <= LooseVersion(
        array.get_rest_version()
    ) and _is_cbs(array):
        cloud = list(array.get_arrays_cloud_capacity().items)[0]
        capacity_info["cloud_capacity"] = {
            "current_capacity": cloud.current_capacity,
            "requested_capacity": cloud.requested_capacity,
            "status": cloud.status,
        }
    return capacity_info


def generate_snap_dict(array):
    snap_info = {}
    snaps = list(array.get_volume_snapshots(destroyed=False).items)
    for snap in snaps:
        snapshot = snap.name
        snap_info[snapshot] = {
            "size": getattr(snap.space, "total_provisioned", None),
            "source": getattr(snap.source, "name", None),
            "created_epoch": snap.created,
            "created": time.strftime(
                "%Y-%m-%dT%H:%M:%S", time.localtime(snap.created / 1000)
            ),
            "tags": [],
            "is_local": True,
            "remote": [],
        }
        if ":" in snapshot and "::" not in snapshot:
            snap_info[snapshot]["is_local"] = False
        snap_info[snapshot]["snapshot_space"] = getattr(snap.space, "snapshots", None)
        snap_info[snapshot]["used_provisioned"] = getattr(
            snap.space, "used_provisioned", None
        )
        snap_info[snapshot]["total_physical"] = getattr(
            snap.space, "total_physical", None
        )
        snap_info[snapshot]["total_provisioned"] = getattr(
            snap.space, "total_provisioned", None
        )
        snap_info[snapshot]["unique_space"] = getattr(snap.space, "unique", None)
        if LooseVersion(SHARED_CAP_API_VERSION) <= LooseVersion(
            array.get_rest_version()
        ):
            snap_info[snapshot]["snapshots_effective"] = getattr(
                snap.space, "snapshots_effective", None
            )
        if LooseVersion(SUBS_API_VERSION) <= LooseVersion(array.get_rest_version()):
            snap_info[snapshot]["total_used"] = getattr(snap.space, "total_used", None)
    offloads = list(array.get_offloads().items)
    for offload in offloads:
        offload_name = offload.name
        check_offload = array.get_remote_volume_snapshots(on=offload_name)
        if check_offload.status_code == 200:
            remote_snaps = list(
                array.get_remote_volume_snapshots(
                    on=offload_name, destroyed=False
                ).items
            )
            for remote_snap in remote_snaps:
                # Drop only the offload prefix so a pod or realm volume
                # snapshot keeps its "::" separators in the key
                remote_snap_name = remote_snap.name.split(":", 1)[1]
                transfers = _items(
                    array.get_remote_volume_snapshots_transfer(
                        on=offload_name, names=[remote_snap.name]
                    )
                )
                remote_transfer = transfers[0] if transfers else None
                remote_dict = {
                    "source": remote_snap.source.name,
                    "suffix": remote_snap.suffix,
                    "size": remote_snap.provisioned,
                    "data_transferred": getattr(
                        remote_transfer, "data_transferred", None
                    ),
                    "completed": _utc_time(getattr(remote_transfer, "completed", None)),
                    "physical_bytes_written": getattr(
                        remote_transfer, "physical_bytes_written", None
                    ),
                    "progress": getattr(remote_transfer, "progress", None),
                    "created": time.strftime(
                        "%Y-%m-%d %H:%M:%S",
                        time.gmtime(remote_snap.created / 1000),
                    )
                    + " UTC",
                }
                try:
                    snap_info[remote_snap_name]["remote"].append(remote_dict)
                except KeyError:
                    snap_info[remote_snap_name] = {"remote": []}
                    snap_info[remote_snap_name]["remote"].append(remote_dict)
    if LooseVersion(TAGS_API_VERSION) <= LooseVersion(array.get_rest_version()):
        snaps_tags = list(
            array.get_volume_snapshots_tags(resource_destroyed=False).items
        )
        for snap_tag in snaps_tags:
            _add_tag(snap_info, snap_tag)
    return snap_info


def generate_del_snap_dict(array):
    snap_info = {}
    snaps = list(array.get_volume_snapshots(destroyed=True).items)
    for snap in snaps:
        snapshot = snap.name
        snap_info[snapshot] = {
            "size": getattr(snap.space, "total_provisioned", None),
            "source": getattr(snap.source, "name", None),
            "created_epoch": snap.created,
            "created": time.strftime(
                "%Y-%m-%dT%H:%M:%S", time.localtime(snap.created / 1000)
            ),
            "tags": [],
            "is_local": True,
            "remote": [],
            "time_remaining": getattr(snap, "time_remaining", None),
        }
        if ":" in snapshot and "::" not in snapshot:
            snap_info[snapshot]["is_local"] = False
        snap_info[snapshot]["snapshot_space"] = getattr(snap.space, "snapshots", None)
        snap_info[snapshot]["used_provisioned"] = getattr(
            snap.space, "used_provisioned", None
        )
        snap_info[snapshot]["total_physical"] = getattr(
            snap.space, "total_physical", None
        )
        snap_info[snapshot]["total_provisioned"] = getattr(
            snap.space, "total_provisioned", None
        )
        snap_info[snapshot]["unique_space"] = getattr(snap.space, "unique", None)
        if LooseVersion(SUBS_API_VERSION) <= LooseVersion(array.get_rest_version()):
            snap_info[snapshot]["total_used"] = getattr(snap.space, "total_used", None)
    offloads = list(array.get_offloads().items)
    for offload in offloads:
        offload_name = offload.name
        check_offload = array.get_remote_volume_snapshots(on=offload_name)
        if check_offload.status_code == 200:
            remote_snaps = list(
                array.get_remote_volume_snapshots(on=offload_name, destroyed=True).items
            )
            for remote_snap in remote_snaps:
                remote_snap_name = remote_snap.name.split(":", 1)[1]
                transfers = _items(
                    array.get_remote_volume_snapshots_transfer(
                        on=offload_name, names=[remote_snap.name]
                    )
                )
                remote_transfer = transfers[0] if transfers else None
                remote_dict = {
                    "source": remote_snap.source.name,
                    "suffix": remote_snap.suffix,
                    "size": remote_snap.provisioned,
                    "data_transferred": getattr(
                        remote_transfer, "data_transferred", None
                    ),
                    "completed": _utc_time(getattr(remote_transfer, "completed", None)),
                    "physical_bytes_written": getattr(
                        remote_transfer, "physical_bytes_written", None
                    ),
                    "progress": getattr(remote_transfer, "progress", None),
                    "created": time.strftime(
                        "%Y-%m-%d %H:%M:%S",
                        time.gmtime(remote_snap.created / 1000),
                    )
                    + " UTC",
                }
                try:
                    snap_info[remote_snap_name]["remote"].append(remote_dict)
                except KeyError:
                    snap_info[remote_snap_name] = {"remote": []}
                    snap_info[remote_snap_name]["remote"].append(remote_dict)
    if LooseVersion(TAGS_API_VERSION) <= LooseVersion(array.get_rest_version()):
        snaps_tags = list(
            array.get_volume_snapshots_tags(resource_destroyed=True).items
        )
        for snap_tag in snaps_tags:
            _add_tag(snap_info, snap_tag)
    return snap_info


def generate_del_vol_dict(array):
    volume_info = {}
    vols = list(array.get_volumes(destroyed=True).items)
    for vol in vols:
        volume = vol.name
        volume_info[volume] = {
            "protocol_endpoint": bool(vol.subtype == "protocol_endpoint"),
            "protocol_endpoint_version": getattr(
                getattr(vol, "protocol_endpoint", None),
                "container_version",
                None,
            ),
            "size": vol.provisioned,
            "source": getattr(vol.source, "name", None),
            "created_epoch": vol.created,
            "created": time.strftime(
                "%Y-%m-%dT%H:%M:%S", time.localtime(vol.created / 1000)
            ),
            "serial": vol.serial,
            "page83_naa": PURE_OUI + vol.serial,
            "nvme_nguid": "eui.00"
            + vol.serial[0:14].lower()
            + "24a937"
            + vol.serial[-10:].lower(),
            "time_remaining": vol.time_remaining,
            "tags": [],
            "promotion_status": vol.promotion_status,
            "requested_promotion_state": vol.requested_promotion_state,
            "bandwidth": getattr(vol.qos, "bandwidth_limit", None),
            "iops_limit": getattr(vol.qos, "iops_limit", None),
            "snapshots_space": getattr(vol.space, "snapshots", None),
            # Provide system as this matches the old naming convention
            "system": getattr(vol.space, "unique", None),
            "unique_space": getattr(vol.space, "unique", None),
            "virtual_space": getattr(vol.space, "virtual", None),
            "total_physical_space": getattr(vol.space, "total_physical", None),
            "data_reduction": getattr(vol.space, "data_reduction", None),
            "total_reduction": getattr(vol.space, "total_reduction", None),
            "total_provisioned": getattr(vol.space, "total_provisioned", None),
            "thin_provisioning": getattr(vol.space, "thin_provisioning", None),
            "host_encryption_key_status": vol.host_encryption_key_status,
            "subtype": vol.subtype,
        }
        if LooseVersion(SAFE_MODE_VERSION) <= LooseVersion(array.get_rest_version()):
            volume_info[volume]["subtype"] = vol.subtype
            volume_info[volume]["priority"] = getattr(vol, "priority", None)
            operator, value = _priority_adjustment(vol)
            volume_info[volume]["priority_adjustment"] = operator + str(value)
        if LooseVersion(SHARED_CAP_API_VERSION) <= LooseVersion(
            array.get_rest_version()
        ):
            volume_info[volume]["snapshots_effective"] = getattr(
                vol.space, "snapshots_effective", None
            )
            volume_info[volume]["unique_effective"] = getattr(
                vol.space, "unique_effective", None
            )
            volume_info[volume]["total_effective"] = getattr(
                vol.space, "total_effective", None
            )
            volume_info[volume]["used_provisioned"] = getattr(
                vol.space, "used_provisioned", None
            )
        if LooseVersion(SUBS_API_VERSION) <= LooseVersion(array.get_rest_version()):
            volume_info[volume]["total_used"] = getattr(vol.space, "total_used", None)
    if LooseVersion(TAGS_API_VERSION) <= LooseVersion(array.get_rest_version()):
        volume_tags = list(array.get_volumes_tags(resource_destroyed=True).items)
        for volume_tag in volume_tags:
            _add_tag(volume_info, volume_tag)
    return volume_info


def generate_vol_dict(array, performance):
    volume_info = {}
    vols = list(array.get_volumes(destroyed=False).items)
    for vol in vols:
        volume = vol.name
        volume_info[volume] = {
            "protocol_endpoint": bool(vol.subtype == "protocol_endpoint"),
            "protocol_endpoint_version": getattr(
                getattr(vol, "protocol_endpoint", None), "container_version", None
            ),
            "size": vol.provisioned,
            "source": getattr(vol.source, "name", None),
            "created_epoch": vol.created,
            "created": time.strftime(
                "%Y-%m-%dT%H:%M:%S", time.localtime(vol.created / 1000)
            ),
            "serial": vol.serial,
            "page83_naa": PURE_OUI + vol.serial,
            "nvme_nguid": "eui.00"
            + vol.serial[0:14].lower()
            + "24a937"
            + vol.serial[-10:].lower(),
            "tags": [],
            "promotion_status": vol.promotion_status,
            "requested_promotion_state": vol.requested_promotion_state,
            "hosts": [],
            "host_groups": [],
            "bandwidth": getattr(vol.qos, "bandwidth_limit", None),
            "iops_limit": getattr(vol.qos, "iops_limit", None),
            "snapshots_space": getattr(vol.space, "snapshots", None),
            # Provide system as this matches the old naming convention
            "system": getattr(vol.space, "unique", None),
            "unique_space": getattr(vol.space, "unique", None),
            "virtual_space": getattr(vol.space, "virtual", None),
            "total_physical_space": getattr(vol.space, "total_physical", None),
            "data_reduction": getattr(vol.space, "data_reduction", None),
            "total_reduction": getattr(vol.space, "total_reduction", None),
            "total_provisioned": getattr(vol.space, "total_provisioned", None),
            "thin_provisioning": getattr(vol.space, "thin_provisioning", None),
            "performance": [],
            "host_encryption_key_status": vol.host_encryption_key_status,
            "subtype": vol.subtype,
        }
        if LooseVersion(SHARED_CAP_API_VERSION) <= LooseVersion(
            array.get_rest_version()
        ):
            volume_info[volume]["snapshots_effective"] = getattr(
                vol.space, "snapshots_effective", None
            )
            volume_info[volume]["unique_effective"] = getattr(
                vol.space, "unique_effective", None
            )
            volume_info[volume]["total_effective"] = getattr(
                vol.space, "total_effective", None
            )
            volume_info[volume]["used_provisioned"] = getattr(
                vol.space, "used_provisioned", None
            )
        if LooseVersion(SUBS_API_VERSION) <= LooseVersion(array.get_rest_version()):
            volume_info[volume]["total_used"] = getattr(vol.space, "total_used", None)
        if LooseVersion(SAFE_MODE_VERSION) <= LooseVersion(array.get_rest_version()):
            volume_info[volume]["priority"] = getattr(vol, "priority", None)
            operator, value = _priority_adjustment(vol)
            volume_info[volume]["priority_adjustment"] = operator + str(value)
        connections = _items(array.get_connections(volume_names=[vol.name]))
        voldict = {}
        for connection in connections:
            voldict = {
                "host": getattr(connection.host, "name", None),
                "lun": getattr(connection, "lun", None),
            }
            if voldict["host"]:
                volume_info[volume]["hosts"].append(voldict)
        voldict = {}
        for connection in connections:
            voldict = {
                "host_group": getattr(connection.host_group, "name", None),
                "lun": getattr(connection, "lun", None),
            }
            if voldict["host_group"]:
                volume_info[volume]["host_groups"].append(voldict)
        volume_info[volume]["host_groups"] = [
            dict(t)
            for t in set(tuple(d.items()) for d in volume_info[volume]["host_groups"])
        ]
    if LooseVersion(TAGS_API_VERSION) <= LooseVersion(array.get_rest_version()):
        volume_tags = list(array.get_volumes_tags(resource_destroyed=False).items)
        for volume_tag in volume_tags:
            _add_tag(volume_info, volume_tag)
    if performance:
        vols_performance = list(array.get_volumes_performance(destroyed=False).items)
        for perf in vols_performance:
            if perf.name in volume_info:
                volume_info[perf.name]["performance"] = {
                    "bytes_per_mirrored_write": getattr(
                        perf, "bytes_per_mirrored_write", None
                    ),
                    "bytes_per_op": getattr(perf, "bytes_per_op", None),
                    "bytes_per_read": getattr(perf, "bytes_per_read", None),
                    "bytes_per_write": getattr(perf, "bytes_per_write", None),
                    "mirrored_write_bytes_per_sec": getattr(
                        perf, "mirrored_write_bytes_per_sec", None
                    ),
                    "mirrored_writes_per_sec": getattr(
                        perf, "mirrored_writes_per_sec", None
                    ),
                    "qos_rate_limit_usec_per_mirrored_write_op": getattr(
                        perf, "qos_rate_limit_usec_per_mirrored_write_op", None
                    ),
                    "qos_rate_limit_usec_per_read_op": getattr(
                        perf, "qos_rate_limit_usec_per_read_op", None
                    ),
                    "qos_rate_limit_usec_per_write_op": getattr(
                        perf, "qos_rate_limit_usec_per_write_op", None
                    ),
                    "queue_usec_per_mirrored_write_op": getattr(
                        perf, "queue_usec_per_mirrored_write_op", None
                    ),
                    "queue_usec_per_read_op": getattr(
                        perf, "queue_usec_per_read_op", None
                    ),
                    "queue_usec_per_write_op": getattr(
                        perf, "queue_usec_per_write_op", None
                    ),
                    "read_bytes_per_sec": getattr(perf, "read_bytes_per_sec", None),
                    "reads_per_sec": getattr(perf, "reads_per_sec", None),
                    "san_usec_per_mirrored_write_op": getattr(
                        perf, "san_usec_per_mirrored_write_op", None
                    ),
                    "san_usec_per_read_op": getattr(perf, "san_usec_per_read_op", None),
                    "san_usec_per_write_op": getattr(
                        perf, "san_usec_per_write_op", None
                    ),
                    "service_usec_per_mirrored_write_op": getattr(
                        perf, "service_usec_per_mirrored_write_op", None
                    ),
                    "service_usec_per_read_op": getattr(
                        perf, "service_usec_per_read_op", None
                    ),
                    "service_usec_per_write_op": getattr(
                        perf, "service_usec_per_write_op", None
                    ),
                    "usec_per_mirrored_write_op": getattr(
                        perf, "usec_per_mirrored_write_op", None
                    ),
                    "usec_per_read_op": getattr(perf, "usec_per_read_op", None),
                    "usec_per_write_op": getattr(perf, "usec_per_write_op", None),
                    "write_bytes_per_sec": getattr(perf, "write_bytes_per_sec", None),
                    "writes_per_sec": getattr(perf, "writes_per_sec", None),
                }
    return volume_info


def generate_host_dict(array, performance):
    host_info = {}
    hosts = list(array.get_hosts().items)
    hosts_balance = list(array.get_hosts_performance_balance().items)
    if performance:
        hosts_performance = list(array.get_hosts_performance().items)
    # Build a live login map (initiator identifier -> set of array target port
    # names) so each host WWN/IQN/NQN can report exactly where it is logged in.
    login_map = {}
    for login in list(array.get_ports_initiators().items):
        target_name = getattr(login.target, "name", None)
        if not target_name:
            continue
        initiator = login.initiator
        init_wwn = getattr(initiator, "wwn", None)
        for key in (
            init_wwn.replace(":", "").upper() if init_wwn else None,
            getattr(initiator, "iqn", None),
            getattr(initiator, "nqn", None),
        ):
            if key:
                login_map.setdefault(key, set()).add(target_name)
    for host in hosts:
        hostname = host.name
        host_info[hostname] = {
            "hgroup": getattr(host.host_group, "name", None),
            "nqn": getattr(host, "nqns", None),
            "iqn": getattr(host, "iqns", None),
            "wwn": getattr(host, "wwns", None),
            "personality": getattr(host, "personality", None),
            "nvme_stretch": getattr(host, "nvme_stretch", None),
            "host_user": getattr(host.chap, "host_user", None),
            "target_user": getattr(host.chap, "target_user", None),
            "target_port": [],
            "logged_in_ports": {},
            "volumes": [],
            "tags": [],
            "performance": [],
            "performance_balance": [],
            "preferred_array": [],
            "destroyed": getattr(host, "destroyed", None),
            "time_remaining": getattr(host, "time_remaining", None),
            "vlan": getattr(host, "vlan", None),
            "is_local": getattr(host, "is_local", True),
        }
        # Report which array target ports each host initiator is logged into.
        # An empty list means the identifier is not logged into any port, so
        # the WWN/IQN/NQN can be safely removed.
        logged_in = {}
        for wwn in getattr(host, "wwns", None) or []:
            logged_in[wwn] = sorted(login_map.get(wwn.replace(":", "").upper(), []))
        for iqn in getattr(host, "iqns", None) or []:
            logged_in[iqn] = sorted(login_map.get(iqn, []))
        for nqn in getattr(host, "nqns", None) or []:
            logged_in[nqn] = sorted(login_map.get(nqn, []))
        host_info[hostname]["logged_in_ports"] = logged_in
        host_connections = _items(array.get_connections(host_names=[hostname]))
        for connection in host_connections:
            # connection.host_group and connection.volume are both optional, so
            # reading through them unguarded raises rather than returning None.
            connection_dict = {
                "hostgroup": getattr(
                    getattr(connection, "host_group", None), "name", None
                ),
                "volume": getattr(getattr(connection, "volume", None), "name", None),
                "lun": getattr(connection, "lun", None),
                "nsid": getattr(connection, "nsid", None),
            }
            host_info[hostname]["volumes"].append(connection_dict)
        for pref_array in host.preferred_arrays:
            # preferred_arrays is a list of Reference objects, not a dict
            host_info[hostname]["preferred_array"].append(pref_array.name)

        if host.is_local:
            host_info[host.name]["port_connectivity"] = host.port_connectivity.details
            host_perf_balance = []
            for balance in hosts_balance:
                if host.name == balance.name:
                    host_balance = {
                        "fraction_relative_to_max": getattr(
                            balance,
                            "fraction_relative_to_max",
                            None,
                        ),
                        "op_count": getattr(balance, "op_count", 0),
                        "target": getattr(balance.target, "name", None),
                        "failed": bool(getattr(balance.target, "failover", 0)),
                    }
                    if host_balance["target"]:
                        host_perf_balance.append(host_balance)
                    host_info[hostname]["target_port"].append(
                        getattr(balance.target, "name", None)
                    )
            host_info[host.name]["performance_balance"].append(host_perf_balance)
    if LooseVersion(TAGS_API_VERSION) <= LooseVersion(array.get_rest_version()):
        host_tags = list(array.get_hosts_tags(resource_destroyed=False).items)
        for tag in host_tags:
            _add_tag(host_info, tag)
    if performance:
        for perf in hosts_performance:
            if perf.name in host_info:
                host_info[perf.name]["performance"] = {
                    "bytes_per_mirrored_write": getattr(
                        perf, "bytes_per_mirrored_write", None
                    ),
                    "bytes_per_op": getattr(perf, "bytes_per_op", None),
                    "bytes_per_read": getattr(perf, "bytes_per_read", None),
                    "bytes_per_write": getattr(perf, "bytes_per_write", None),
                    "mirrored_write_bytes_per_sec": getattr(
                        perf, "mirrored_write_bytes_per_sec", None
                    ),
                    "mirrored_writes_per_sec": getattr(
                        perf, "mirrored_writes_per_sec", None
                    ),
                    "qos_rate_limit_usec_per_mirrored_write_op": getattr(
                        perf, "qos_rate_limit_usec_per_mirrored_write_op", None
                    ),
                    "qos_rate_limit_usec_per_read_op": getattr(
                        perf, "qos_rate_limit_usec_per_read_op", None
                    ),
                    "qos_rate_limit_usec_per_write_op": getattr(
                        perf, "qos_rate_limit_usec_per_write_op", None
                    ),
                    "queue_usec_per_mirrored_write_op": getattr(
                        perf, "queue_usec_per_mirrored_write_op", None
                    ),
                    "queue_usec_per_read_op": getattr(
                        perf, "queue_usec_per_read_op", None
                    ),
                    "queue_usec_per_write_op": getattr(
                        perf, "queue_usec_per_write_op", None
                    ),
                    "read_bytes_per_sec": getattr(perf, "read_bytes_per_sec", None),
                    "reads_per_sec": getattr(perf, "reads_per_sec", None),
                    "san_usec_per_mirrored_write_op": getattr(
                        perf, "san_usec_per_mirrored_write_op", None
                    ),
                    "san_usec_per_read_op": getattr(perf, "san_usec_per_read_op", None),
                    "san_usec_per_write_op": getattr(
                        perf, "san_usec_per_write_op", None
                    ),
                    "service_usec_per_mirrored_write_op": getattr(
                        perf, "service_usec_per_mirrored_write_op", None
                    ),
                    "service_usec_per_read_op": getattr(
                        perf, "service_usec_per_read_op", None
                    ),
                    "service_usec_per_write_op": getattr(
                        perf, "service_usec_per_write_op", None
                    ),
                    "usec_per_mirrored_write_op": getattr(
                        perf, "usec_per_mirrored_write_op", None
                    ),
                    "usec_per_read_op": getattr(perf, "usec_per_read_op", None),
                    "usec_per_write_op": getattr(perf, "usec_per_write_op", None),
                    "write_bytes_per_sec": getattr(perf, "write_bytes_per_sec", None),
                    "writes_per_sec": getattr(perf, "writes_per_sec", None),
                }
    return host_info


def _pgroup_snapshots_by_name(array):
    """Every protection group snapshot on the array, indexed by name

    created and time_remaining are fields of the snapshot, not of its transfer
    record, so building the snaps dict needs both objects. Snapshot names are
    globally unique - the protection group name and the suffix - so one
    unfiltered read serves every protection group, and it costs less than a
    filtered read per group. The unfiltered read includes destroyed
    snapshots, which are the only ones that carry time_remaining.
    """
    res = array.get_protection_group_snapshots()
    if res.status_code != 200:
        return {}
    return {snapshot.name: snapshot for snapshot in list(res.items)}


def _pgroup_snaps_dict(array, protgroup, pgroup_snapshots):
    """Build the snaps dict for one protection group

    Merges each snapshot with its transfer record. Only a replicated snapshot
    has a transfer record, so the snapshots are the source of truth for which
    snapshots exist and the transfers only add the replication detail.
    """
    transfers = {}
    res = array.get_protection_group_snapshots_transfer(names=[protgroup + ".*"])
    if res.status_code == 200:
        transfers = {transfer.name: transfer for transfer in list(res.items)}
    names = set(transfers)
    names.update(name for name in pgroup_snapshots if name.startswith(protgroup + "."))
    snaps = {}
    for name in sorted(names):
        transfer = transfers.get(name)
        snapshot = pgroup_snapshots.get(name)
        # The transfer record says nothing about when a snapshot was taken or
        # how long a destroyed one has left. Reading those two from the
        # transfer is why they were null for every snapshot from 1.37.0
        # onwards - see issue #1078.
        destroyed = getattr(transfer, "destroyed", None)
        if destroyed is None:
            destroyed = getattr(snapshot, "destroyed", None)
        snaps[name] = {
            "time_remaining": getattr(snapshot, "time_remaining", None),
            "created": getattr(snapshot, "created", None),
            "started": getattr(transfer, "started", None),
            "completed": getattr(transfer, "completed", None),
            "physical_bytes_written": getattr(transfer, "physical_bytes_written", None),
            "data_transferred": getattr(transfer, "data_transferred", None),
            "progress": getattr(transfer, "progress", None),
            "destroyed": destroyed,
        }
    return snaps


def generate_del_pgroups_dict(array):
    pgroups_info = {}
    api_version = array.get_rest_version()
    pgroups = list(array.get_protection_groups(destroyed=True).items)
    pgroup_snapshots = _pgroup_snapshots_by_name(array)
    for pgroup in pgroups:
        protgroup = pgroup.name

        pgroups_info[protgroup] = {
            "hgroups": [],
            "hosts": [],
            "source": getattr(pgroup.source, "name", None),
            "targets": [],
            "volumes": [],
            "time_remaining": pgroup.time_remaining,
            "snap_frequency": pgroup.snapshot_schedule.frequency,
            "replicate_frequency": pgroup.replication_schedule.frequency,
            "snap_enabled": pgroup.snapshot_schedule.enabled,
            "replicate_enabled": pgroup.replication_schedule.enabled,
            "snap_at": getattr(pgroup.snapshot_schedule, "at", None),
            "replicate_at": getattr(pgroup.replication_schedule, "at", None),
            "replicate_blackout": {
                "start": getattr(pgroup.replication_schedule.blackout, "start", None),
                "end": getattr(pgroup.replication_schedule.blackout, "end", None),
            },
            **_pgroup_retention(pgroup, api_version),
            "snaps": {},
            "snapshots": getattr(pgroup.space, "snapshots", None),
            "shared": getattr(pgroup.space, "shared", None),
            "data_reduction": getattr(pgroup.space, "data_reduction", None),
            "thin_provisioning": getattr(pgroup.space, "thin_provisioning", None),
            "total_physical": getattr(pgroup.space, "total_physical", None),
            "total_provisioned": getattr(pgroup.space, "total_provisioned", None),
            "total_reduction": getattr(pgroup.space, "total_reduction", None),
            "unique": getattr(pgroup.space, "unique", None),
            "virtual": getattr(pgroup.space, "virtual", None),
            "replication": getattr(pgroup.space, "replication", None),
            "used_provisioned": getattr(pgroup.space, "used_provisioned", None),
            "is_local": getattr(pgroup, "is_local", True),
            "tags": [],
        }
        pgroups_info[protgroup]["snaps"] = _pgroup_snaps_dict(
            array, protgroup, pgroup_snapshots
        )
        pgroup_volumes = _items(
            array.get_protection_groups_volumes(group_names=[protgroup])
        )
        for pg_vol in pgroup_volumes:
            pgroups_info[protgroup]["volumes"].append(pg_vol.member.name)
        pgroup_hosts = _items(
            array.get_protection_groups_hosts(group_names=[protgroup])
        )
        for pg_host in pgroup_hosts:
            pgroups_info[protgroup]["hosts"].append(pg_host.member.name)
        pgroup_hgs = _items(
            array.get_protection_groups_host_groups(group_names=[protgroup])
        )
        for pg_hg in pgroup_hgs:
            pgroups_info[protgroup]["hgroups"].append(pg_hg.member.name)
        pgroup_targets = _items(
            array.get_protection_groups_targets(group_names=[protgroup])
        )
        for pg_target in pgroup_targets:
            pgroups_info[protgroup]["targets"].append(pg_target.member.name)
        if LooseVersion(SHARED_CAP_API_VERSION) <= LooseVersion(api_version):
            pgroups_info[protgroup]["deleted_volumes"] = []
            volumes = _items(
                array.get_protection_groups_volumes(group_names=[protgroup])
            )
            if volumes:
                for volume in volumes:
                    if volume.member.destroyed:
                        pgroups_info[protgroup]["deleted_volumes"].append(
                            volume.member.name
                        )
            else:
                pgroups_info[protgroup]["deleted_volumes"] = None
        if LooseVersion(PER_PG_VERSION) <= LooseVersion(api_version):
            res = array.get_protection_groups(names=[protgroup])
            if res.status_code == 200:
                pg_info = list(res.items)[0]
                pgroups_info[protgroup]["retention_lock"] = getattr(
                    pg_info, "retention_lock", None
                )
                pgroups_info[protgroup]["manual_eradication"] = getattr(
                    pg_info.eradication_config, "manual_eradication", None
                )
    if LooseVersion(TAGS_API_VERSION) <= LooseVersion(array.get_rest_version()):
        pgroup_tags = list(
            array.get_protection_groups_tags(resource_destroyed=True).items
        )
        for tag in pgroup_tags:
            _add_tag(pgroups_info, tag)
    return pgroups_info


def generate_pgroups_dict(array):
    pgroups_info = {}
    api_version = array.get_rest_version()
    pgroups = list(array.get_protection_groups(destroyed=False).items)
    pgroup_snapshots = _pgroup_snapshots_by_name(array)
    for pgroup in pgroups:
        protgroup = pgroup.name
        pgroups_info[protgroup] = {
            "hgroups": [],
            "hosts": [],
            "source": getattr(pgroup.source, "name", None),
            "targets": [],
            "volumes": [],
            "snap_frequency": pgroup.snapshot_schedule.frequency,
            "replicate_frequency": pgroup.replication_schedule.frequency,
            "snap_enabled": pgroup.snapshot_schedule.enabled,
            "replicate_enabled": pgroup.replication_schedule.enabled,
            "snap_at": getattr(pgroup.snapshot_schedule, "at", None),
            "replicate_at": getattr(pgroup.replication_schedule, "at", None),
            "replicate_blackout": {
                "start": getattr(pgroup.replication_schedule.blackout, "start", None),
                "end": getattr(pgroup.replication_schedule.blackout, "end", None),
            },
            **_pgroup_retention(pgroup, api_version),
            "snaps": {},
            "snapshots": getattr(pgroup.space, "snapshots", None),
            "shared": getattr(pgroup.space, "shared", None),
            "data_reduction": getattr(pgroup.space, "data_reduction", None),
            "thin_provisioning": getattr(pgroup.space, "thin_provisioning", None),
            "total_physical": getattr(pgroup.space, "total_physical", None),
            "total_provisioned": getattr(pgroup.space, "total_provisioned", None),
            "total_reduction": getattr(pgroup.space, "total_reduction", None),
            "unique": getattr(pgroup.space, "unique", None),
            "virtual": getattr(pgroup.space, "virtual", None),
            "replication": getattr(pgroup.space, "replication", None),
            "used_provisioned": getattr(pgroup.space, "used_provisioned", None),
            "is_local": getattr(pgroup, "is_local", True),
            "tags": [],
        }
        pgroups_info[protgroup]["snaps"] = _pgroup_snaps_dict(
            array, protgroup, pgroup_snapshots
        )
        pgroup_volumes = _items(
            array.get_protection_groups_volumes(group_names=[protgroup])
        )
        for pg_vol in pgroup_volumes:
            pgroups_info[protgroup]["volumes"].append(pg_vol.member.name)
        pgroup_hosts = _items(
            array.get_protection_groups_hosts(group_names=[protgroup])
        )
        for pg_host in pgroup_hosts:
            pgroups_info[protgroup]["hosts"].append(pg_host.member.name)
        pgroup_hgs = _items(
            array.get_protection_groups_host_groups(group_names=[protgroup])
        )
        for pg_hg in pgroup_hgs:
            pgroups_info[protgroup]["hgroups"].append(pg_hg.member.name)
        pgroup_targets = _items(
            array.get_protection_groups_targets(group_names=[protgroup])
        )
        for pg_target in pgroup_targets:
            pgroups_info[protgroup]["targets"].append(pg_target.member.name)
        if LooseVersion(SHARED_CAP_API_VERSION) <= LooseVersion(api_version):
            pgroups_info[protgroup]["deleted_volumes"] = []
            volumes = _items(
                array.get_protection_groups_volumes(group_names=[protgroup])
            )
            if volumes:
                for volume in volumes:
                    if volume.member.destroyed:
                        pgroups_info[protgroup]["deleted_volumes"].append(
                            volume.member.name
                        )
            else:
                pgroups_info[protgroup]["deleted_volumes"] = None
        if LooseVersion(PER_PG_VERSION) <= LooseVersion(api_version):
            res = array.get_protection_groups(names=[protgroup])
            if res.status_code == 200:
                pg_info = list(res.items)[0]
                pgroups_info[protgroup]["retention_lock"] = getattr(
                    pg_info, "retention_lock", None
                )
                pgroups_info[protgroup]["manual_eradication"] = getattr(
                    pg_info.eradication_config, "manual_eradication", None
                )
    if LooseVersion(TAGS_API_VERSION) <= LooseVersion(array.get_rest_version()):
        pgroup_tags = list(
            array.get_protection_groups_tags(resource_destroyed=False).items
        )
        for tag in pgroup_tags:
            _add_tag(pgroups_info, tag)
    return pgroups_info


def generate_rl_dict(array):
    rl_info = {}
    lag = None
    rlinks = list(array.get_pod_replica_links().items)
    for rlink in rlinks:
        link_name = rlink.local_pod.name
        if hasattr(rlink, "recovery_point"):
            since_epoch = rlink.recovery_point / 1000
            recovery_datatime = time.strftime(
                "%Y-%m-%d %H:%M:%S", time.localtime(since_epoch)
            )
        else:
            recovery_datatime = None
        if hasattr(rlink, "lag"):
            lag = str(rlink.lag / 1000) + "s"
        rl_info[link_name] = {
            "status": rlink.status,
            "direction": rlink.direction,
            "lag": lag,
            "remote_pod_name": rlink.remote_pod.name,
            "remote_names": rlink.remotes[0].name,
            "recovery_point": recovery_datatime,
        }
    return rl_info


def generate_del_pods_dict(array):
    pods_info = {}
    pods = list(array.get_pods(destroyed=True).items)
    for pod in pods:
        name = pod.name
        pods_info[name] = {
            "arrays": [],
            "mediator": pod.mediator,
            "mediator_version": getattr(pod, "mediator_version", None),
            "time_remaining": pod.time_remaining,
            "link_source_count": pod.link_source_count,
            "link_target_count": pod.link_target_count,
            "promotion_status": pod.promotion_status,
            "requested_promotion_state": pod.requested_promotion_state,
            "failover_preference": [],
            "snapshots": getattr(pod.space, "snapshots", None),
            "shared": getattr(pod.space, "shared", None),
            "data_reduction": getattr(pod.space, "data_reduction", None),
            "thin_provisioning": getattr(pod.space, "thin_provisioning", None),
            "total_physical": getattr(pod.space, "total_physical", None),
            "total_provisioned": getattr(pod.space, "total_provisioned", None),
            "total_reduction": getattr(pod.space, "total_reduction", None),
            "unique": getattr(pod.space, "unique", None),
            "virtual": getattr(pod.space, "virtual", None),
            "replication": getattr(pod.space, "replication", None),
            "used_provisioned": getattr(pod.space, "used_provisioned", None),
            "quota_limit": getattr(pod, "quota_limit", None),
            "total_used": getattr(pod.space, "total_used", None),
            "tags": [],
        }
        for preferences in pod.failover_preferences:
            pods_info[name]["failover_preference"].append(
                {
                    "array_id": preferences.id,
                    "name": preferences.name,
                }
            )
        for pod_array in pod.arrays:
            frozen_datetime = None
            if hasattr(pod_array, "frozen_at"):
                frozen_time = pod_array.frozen_at / 1000
                frozen_datetime = time.strftime(
                    "%Y-%m-%d %H:%M:%S", time.localtime(frozen_time)
                )
            pods_info[name]["arrays"].append(
                {
                    "name": getattr(getattr(pod_array, "member", None), "name", None)
                    or pod_array.name,
                    "type": getattr(
                        getattr(pod_array, "member", None), "resource_type", None
                    )
                    or "arrays",
                    "pre_elected": getattr(pod_array, "pre_elected", False),
                    "frozen_at": frozen_datetime,
                    "progress": getattr(pod_array, "progress", None),
                    "status": getattr(pod_array, "status", None),
                }
            )
    if LooseVersion(TAGS_API_VERSION) <= LooseVersion(array.get_rest_version()):
        pods_tags = list(array.get_pods_tags(resource_destroyed=True).items)
        for tag in pods_tags:
            _add_tag(pods_info, tag)
    return pods_info


def generate_pods_dict(array, performance):
    pods_info = {}
    pods = list(array.get_pods(destroyed=False).items)
    for pod in pods:
        name = pod.name
        pods_info[name] = {
            "arrays": [],
            "mediator": pod.mediator,
            "mediator_version": getattr(pod, "mediator_version", None),
            "link_source_count": pod.link_source_count,
            "link_target_count": pod.link_target_count,
            "promotion_status": pod.promotion_status,
            "requested_promotion_state": pod.requested_promotion_state,
            "failover_preference": [],
            "snapshots": getattr(pod.space, "snapshots", None),
            "shared": getattr(pod.space, "shared", None),
            "data_reduction": getattr(pod.space, "data_reduction", None),
            "thin_provisioning": getattr(pod.space, "thin_provisioning", None),
            "total_physical": getattr(pod.space, "total_physical", None),
            "total_provisioned": getattr(pod.space, "total_provisioned", None),
            "total_reduction": getattr(pod.space, "total_reduction", None),
            "unique": getattr(pod.space, "unique", None),
            "virtual": getattr(pod.space, "virtual", None),
            "replication": getattr(pod.space, "replication", None),
            "used_provisioned": getattr(pod.space, "used_provisioned", None),
            "quota_limit": getattr(pod, "quota_limit", None),
            "total_used": getattr(pod.space, "total_used", None),
            "tags": [],
            "source": getattr(pod.source, "name", None),
        }
        for preferences in pod.failover_preferences:
            pods_info[name]["failover_preference"].append(
                {
                    "array_id": preferences.id,
                    "name": preferences.name,
                }
            )
        for pod_array in pod.arrays:
            frozen_datetime = None
            if hasattr(pod_array, "frozen_at"):
                frozen_time = pod_array.frozen_at / 1000
                frozen_datetime = time.strftime(
                    "%Y-%m-%d %H:%M:%S", time.localtime(frozen_time)
                )
            pods_info[name]["arrays"].append(
                {
                    "array_id": pod_array.id,
                    "name": getattr(getattr(pod_array, "member", None), "name", None)
                    or pod_array.name,
                    "type": getattr(
                        getattr(pod_array, "member", None), "resource_type", None
                    )
                    or "arrays",
                    "pre_elected": getattr(pod_array, "pre_elected", False),
                    "frozen_at": frozen_datetime,
                    "progress": getattr(pod_array, "progress", None),
                    "mediator_status": getattr(pod_array, "mediator_status", None),
                    "status": getattr(pod_array, "status", None),
                }
            )
    if LooseVersion(TAGS_API_VERSION) <= LooseVersion(array.get_rest_version()):
        pods_tags = list(array.get_pods_tags(resource_destroyed=False).items)
        for tag in pods_tags:
            _add_tag(pods_info, tag)
    if performance:
        pods_performance = list(array.get_pods_performance().items)
        for perf in pods_performance:
            if perf.name in pods_info:
                pods_info[perf.name]["performance"] = {
                    "bytes_per_mirrored_write": getattr(
                        perf, "bytes_per_mirrored_write", None
                    ),
                    "bytes_per_op": getattr(perf, "bytes_per_op", None),
                    "bytes_per_read": getattr(perf, "bytes_per_read", None),
                    "bytes_per_write": getattr(perf, "bytes_per_write", None),
                    "mirrored_write_bytes_per_sec": getattr(
                        perf, "mirrored_write_bytes_per_sec", None
                    ),
                    "mirrored_writes_per_sec": getattr(
                        perf, "mirrored_writes_per_sec", None
                    ),
                    "others_per_sec": getattr(perf, "others_per_sec", None),
                    "qos_rate_limit_usec_per_mirrored_write_op": getattr(
                        perf, "qos_rate_limit_usec_per_mirrored_write_op", None
                    ),
                    "qos_rate_limit_usec_per_read_op": getattr(
                        perf, "qos_rate_limit_usec_per_read_op", None
                    ),
                    "qos_rate_limit_usec_per_write_op": getattr(
                        perf, "qos_rate_limit_usec_per_write_op", None
                    ),
                    "queue_usec_per_mirrored_write_op": getattr(
                        perf, "queue_usec_per_mirrored_write_op", None
                    ),
                    "queue_usec_per_read_op": getattr(
                        perf, "queue_usec_per_read_op", None
                    ),
                    "queue_usec_per_write_op": getattr(
                        perf, "queue_usec_per_write_op", None
                    ),
                    "read_bytes_per_sec": getattr(perf, "read_bytes_per_sec", None),
                    "reads_per_sec": getattr(perf, "reads_per_sec", None),
                    "san_usec_per_mirrored_write_op": getattr(
                        perf, "san_usec_per_mirrored_write_op", None
                    ),
                    "san_usec_per_read_op": getattr(perf, "san_usec_per_read_op", None),
                    "san_usec_per_write_op": getattr(
                        perf, "san_usec_per_write_op", None
                    ),
                    "service_usec_per_mirrored_write_op": getattr(
                        perf, "service_usec_per_mirrored_write_op", None
                    ),
                    "service_usec_per_read_op": getattr(
                        perf, "service_usec_per_read_op", None
                    ),
                    "service_usec_per_write_op": getattr(
                        perf, "service_usec_per_write_op", None
                    ),
                    "usec_per_mirrored_write_op": getattr(
                        perf, "usec_per_mirrored_write_op", None
                    ),
                    "usec_per_read_op": getattr(perf, "usec_per_read_op", None),
                    "usec_per_write_op": getattr(perf, "usec_per_write_op", None),
                    "write_bytes_per_sec": getattr(perf, "write_bytes_per_sec", None),
                    "writes_per_sec": getattr(perf, "writes_per_sec", None),
                }
                pods_info[perf.name]["performance"].update(_antivirus_perf(perf))
    return pods_info


def generate_conn_array_dict(array):
    conn_array_info = {}
    carrays = list(array.get_array_connections().items)
    for carray in carrays:
        arrayname = carray.name
        conn_array_info[arrayname] = {
            "array_id": carray.id,
            "version": getattr(carray, "version", None),
            "status": carray.status,
            "type": carray.type,
            "mgmt_ip": getattr(carray, "management_address", "-"),
            "repl_ip": getattr(carray, "replication_addresses", "-"),
            "transport": getattr(carray, "replication_transport", "Unknown"),
            "throttling": {},
        }
        if hasattr(carray, "throttle"):
            if bool(carray.throttle.to_dict()):
                conn_array_info[arrayname]["throttled"] = True
                if hasattr(carray.throttle, "window"):
                    conn_array_info[arrayname]["throttling"][
                        "window"
                    ] = carray.throttle.window.to_dict()
                if hasattr(carray.throttle, "default_limit"):
                    conn_array_info[arrayname]["throttling"][
                        "default_limit"
                    ] = carray.throttle.default_limit
                if hasattr(carray.throttle, "window_limit"):
                    conn_array_info[arrayname]["throttling"][
                        "window_limit"
                    ] = carray.throttle.window_limit
    return conn_array_info


def generate_apps_dict(array):
    apps_info = {}
    apps = list(array.get_apps().items)
    for app in apps:
        appname = app.name
        apps_info[appname] = {
            "enabled": getattr(app, "enabled", None),
            "version": getattr(app, "version", None),
            "status": getattr(app, "status", None),
            "description": getattr(app, "description", None),
            "details": getattr(app, "details", None),
            "vnc_enabled": getattr(app, "vnc_enabled", None),
        }
    app_nodes = list(array.get_apps_nodes().items)
    for app_node in app_nodes:
        # A node is named by the app it belongs to; the first node of an
        # app supplies index and vnc
        appname = getattr(getattr(app_node, "app", None), "name", None)
        if appname in apps_info and "index" not in apps_info[appname]:
            apps_info[appname]["index"] = getattr(app_node, "index", None)
            apps_info[appname]["vnc"] = getattr(app_node, "vnc", None)
    return apps_info


def generate_vgroups_dict(array, performance):
    vgroups_info = {}
    vgroups = list(array.get_volume_groups(destroyed=False).items)
    for vgroup in vgroups:
        name = vgroup.name
        vgroups_info[name] = {
            "volumes": [],
            "performance": [],
            "snapshots_space": getattr(vgroup.space, "snapshots", None),
            "system": getattr(vgroup.space, "unique", None),  # Backwards compatibility
            "unique_space": getattr(vgroup.space, "unique", None),
            "virtual_space": getattr(vgroup.space, "virtual", None),
            "data_reduction": getattr(vgroup.space, "data_reduction", None),
            "total_reduction": getattr(vgroup.space, "total_reduction", None),
            "total_provisioned": getattr(vgroup.space, "total_provisioned", None),
            "thin_provisioning": getattr(vgroup.space, "thin_provisioning", None),
            "used_provisioned": getattr(vgroup.space, "used_provisioned", None),
            "bandwidth_limit": getattr(vgroup.qos, "bandwidth_limit", ""),
            "iops_limit": getattr(vgroup.qos, "iops_limit", ""),
            "total_used": getattr(vgroup.space, "total_used", None),
            "tags": [],
        }
        operator, value = _priority_adjustment(vgroup)
        vgroups_info[name]["priority_adjustment"] = operator + str(value)
    if LooseVersion(TAGS_API_VERSION) <= LooseVersion(array.get_rest_version()):
        vgroup_tags = list(array.get_volume_groups_tags(resource_destroyed=False).items)
        for tag in vgroup_tags:
            _add_tag(vgroups_info, tag)
    if performance:
        vgs_performance = list(array.get_volume_groups_performance().items)
        for perf in vgs_performance:
            if perf.name in vgroups_info:
                vgroups_info[perf.name]["performance"] = {
                    "bytes_per_mirrored_write": getattr(
                        perf, "bytes_per_mirrored_write", None
                    ),
                    "bytes_per_op": getattr(perf, "bytes_per_op", None),
                    "bytes_per_read": getattr(perf, "bytes_per_read", None),
                    "bytes_per_write": getattr(perf, "bytes_per_write", None),
                    "mirrored_write_bytes_per_sec": getattr(
                        perf, "mirrored_write_bytes_per_sec", None
                    ),
                    "mirrored_writes_per_sec": getattr(
                        perf, "mirrored_writes_per_sec", None
                    ),
                    "qos_rate_limit_usec_per_mirrored_write_op": getattr(
                        perf, "qos_rate_limit_usec_per_mirrored_write_op", None
                    ),
                    "qos_rate_limit_usec_per_read_op": getattr(
                        perf, "qos_rate_limit_usec_per_read_op", None
                    ),
                    "qos_rate_limit_usec_per_write_op": getattr(
                        perf, "qos_rate_limit_usec_per_write_op", None
                    ),
                    "queue_usec_per_mirrored_write_op": getattr(
                        perf, "queue_usec_per_mirrored_write_op", None
                    ),
                    "queue_usec_per_read_op": getattr(
                        perf, "queue_usec_per_read_op", None
                    ),
                    "queue_usec_per_write_op": getattr(
                        perf, "queue_usec_per_write_op", None
                    ),
                    "read_bytes_per_sec": getattr(perf, "read_bytes_per_sec", None),
                    "reads_per_sec": getattr(perf, "reads_per_sec", None),
                    "san_usec_per_mirrored_write_op": getattr(
                        perf, "san_usec_per_mirrored_write_op", None
                    ),
                    "san_usec_per_read_op": getattr(perf, "san_usec_per_read_op", None),
                    "san_usec_per_write_op": getattr(
                        perf, "san_usec_per_write_op", None
                    ),
                    "service_usec_per_mirrored_write_op": getattr(
                        perf, "service_usec_per_mirrored_write_op", None
                    ),
                    "service_usec_per_read_op": getattr(
                        perf, "service_usec_per_read_op", None
                    ),
                    "service_usec_per_write_op": getattr(
                        perf, "service_usec_per_write_op", None
                    ),
                    "usec_per_mirrored_write_op": getattr(
                        perf, "usec_per_mirrored_write_op", None
                    ),
                    "usec_per_read_op": getattr(perf, "usec_per_read_op", None),
                    "usec_per_write_op": getattr(perf, "usec_per_write_op", None),
                    "write_bytes_per_sec": getattr(perf, "write_bytes_per_sec", None),
                    "writes_per_sec": getattr(perf, "writes_per_sec", None),
                }
    vg_volumes = list(array.get_volume_groups_volumes().items)
    for vg_vol in vg_volumes:
        group_name = vg_vol.group.name
        vgroups_info[group_name]["volumes"].append(vg_vol.member.name)
    return vgroups_info


def generate_del_vgroups_dict(array):
    vgroups_info = {}
    vgroups = list(array.get_volume_groups(destroyed=True).items)
    for vgroup in vgroups:
        name = vgroup.name
        vgroups_info[name] = {
            "volumes": [],
            "performance": [],
            "snapshots_space": getattr(vgroup.space, "snapshots", None),
            "system": getattr(vgroup.space, "unique", None),  # Backwards compatibility
            "unique_space": getattr(vgroup.space, "unique", None),
            "virtual_space": getattr(vgroup.space, "virtual", None),
            "data_reduction": getattr(vgroup.space, "data_reduction", None),
            "total_reduction": getattr(vgroup.space, "total_reduction", None),
            "total_provisioned": getattr(vgroup.space, "total_provisioned", None),
            "thin_provisioning": getattr(vgroup.space, "thin_provisioning", None),
            "used_provisioned": getattr(vgroup.space, "used_provisioned", None),
            "bandwidth_limit": getattr(vgroup.qos, "bandwidth_limit", ""),
            "iops_limit": getattr(vgroup.qos, "iops_limit", ""),
            "total_used": getattr(vgroup.space, "total_used", None),
            "tags": [],
        }
        operator, value = _priority_adjustment(vgroup)
        vgroups_info[name]["priority_adjustment"] = operator + str(value)
    vg_volumes = list(array.get_volume_groups_volumes().items)
    for vg_vol in vg_volumes:
        group_name = vg_vol.group.name
        if group_name in vgroups_info:
            vgroups_info[group_name]["volumes"].append(vg_vol.member.name)
    if LooseVersion(TAGS_API_VERSION) <= LooseVersion(array.get_rest_version()):
        vgroup_tags = list(array.get_volume_groups_tags(resource_destroyed=True).items)
        for tag in vgroup_tags:
            _add_tag(vgroups_info, tag)
    return vgroups_info


def generate_certs_dict(array):
    certs_info = {}
    certs = list(array.get_certificates().items)
    for cert in certs:
        certificate = cert.name
        valid_from = time.strftime(
            "%a, %d %b %Y %H:%M:%S %Z",
            time.localtime(cert.valid_from / 1000),
        )
        valid_to = time.strftime(
            "%a, %d %b %Y %H:%M:%S %Z",
            time.localtime(cert.valid_to / 1000),
        )
        certs_info[certificate] = {
            "status": cert.status,
            "issued_to": getattr(cert, "issued_to", None),
            "valid_from": valid_from,
            "locality": getattr(cert, "locality", None),
            "country": getattr(cert, "country", None),
            "issued_by": getattr(cert, "issued_by", None),
            "valid_to": valid_to,
            "state": getattr(cert, "state", None),
            "key_algorithm": getattr(cert, "key_algorithm", None),
            "key_size": getattr(cert, "key_size", None),
            "org_unit": getattr(cert, "organizational_unit", None),
            "common_name": getattr(cert, "common_name", None),
            "organization": getattr(cert, "organization", None),
            "email": getattr(cert, "email", None),
            "certificate_type": getattr(cert, "certificate_type", None),
            "alternative_names": getattr(cert, "subject_alternative_names", None),
        }
    return certs_info


def generate_kmip_dict(array):
    kmip_info = {}
    kmips = list(array.get_kmip().items)
    for kmip in kmips:
        key = kmip.name
        kmip_info[key] = {
            "certificate": kmip.certificate.name,
            "ca_certificate": getattr(kmip, "ca_certificate", None),
            "ca_cert_configured": True,
            "uri": kmip.uris,
        }
    return kmip_info


def generate_nfs_offload_dict(array):
    offload_info = {}
    offloads_res = array.get_offloads(protocol="nfs")
    if offloads_res.status_code == 200:
        offloads = list(offloads_res.items)
        for offload in offloads:
            name = offload.name
            offload_info[name] = {
                "status": offload.status,
                "mount_point": getattr(offload.nfs, "mount_point", None),
                "protocol": offload.protocol,
                "profile": getattr(offload.nfs, "profile", None),
                "mount_options": getattr(offload.nfs, "mount_options", None),
                "address": getattr(offload.nfs, "address", None),
                "snapshots": getattr(offload.space, "snapshots", None),
                "shared": getattr(offload.space, "shared", None),
                "data_reduction": getattr(offload.space, "data_reduction", None),
                "thin_provisioning": getattr(offload.space, "thin_provisioning", None),
                "total_physical": getattr(offload.space, "total_physical", None),
                "total_provisioned": getattr(offload.space, "total_provisioned", None),
                "total_reduction": getattr(offload.space, "total_reduction", None),
                "unique": getattr(offload.space, "unique", None),
                "virtual": getattr(offload.space, "virtual", None),
                "replication": getattr(offload.space, "replication", None),
                "used_provisioned": getattr(offload.space, "used_provisioned", None),
                "total_used": getattr(offload.space, "total_used", None),
            }
    return offload_info


def generate_s3_offload_dict(array):
    offload_info = {}
    offloads_res = array.get_offloads(protocol="s3")
    if offloads_res.status_code == 200:
        offloads = list(offloads_res.items)
        for offload in offloads:
            name = offload.name
            offload_info[name] = {
                "status": offload.status,
                "bucket": getattr(offload.s3, "bucket", None),
                "protocol": offload.protocol,
                "uri": getattr(offload.s3, "uri", None),
                "auth_region": getattr(offload.s3, "auth_region", None),
                "profile": getattr(offload.s3, "profile", None),
                "access_key_id": getattr(offload.s3, "access_key_id", None),
                "placement_strategy": getattr(offload.s3, "placement_strategy", None),
                "snapshots": getattr(offload.space, "snapshots", None),
                "shared": getattr(offload.space, "shared", None),
                "data_reduction": getattr(offload.space, "data_reduction", None),
                "thin_provisioning": getattr(offload.space, "thin_provisioning", None),
                "total_physical": getattr(offload.space, "total_physical", None),
                "total_provisioned": getattr(offload.space, "total_provisioned", None),
                "total_reduction": getattr(offload.space, "total_reduction", None),
                "unique": getattr(offload.space, "unique", None),
                "virtual": getattr(offload.space, "virtual", None),
                "replication": getattr(offload.space, "replication", None),
                "used_provisioned": getattr(offload.space, "used_provisioned", None),
                "total_used": getattr(offload.space, "total_used", None),
            }
    return offload_info


def generate_azure_offload_dict(array):
    offload_info = {}
    offloads_res = array.get_offloads(protocol="azure")
    if offloads_res.status_code == 200:
        offloads = list(offloads_res.items)
        for offload in offloads:
            name = offload.name
            offload_info[name] = {
                "status": offload.status,
                "account_name": getattr(offload.azure, "account_name", None),
                "profile": getattr(offload.azure, "profile", None),
                "protocol": offload.protocol,
                "secret_access_key": getattr(offload.azure, "secret_access_key", None),
                "container_name": getattr(offload.azure, "container_name", None),
                "snapshots": getattr(offload.space, "snapshots", None),
                "shared": getattr(offload.space, "shared", None),
                "data_reduction": getattr(offload.space, "data_reduction", None),
                "thin_provisioning": getattr(offload.space, "thin_provisioning", None),
                "total_physical": getattr(offload.space, "total_physical", None),
                "total_provisioned": getattr(offload.space, "total_provisioned", None),
                "total_reduction": getattr(offload.space, "total_reduction", None),
                "unique": getattr(offload.space, "unique", None),
                "virtual": getattr(offload.space, "virtual", None),
                "replication": getattr(offload.space, "replication", None),
                "used_provisioned": getattr(offload.space, "used_provisioned", None),
                "total_used": getattr(offload.space, "total_used", None),
            }
    return offload_info


def generate_google_offload_dict(array):
    offload_info = {}
    offloads_res = array.get_offloads(protocol="google-cloud")
    if offloads_res.status_code == 200:
        offloads = list(offloads_res.items)
        for offload in offloads:
            name = offload.name
            offload_info[name] = {
                "access_key_id": getattr(offload.google_cloud, "access_key_id", None),
                "bucket": getattr(offload.google_cloud, "bucket", None),
                "profile": getattr(offload.google_cloud, "profile", None),
                "secret_access_key": getattr(
                    offload.google_cloud, "secret_access_key", None
                ),
                "snapshots": getattr(offload.space, "snapshots", None),
                "shared": getattr(offload.space, "shared", None),
                "data_reduction": getattr(offload.space, "data_reduction", None),
                "thin_provisioning": getattr(offload.space, "thin_provisioning", None),
                "total_physical": getattr(offload.space, "total_physical", None),
                "total_provisioned": getattr(offload.space, "total_provisioned", None),
                "total_reduction": getattr(offload.space, "total_reduction", None),
                "unique": getattr(offload.space, "unique", None),
                "virtual": getattr(offload.space, "virtual", None),
                "replication": getattr(offload.space, "replication", None),
                "used_provisioned": getattr(offload.space, "used_provisioned", None),
                "total_used": getattr(offload.space, "total_used", None),
            }
    return offload_info


def generate_hgroups_dict(array, performance):
    hgroups_info = {}
    hgroups = list(array.get_host_groups().items)
    for hgroup in hgroups:
        name = hgroup.name
        hgroups_info[name] = {
            "hosts": [],
            "pgs": [],
            "vols": [],
            "tags": [],
            "snapshots": getattr(hgroup.space, "snapshots", None),
            "data_reduction": getattr(hgroup.space, "data_reduction", None),
            "thin_provisioning": getattr(hgroup.space, "thin_provisioning", None),
            "total_physical": getattr(hgroup.space, "total_physical", None),
            "total_provisioned": getattr(hgroup.space, "total_provisioned", None),
            "total_reduction": getattr(hgroup.space, "total_reduction", None),
            "unique": getattr(hgroup.space, "unique", None),
            "virtual": getattr(hgroup.space, "virtual", None),
            "used_provisioned": getattr(hgroup.space, "used_provisioned", None),
            "total_used": getattr(hgroup.space, "total_used", None),
            "destroyed": getattr(hgroup, "destroyed", False),
            "time_remaining": getattr(hgroup, "time_remaining", None),
            "is_local": getattr(hgroup, "is_local", True),
        }
    if LooseVersion(TAGS_API_VERSION) <= LooseVersion(array.get_rest_version()):
        hgroup_tags = list(array.get_host_groups_tags(resource_destroyed=False).items)
        for tag in hgroup_tags:
            _add_tag(hgroups_info, tag)
    if performance:
        hgs_performance = list(array.get_host_groups_performance().items)
        for perf in hgs_performance:
            if perf.name in hgroups_info:
                hgroups_info[perf.name]["performance"] = {
                    "bytes_per_mirrored_write": getattr(
                        perf, "bytes_per_mirrored_write", None
                    ),
                    "bytes_per_op": getattr(perf, "bytes_per_op", None),
                    "bytes_per_read": getattr(perf, "bytes_per_read", None),
                    "bytes_per_write": getattr(perf, "bytes_per_write", None),
                    "mirrored_write_bytes_per_sec": getattr(
                        perf, "mirrored_write_bytes_per_sec", None
                    ),
                    "mirrored_writes_per_sec": getattr(
                        perf, "mirrored_writes_per_sec", None
                    ),
                    "qos_rate_limit_usec_per_mirrored_write_op": getattr(
                        perf, "qos_rate_limit_usec_per_mirrored_write_op", None
                    ),
                    "qos_rate_limit_usec_per_read_op": getattr(
                        perf, "qos_rate_limit_usec_per_read_op", None
                    ),
                    "qos_rate_limit_usec_per_write_op": getattr(
                        perf, "qos_rate_limit_usec_per_write_op", None
                    ),
                    "queue_usec_per_mirrored_write_op": getattr(
                        perf, "queue_usec_per_mirrored_write_op", None
                    ),
                    "queue_usec_per_read_op": getattr(
                        perf, "queue_usec_per_read_op", None
                    ),
                    "queue_usec_per_write_op": getattr(
                        perf, "queue_usec_per_write_op", None
                    ),
                    "read_bytes_per_sec": getattr(perf, "read_bytes_per_sec", None),
                    "reads_per_sec": getattr(perf, "reads_per_sec", None),
                    "san_usec_per_mirrored_write_op": getattr(
                        perf, "san_usec_per_mirrored_write_op", None
                    ),
                    "san_usec_per_read_op": getattr(perf, "san_usec_per_read_op", None),
                    "san_usec_per_write_op": getattr(
                        perf, "san_usec_per_write_op", None
                    ),
                    "service_usec_per_mirrored_write_op": getattr(
                        perf, "service_usec_per_mirrored_write_op", None
                    ),
                    "service_usec_per_read_op": getattr(
                        perf, "service_usec_per_read_op", None
                    ),
                    "service_usec_per_write_op": getattr(
                        perf, "service_usec_per_write_op", None
                    ),
                    "usec_per_mirrored_write_op": getattr(
                        perf, "usec_per_mirrored_write_op", None
                    ),
                    "usec_per_read_op": getattr(perf, "usec_per_read_op", None),
                    "usec_per_write_op": getattr(perf, "usec_per_write_op", None),
                    "write_bytes_per_sec": getattr(perf, "write_bytes_per_sec", None),
                    "writes_per_sec": getattr(perf, "writes_per_sec", None),
                }
    hg_vols = list(array.get_connections().items)
    for hg_vol in hg_vols:
        if getattr(hg_vol.host_group, "name", None) in hgroups_info:
            name = hg_vol.host_group.name
            vol_entry = {
                "name": hg_vol.volume.name,
                "lun": getattr(hg_vol, "lun", None),
                "nsid": getattr(hg_vol, "nsid", None),
            }
            vols_list = hgroups_info[name]["vols"]
            if vol_entry not in vols_list:
                vols_list.append(vol_entry)
    hg_hosts = list(array.get_host_groups_hosts().items)
    for hg_host in hg_hosts:
        if hg_host.group.name in hgroups_info:
            hgroups_info[hg_host.group.name]["hosts"].append(hg_host.member.name)
    hg_pgs = list(array.get_host_groups_protection_groups().items)
    for hg_pg in hg_pgs:
        if hg_pg.group.name in hgroups_info:
            hgroups_info[hg_pg.group.name]["pgs"].append(hg_pg.member.name)
    return hgroups_info


def generate_interfaces_dict(array):
    int_info = {}
    ports = list(array.get_ports().items)
    for port in ports:
        int_name = port.name
        int_info[int_name] = {
            "wwn": getattr(port, "wwn", None),
            "iqn": getattr(port, "iqn", None),
            "nqn": getattr(port, "nqn", None),
            "portal": getattr(port, "portal", None),
        }
    return int_info


def generate_vm_dict(array):
    vm_info = {}
    virt_machines = list(array.get_virtual_machines(vm_type="vvol").items)
    for machine in virt_machines:
        name = machine.name
        vm_info[name] = {
            "vm_type": machine.vm_type,
            "vm_id": machine.vm_id,
            "destroyed": machine.destroyed,
            "created": machine.created,
            "time_remaining": getattr(machine, "time_remaining", None),
            "latest_snapshot_name": getattr(machine.recover_context, "name", None),
            "latest_snapshot_id": getattr(machine.recover_context, "id", None),
        }
    return vm_info


def generate_alerts_dict(array):
    alerts_info = {}
    alerts = list(array.get_alerts().items)
    for alert in alerts:
        name = alert.name
        try:
            notified_time = alert.notified / 1000
            notified_datetime = time.strftime(
                "%Y-%m-%d %H:%M:%S", time.localtime(notified_time)
            )
        except AttributeError:
            notified_datetime = ""
        try:
            closed_time = alert.closed / 1000
            closed_datetime = time.strftime(
                "%Y-%m-%d %H:%M:%S", time.localtime(closed_time)
            )
        except AttributeError:
            closed_datetime = ""
        try:
            updated_time = alert.updated / 1000
            updated_datetime = time.strftime(
                "%Y-%m-%d %H:%M:%S", time.localtime(updated_time)
            )
        except AttributeError:
            updated_datetime = ""
        try:
            created_time = alert.created / 1000
            created_datetime = time.strftime(
                "%Y-%m-%d %H:%M:%S", time.localtime(created_time)
            )
        except AttributeError:
            created_datetime = ""
        alerts_info[name] = {
            "flagged": getattr(alert, "flagged", None),
            "category": getattr(alert, "category", None),
            "code": getattr(alert, "code", None),
            "issue": getattr(alert, "issue", None),
            "kb_url": getattr(alert, "knowledge_base_url", None),
            "summary": getattr(alert, "summary", None),
            "id": getattr(alert, "id", None),
            "state": getattr(alert, "state", None),
            "severity": getattr(alert, "severity", None),
            "component_name": getattr(alert, "component_name", None),
            "component_type": getattr(alert, "component_type", None),
            "created": created_datetime,
            "closed": closed_datetime,
            "notified": notified_datetime,
            "updated": updated_datetime,
            "actual": getattr(alert, "actual", ""),
            "expected": getattr(alert, "expected", ""),
        }
    return alerts_info


def generate_vmsnap_dict(array):
    vmsnap_info = {}
    virt_snaps = list(array.get_virtual_machine_snapshots(vm_type="vvol").items)
    for virt_snap in virt_snaps:
        name = virt_snap.name
        vmsnap_info[name] = {
            "vm_type": virt_snap.vm_type,
            "vm_id": virt_snap.vm_id,
            "destroyed": virt_snap.destroyed,
            "created": virt_snap.created,
            "time_remaining": getattr(virt_snap, "time_remaining", None),
            "latest_pgsnapshot_name": getattr(virt_snap.recover_context, "name", None),
            "latest_pgsnapshot_id": getattr(virt_snap.recover_context, "id", None),
        }
    return vmsnap_info


def generate_subs_dict(array):
    subs_info = {}
    subs = list(array.get_subscription_assets().items)
    for sub in subs:
        subs_info[sub.name] = {
            "subscription_id": sub.subscription.id,
        }
    return subs_info


def generate_fleet_dict(array):
    fleet_info = {}
    res = array.get_fleets()
    if res.status_code != 200:
        return fleet_info
    fleet = list(res.items)
    if fleet:
        fleet_name = fleet[0].name
        fleet_info[fleet_name] = {
            "members": {},
        }
        members = list(array.get_fleets_members().items)
        for member in members:
            name = member.member.name
            fleet_info[fleet_name]["members"][name] = {
                "status": member.status,
                "status_details": member.status_details,
                "is_local": getattr(member.member, "is_local", None),
                "role": (
                    "fleet_coordinator" if hasattr(member, "coordinator_of") else None
                ),
            }
    return fleet_info


def generate_tgroups_dict(array):
    tgroups_info = {}
    tgroups = _items(array.get_topology_groups())
    for tgroup in tgroups:
        tgroups_info[tgroup.name] = {
            "id": getattr(tgroup, "id", None),
            "context": getattr(getattr(tgroup, "context", None), "name", None),
            "parent_topology_group": getattr(
                getattr(tgroup, "parent_topology_group", None), "name", None
            ),
            "arrays": [],
            "tgroups": [],
        }

    if not tgroups_info:
        return tgroups_info

    members = _items(array.get_topology_groups_members())
    for member in members:
        group_name = member.topology_group.name
        member_ref = member.member
        member_name = member_ref.name
        member_type = member_ref.resource_type
        if group_name not in tgroups_info or not member_name:
            continue
        member_info = {
            "name": member_name,
            "status": member.status,
            "status_details": member.status_details,
        }
        if member_type == "remote-arrays":
            tgroups_info[group_name]["arrays"].append(member_info)
        elif member_type == "topology-groups":
            tgroups_info[group_name]["tgroups"].append(member_info)
    return tgroups_info


def generate_servers_dict(module, array):
    servers_info = {}
    res = array.get_servers()
    if res.status_code != 200:
        return servers_info
    servers = list(res.items)
    if not servers:
        module.warn("No servers are configured on this array")
        return servers_info
    iface_servers = {}
    if servers:
        # Build a map of server name → list of interface names attached to it
        iface_res = array.get_network_interfaces()
        if iface_res.status_code == 200:
            for iface in list(iface_res.items):
                for ref in getattr(iface, "attached_servers", None) or []:
                    server_name = getattr(ref, "name", None)
                    if server_name:
                        iface_servers.setdefault(server_name, []).append(iface.name)
    for server in servers:
        name = server.name
        dns_refs = getattr(server, "dns", None) or []
        ds_refs = getattr(server, "directory_services", None) or []
        lds_ref = getattr(server, "local_directory_service", None)
        servers_info[name] = {
            "dns": getattr(next(iter(dns_refs), None), "name", None),
            "directory_service": getattr(next(iter(ds_refs), None), "name", None),
            "local_directory_service": getattr(lds_ref, "name", None),
            "network_interfaces": sorted(iface_servers.get(name, [])),
        }
    return servers_info


def generate_preset_dict(array):

    def to_plain(value):
        """Recursively convert SDK objects into JSON-safe primitives."""
        if value is None or isinstance(value, (str, int, float, bool)):
            return value
        if isinstance(value, list):
            return [to_plain(v) for v in value]
        if isinstance(value, dict):
            return {k: to_plain(v) for k, v in value.items()}
        if hasattr(value, "__dict__"):
            return {
                k: to_plain(v) for k, v in vars(value).items() if not k.startswith("_")
            }
        return str(value)

    def collate_by_name(items):
        """
        Given a list of dicts/SDK models with a 'name' attribute/key,
        returns a dict keyed by name.
        """
        result = {}
        for item in items or []:
            plain_item = to_plain(item)
            name = plain_item.get("name")
            if name:
                result[name] = plain_item
        return result

    preset_info = {}
    res = array.get_presets_workload()
    if res.status_code != 200:
        return preset_info

    for preset in list(res.items):
        preset_name = getattr(preset, "name", None)
        if not preset_name:
            continue

        # Flatten parameters, collated by name
        parameters_collated = {}
        for param in getattr(preset, "parameters", []):
            param_type = getattr(param, "type", None)
            metadata = getattr(param, "metadata", None)
            constraints_obj = getattr(param, "constraints", None)

            # Get the actual constraint dict for this type
            constraint_dict = {}
            if constraints_obj and param_type:
                raw_constraints = getattr(constraints_obj, param_type, None)
                constraint_dict = to_plain(raw_constraints)

            param_entry = {
                "type": param_type,
                "name": getattr(param, "name", None),
                "description": getattr(metadata, "description", None),
                "display_name": getattr(metadata, "display_name", None),
                "subtype": getattr(metadata, "subtype", None),
                "constraints": constraint_dict,
            }

            if param_entry["name"]:
                parameters_collated[param_entry["name"]] = param_entry

        preset_dict = {
            "description": getattr(preset, "description", None),
            "workload_type": getattr(preset, "workload_type", None),
            "revision": getattr(preset, "revision", None),
            "context": to_plain(getattr(preset, "context", None)),
            "parameters": parameters_collated,  # collated by name
            # Collate other sublists by 'name'
            "volume_configurations": collate_by_name(
                getattr(preset, "volume_configurations", [])
            ),
            "placement_configurations": collate_by_name(
                getattr(preset, "placement_configurations", [])
            ),
            "qos_configurations": collate_by_name(
                getattr(preset, "qos_configurations", [])
            ),
            "snapshot_configurations": collate_by_name(
                getattr(preset, "snapshot_configurations", [])
            ),
            "periodic_replication_configurations": collate_by_name(
                getattr(preset, "periodic_replication_configurations", [])
            ),
            # workload_tags remain as list
            "workload_tags": to_plain(getattr(preset, "workload_tags", [])),
        }

        preset_info[preset_name] = preset_dict

    return preset_info


def generate_workload_dict(array):
    workload_info = {}
    res = array.get_workloads()
    if res.status_code != 200:
        return workload_info
    workloads = list(res.items)
    if workloads:
        for workload in workloads:
            created = getattr(workload, "created", None)
            workload_info[workload.name] = {
                "description": getattr(workload, "description", None),
                "context": getattr(getattr(workload, "context", None), "name", None),
                "destroyed": getattr(workload, "destroyed", False),
                "preset": getattr(getattr(workload, "preset", None), "name", None),
                "status": getattr(workload, "status", None),
                "status_details": getattr(workload, "status_details", []),
                "created": (
                    time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime(created / 1000))
                    if created
                    else None
                ),
                "time_remaining": getattr(workload, "time_remaining", None),
            }
    return workload_info


def generate_realms_dict(array, performance):
    realms_info = {}
    api_version = array.get_rest_version()
    realms = list(array.get_realms().items)
    for realm in realms:
        name = realm.name
        realms_info[name] = {
            "created": time.strftime(
                "%Y-%m-%d %H:%M:%S", time.localtime(realm.created / 1000)
            ),
            "destroyed": realm.destroyed,
            "quota_limit": realm.quota_limit,
            "data_reduction": getattr(realm.space, "data_reduction", None),
            "footprint": getattr(realm.space, "footprint", None),
            "shared": getattr(realm.space, "shared", None),
            "snapshots": getattr(realm.space, "snapshots", None),
            "thin_provisioning": getattr(realm.space, "thin_provisioning", None),
            "total_provisioned": getattr(realm.space, "total_provisioned", None),
            "total_reduction": getattr(realm.space, "total_reduction", None),
            "total_used": getattr(realm.space, "total_used", None),
            "unique": getattr(realm.space, "unique", None),
            "used_provisioned": getattr(realm.space, "used_provisioned", None),
            "virtual": getattr(realm.space, "virtual", None),
            "performance": [],
            "qos": [],
            "tags": [],
        }
        realms_info[name]["qos"] = {
            "iops_limit": getattr(realm.qos, "iops_limit", None),
            "bandwidth_limit": getattr(realm.qos, "bandwidth_limit", None),
        }
        if LooseVersion(FLOOR_API_VERSION) <= LooseVersion(api_version):
            realms_info[name]["qos"]["iops_floor"] = getattr(
                realm.qos, "iops_floor", None
            )
            realms_info[name]["qos"]["bandwidth_floor"] = getattr(
                realm.qos, "bandwidth_floor", None
            )
        if realms_info[name]["destroyed"]:
            realms_info[name]["time_remaining"] = realm.time_remaining
    if LooseVersion(REALM_TAGS_API_VERSION) <= LooseVersion(array.get_rest_version()):
        realms_tags = list(array.get_realms_tags(resource_destroyed=False).items)
        for tag in realms_tags:
            _add_tag(realms_info, tag)
    if performance:
        r_perfs = list(array.get_realms_performance().items)
        for perf in r_perfs:
            if perf.name not in realms_info:
                continue
            realms_info[perf.name]["performance"] = {
                "bytes_per_mirrored_write": getattr(
                    perf, "bytes_per_mirrored_write", None
                ),
                "bytes_per_op": getattr(perf, "bytes_per_op", None),
                "bytes_per_read": getattr(perf, "bytes_per_read", None),
                "bytes_per_write": getattr(perf, "bytes_per_write", None),
                "mirrored_write_bytes_per_sec": getattr(
                    perf, "mirrored_write_bytes_per_sec", None
                ),
                "mirrored_writes_per_sec": getattr(
                    perf, "mirrored_writes_per_sec", None
                ),
                "others_per_sec": getattr(perf, "others_per_sec", None),
                "qos_rate_limit_usec_per_mirrored_write_op": getattr(
                    perf, "qos_rate_limit_usec_per_mirrored_write_op", None
                ),
                "qos_rate_limit_usec_per_read_op": getattr(
                    perf, "qos_rate_limit_usec_per_read_op", None
                ),
                "qos_rate_limit_usec_per_write_op": getattr(
                    perf, "qos_rate_limit_usec_per_write_op", None
                ),
                "queue_usec_per_mirrored_write_op": getattr(
                    perf, "queue_usec_per_mirrored_write_op", None
                ),
                "queue_usec_per_read_op": getattr(perf, "queue_usec_per_read_op", None),
                "queue_usec_per_write_op": getattr(
                    perf, "queue_usec_per_write_op", None
                ),
                "read_bytes_per_sec": getattr(perf, "read_bytes_per_sec", None),
                "reads_per_sec": getattr(perf, "reads_per_sec", None),
                "san_usec_per_mirrored_write_op": getattr(
                    perf, "san_usec_per_mirrored_write_op", None
                ),
                "san_usec_per_read_op": getattr(perf, "san_usec_per_read_op", None),
                "san_usec_per_write_op": getattr(perf, "san_usec_per_write_op", None),
                "service_usec_per_mirrored_write_op": getattr(
                    perf, "service_usec_per_mirrored_write_op", None
                ),
                "service_usec_per_read_op": getattr(
                    perf, "service_usec_per_read_op", None
                ),
                "service_usec_per_write_op": getattr(
                    perf, "service_usec_per_write_op", None
                ),
                "usec_per_mirrored_write_op": getattr(
                    perf, "usec_per_mirrored_write_op", None
                ),
                "usec_per_other_op": getattr(perf, "usec_per_other_op", None),
                "usec_per_read_op": getattr(perf, "usec_per_read_op", None),
                "usec_per_write_op": getattr(perf, "usec_per_write_op", None),
                "write_bytes_per_sec": getattr(perf, "write_bytes_per_sec", None),
                "writes_per_sec": getattr(perf, "writes_per_sec", None),
            }
    return realms_info


def _software_patch_dict(patch):
    """The fields of a software patch, from the catalogue or the array's list"""
    return {
        "description": getattr(patch, "description", None),
        "details": getattr(patch, "details", None),
        "status": getattr(patch, "status", None),
        "progress": getattr(patch, "progress", None),
        "alert_code": getattr(patch, "alert_code", None),
        "ha_reduction_required": getattr(patch, "ha_reduction_required", None),
    }


def generate_software_dict(array, api_version):
    """Software catalogue, packages, bundles, checks, patches and upgrades

    The endpoints arrived in different releases, so each group is guarded on
    its own. Every version and package is named after the software, and
    checks, installations and steps repeat their names, so versions are keyed
    on the version and the rest on id. Times are reported as the array
    returns them.
    """
    software_info = {
        "versions": {},
        "packages": {},
        "bundles": {},
        "checks": {},
        "patches": {},
        "installations": {},
        "installation_steps": {},
    }
    if LooseVersion(SOFTWARE_CHECK_API_VERSION) <= LooseVersion(api_version):
        res = array.get_software_versions()
        if res.status_code == 200:
            for version in list(res.items):
                software_info["versions"][version.version] = {
                    "name": getattr(version, "name", None),
                    "version": getattr(version, "version", None),
                    "release_family": getattr(version, "release_family", None),
                    "details": getattr(version, "details", None),
                    "upgrade_hops": list(getattr(version, "upgrade_hops", None) or []),
                }
        res = array.get_software_check()
        if res.status_code == 200:
            for task in list(res.items):
                software_info["checks"][task.id] = {
                    "name": getattr(task, "name", None),
                    "status": getattr(task, "status", None),
                    "software_name": getattr(task, "software_name", None),
                    "software_version": getattr(task, "software_version", None),
                    "software_upgrade_hops": list(
                        getattr(task, "software_upgrade_hops", None) or []
                    ),
                    "start_time": getattr(task, "start_time", None),
                    "end_time": getattr(task, "end_time", None),
                    "details": getattr(task, "details", None),
                    "checks": [
                        {
                            "name": getattr(check, "name", None),
                            "status": getattr(check, "status", None),
                            "details": getattr(check, "details", None),
                        }
                        for check in (getattr(task, "checks", None) or [])
                    ],
                }
    if LooseVersion(SOFTWARE_BUNDLE_API_VERSION) <= LooseVersion(api_version):
        res = array.get_software_bundle()
        if res.status_code == 200:
            for bundle in list(res.items):
                software_info["bundles"][bundle.id] = {
                    "source": getattr(bundle, "source", None),
                    "status": getattr(bundle, "status", None),
                    "software_name": getattr(bundle, "software_name", None),
                    "software_version": getattr(bundle, "software_version", None),
                    "download_progress": getattr(bundle, "download_progress", None),
                    "bytes_downloaded": getattr(bundle, "bytes_downloaded", None),
                    "bytes_total": getattr(bundle, "bytes_total", None),
                    "created": getattr(bundle, "created", None),
                    "details": getattr(bundle, "details", None),
                }
    if LooseVersion(SOFTWARE_PATCHES_API_VERSION) <= LooseVersion(api_version):
        res = array.get_software_patches_catalog()
        if res.status_code == 200:
            for patch in list(res.items):
                software_info["patches"][patch.name] = _software_patch_dict(patch)
        # the catalogue describes a patch; its status and progress on this
        # array are only in the array's own list
        res = array.get_software_patches()
        if res.status_code == 200:
            for patch in list(res.items):
                known = software_info["patches"].setdefault(patch.name, {})
                for field, value in _software_patch_dict(patch).items():
                    if value is not None or field not in known:
                        known[field] = value
    if LooseVersion(SOFTWARE_API_VERSION) <= LooseVersion(api_version):
        res = array.get_software()
        if res.status_code == 200:
            for package in list(res.items):
                # the array keeps cancelled downloads, so a version can repeat
                software_info["packages"][package.id] = {
                    "name": getattr(package, "name", None),
                    "version": getattr(package, "version", None),
                    "status": getattr(package, "status", None),
                    "progress": getattr(package, "progress", None),
                    "details": getattr(package, "details", None),
                    "payload_id": getattr(package, "payload_id", None),
                    "upgrade_hops": list(getattr(package, "upgrade_hops", None) or []),
                    "upgrade_plan": [
                        {
                            "step_name": getattr(step, "step_name", None),
                            "hop_version": getattr(step, "hop_version", None),
                            "description": getattr(step, "description", None),
                        }
                        for step in (getattr(package, "upgrade_plan", None) or [])
                    ],
                }
        res = array.get_software_installations()
        if res.status_code == 200:
            for installation in list(res.items):
                software_info["installations"][installation.id] = {
                    "name": getattr(installation, "name", None),
                    "status": getattr(installation, "status", None),
                    "mode": getattr(installation, "mode", None),
                    "software": getattr(
                        getattr(installation, "software", None), "id", None
                    ),
                    "current_step_id": getattr(installation, "current_step_id", None),
                    "start_time": getattr(installation, "start_time", None),
                    "end_time": getattr(installation, "end_time", None),
                    "details": getattr(installation, "details", None),
                    "override_checks": [
                        {
                            "name": getattr(check, "name", None),
                            "args": getattr(check, "args", None),
                            "persistent": getattr(check, "persistent", None),
                        }
                        for check in (
                            getattr(installation, "override_checks", None) or []
                        )
                    ],
                    "upgrade_parameters": [
                        {
                            "name": getattr(parameter, "name", None),
                            "value": getattr(parameter, "value", None),
                        }
                        for parameter in (
                            getattr(installation, "upgrade_parameters", None) or []
                        )
                    ],
                }
        res = array.get_software_installation_steps()
        if res.status_code == 200:
            for step in list(res.items):
                installation = getattr(step, "installation", None)
                software_info["installation_steps"][step.id] = {
                    "name": getattr(step, "name", None),
                    "description": getattr(step, "description", None),
                    "details": getattr(step, "details", None),
                    "status": getattr(step, "status", None),
                    "hop_version": getattr(step, "hop_version", None),
                    "installation": getattr(installation, "name", None),
                    "installation_id": getattr(installation, "id", None),
                    "start_time": getattr(step, "start_time", None),
                    "end_time": getattr(step, "end_time", None),
                    "checks": [
                        {
                            "name": getattr(check, "name", None),
                            "status": getattr(check, "status", None),
                            "overridable": getattr(check, "overridable", None),
                            "details": getattr(check, "details", None),
                        }
                        for check in (getattr(step, "checks", None) or [])
                    ],
                }
    return software_info


def generate_support_dict(array, api_version):
    """Return support diagnostics and a summary of the system manifest

    The manifest comes back as a single JSON document of tens of kilobytes -
    42KB on the array this was written against. Reporting it whole would weigh
    down every gather that asks for everything, so the useful header fields are
    pulled out and the bulk left behind.
    """
    support_info = {"diagnostics": {}, "manifest": {}}
    if LooseVersion(SUPPORT_DIAGS_API_VERSION) <= LooseVersion(api_version):
        res = array.get_support_diagnostics_details()
        if res.status_code == 200:
            for diag in list(res.items):
                support_info["diagnostics"][getattr(diag, "test_name", "unknown")] = {
                    "test_type": getattr(diag, "test_type", None),
                    "severity": getattr(diag, "severity", None),
                    "result_details": getattr(diag, "result_details", None),
                }
    if LooseVersion(SUPPORT_MANIFEST_API_VERSION) <= LooseVersion(api_version):
        res = array.get_support_system_manifest()
        if res.status_code == 200:
            item = next(iter(list(res.items)), None)
            raw = getattr(item, "system_manifest", None) if item else None
            manifest = {}
            if isinstance(raw, str):
                try:
                    manifest = json.loads(raw)
                except ValueError:
                    manifest = {}
            elif isinstance(raw, dict):
                manifest = raw
            for field in (
                "manifest_version",
                "manifest_source",
                "product_family",
                "purity_version",
                "array_name",
                "appliance_id",
                "domain",
                "time_zone",
                "timestamp",
            ):
                support_info["manifest"][field] = manifest.get(field)
            support_info["manifest"]["licensed_features"] = manifest.get(
                "licensed_features"
            )
            # the component inventory is the bulk of the document - report how
            # much there is rather than all of it
            components = manifest.get("components")
            if isinstance(components, (list, dict)):
                support_info["manifest"]["component_count"] = len(components)
            support_info["manifest"]["raw_length"] = len(raw) if raw else 0
    return support_info


def _plain(value):
    """Reduce an SDK model to primitives

    An SDK model cannot be serialised into a module result - exit_json rejects
    it as a value of unknown type - and the replication endpoints nest them
    several fields deep: a replica link's lag is an object of its own, and each
    of a pod's replication rates is an object carrying to, from and total. So
    anything that is not already a primitive is walked and turned into plain
    dicts, lists and numbers. A reference is reduced to its name, which is what
    the rest of this module reports for one.
    """
    if value is None or isinstance(value, (bool, int, float, str)):
        return value
    if isinstance(value, (list, tuple)):
        return [_plain(item) for item in value]
    if isinstance(value, dict):
        return {key: _plain(item) for key, item in value.items()}
    fields = getattr(type(value), "__fields__", None)
    if not fields:
        return str(value)
    if set(fields) == {"id", "name"} or set(fields) == {"name"}:
        return getattr(value, "name", None)
    out = {}
    for field in fields:
        try:
            out[field] = _plain(getattr(value, field))
        except AttributeError:
            # the model raises for anything the array returned as null
            out[field] = None
    return out


def _directory_key(reference):
    """The directory a quota or identity row belongs to

    The reference names a directory as "<filesystem>:<directory>", which is how
    the filesystems dict is nested, so both halves are handed back.
    """
    name = getattr(reference, "name", None)
    if not name or ":" not in name:
        return None, None
    filesystem, directory = name.split(":", 1)
    return filesystem, directory


def add_directory_quotas(array, files_info, api_version):
    """Add quota and identity detail to the directories already reported

    Nothing here is reachable from the directory itself - each is a separate
    listing keyed by a directory reference - so the rows are matched back onto
    the filesystems dict rather than fetched per directory.
    """

    def slot(reference, key):
        filesystem, directory = _directory_key(reference)
        if not filesystem:
            return None
        entry = files_info.get(filesystem, {}).get("directories", {}).get(directory)
        if entry is None:
            return None
        return entry.setdefault(key, [])

    if LooseVersion(DIR_QUOTA_API_VERSION) > LooseVersion(api_version):
        return

    res = array.get_directory_quotas()
    if res.status_code == 200:
        for quota in list(res.items):
            target = slot(getattr(quota, "directory", None), "quotas")
            if target is None:
                continue
            target.append(
                {
                    "path": getattr(quota, "path", None),
                    "quota_limit": getattr(quota, "quota_limit", None),
                    "usage": getattr(quota, "usage", None),
                    "percentage_used": getattr(quota, "percentage_used", None),
                    "enabled": getattr(quota, "enabled", None),
                    "enforced": getattr(quota, "enforced", None),
                    "rule_name": getattr(quota, "rule_name", None),
                    "policy": getattr(getattr(quota, "policy", None), "name", None),
                }
            )
    if LooseVersion(DIR_IDENTITY_API_VERSION) > LooseVersion(api_version):
        return
    for getter, key, subject in (
        (array.get_directory_user_quotas, "user_quotas", "user"),
        (array.get_directory_group_quotas, "group_quotas", "group"),
    ):
        res = getter()
        if res.status_code != 200:
            continue
        for quota in list(res.items):
            target = slot(getattr(quota, "directory", None), key)
            if target is None:
                continue
            target.append(
                {
                    subject: getattr(getattr(quota, subject, None), "name", None),
                    "quota": getattr(quota, "quota", None),
                    "usage": getattr(quota, "usage", None),
                }
            )
    for getter, key in (
        (array.get_directories_users, "users"),
        (array.get_directories_groups, "groups"),
    ):
        res = getter()
        if res.status_code != 200:
            continue
        for row in list(res.items):
            target = slot(getattr(row, "directory", None), key)
            if target is None:
                continue
            target.append(getattr(row, "name", None))


def generate_replication_perf_dict(array, api_version):
    """Return replication throughput and lag

    purefa_info reports what is replicating but not how fast, or how far
    behind. None of it is on the objects themselves - each is its own listing.
    """
    perf = {
        "pod_replica_links": {},
        "pods": {},
        "protection_groups": {},
        "snapshot_transfers": {},
    }
    if LooseVersion(REPL_LAG_API_VERSION) <= LooseVersion(api_version):
        res = array.get_pod_replica_links_lag()
        if res.status_code == 200:
            for link in list(res.items):
                perf["pod_replica_links"][link.id] = {
                    "local_pod": getattr(
                        _plain(getattr(link, "local_pod", None)), "name", None
                    ),
                    "remote_pod": getattr(
                        _plain(getattr(link, "remote_pod", None)), "name", None
                    ),
                    "direction": _plain(getattr(link, "direction", None)),
                    "status": _plain(getattr(link, "status", None)),
                    "lag": _plain(getattr(link, "lag", None)),
                    "recovery_point": _plain(getattr(link, "recovery_point", None)),
                }
        res = array.get_pod_replica_links_performance_replication()
        if res.status_code == 200:
            for link in list(res.items):
                entry = perf["pod_replica_links"].setdefault(link.id, {})
                entry["bytes_per_sec_from_remote"] = getattr(
                    link, "bytes_per_sec_from_remote", None
                )
                entry["bytes_per_sec_to_remote"] = getattr(
                    link, "bytes_per_sec_to_remote", None
                )
                entry["bytes_per_sec_total"] = getattr(
                    link, "bytes_per_sec_total", None
                )
        res = array.get_pods_performance_replication()
        if res.status_code == 200:
            for row in list(res.items):
                pod = _plain(getattr(row, "pod", None))
                if not pod:
                    continue
                # each of these is an object carrying to, from and total
                perf["pods"][pod] = {
                    field: _plain(getattr(row, field, None))
                    for field in (
                        "total_bytes_per_sec",
                        "continuous_bytes_per_sec",
                        "periodic_bytes_per_sec",
                        "resync_bytes_per_sec",
                        "sync_bytes_per_sec",
                    )
                }
    if LooseVersion(PGROUP_REPL_PERF_API_VERSION) <= LooseVersion(api_version):
        res = array.get_protection_groups_performance_replication()
        if res.status_code == 200:
            for row in list(res.items):
                if _plain(getattr(row, "name", None)):
                    perf["protection_groups"][row.name] = {
                        "bytes_per_sec": _plain(getattr(row, "bytes_per_sec", None)),
                    }
        res = array.get_remote_protection_group_snapshots_transfer()
        if res.status_code == 200:
            for snap in list(res.items):
                if _plain(getattr(snap, "name", None)):
                    perf["snapshot_transfers"][snap.name] = {
                        "remote": True,
                        "progress": _plain(getattr(snap, "progress", None)),
                        "data_transferred": _plain(
                            getattr(snap, "data_transferred", None)
                        ),
                        "completed": _plain(getattr(snap, "completed", None)),
                    }
    if LooseVersion(SNAP_TRANSFER_API_VERSION) <= LooseVersion(api_version):
        res = array.get_volume_snapshots_transfer()
        if res.status_code == 200:
            for snap in list(res.items):
                if _plain(getattr(snap, "name", None)):
                    perf["snapshot_transfers"][snap.name] = {
                        "remote": False,
                        "progress": _plain(getattr(snap, "progress", None)),
                        "data_transferred": _plain(
                            getattr(snap, "data_transferred", None)
                        ),
                        "physical_bytes_written": getattr(
                            snap, "physical_bytes_written", None
                        ),
                        "completed": _plain(getattr(snap, "completed", None)),
                        "started": _plain(getattr(snap, "started", None)),
                    }
    return perf


def main():
    argument_spec = purefa_argument_spec()
    argument_spec.update(
        dict(gather_subset=dict(default="minimum", type="list", elements="str"))
    )

    module = AnsibleModule(argument_spec, supports_check_mode=True)
    array = get_array(module)
    api_version = array.get_rest_version()
    subset = [test.lower() for test in module.params["gather_subset"]]
    valid_subsets = (
        "all",
        "minimum",
        "config",
        "performance",
        "capacity",
        "network",
        "subnet",
        "interfaces",
        "hgroups",
        "pgroups",
        "hosts",
        "admins",
        "volumes",
        "snapshots",
        "pods",
        "replication",
        "vgroups",
        "offload",
        "apps",
        "arrays",
        "certs",
        "kmip",
        "clients",
        "policies",
        "dir_snaps",
        "filesystems",
        "alerts",
        "virtual_machines",
        "subscriptions",
        "realms",
        "fleet",
        "presets",
        "workloads",
        "tgroups",
        "servers",
        "software",
        "support",
    )
    subset_test = (test in valid_subsets for test in subset)
    if not all(subset_test):
        module.fail_json(
            msg="value must gather_subset must be one or more of: %s, got: %s"
            % (",".join(valid_subsets), ",".join(subset))
        )

    info = {}
    left_out = []
    reduced = []
    restricted = []

    def is_restricted():
        """Whether the array refuses this identity array-level reads, asked once"""
        if not restricted:
            status = getattr(array.get_hardware(limit=1), "status_code", None)
            restricted.append(isinstance(status, int) and status != 200)
        return restricted[0]

    def gather(key, function, *args):
        """Run one generator; a read the array refuses leaves its key out

        The SDK answers a refused read with an ErrorResponse, which has no
        items, and a realm-scoped identity is also shown records with fields
        missing. Any other AttributeError is a defect and is raised.
        """
        try:
            info[key] = function(*args)
        except AttributeError as exc:
            if "ErrorResponse" not in str(exc) and not is_restricted():
                raise
            left_out.append(key)
            return False
        return True

    performance = False
    if "minimum" in subset or "all" in subset or "apps" in subset:
        if not gather("default", generate_default_dict, array):
            left_out.remove("default")
            reduced.append("default")
            info["default"] = generate_restricted_default_dict(array)
    if "performance" in subset or "all" in subset:
        performance = True
        gather("performance", generate_perf_dict, array)
    if "config" in subset or "all" in subset:
        gather("config", generate_config_dict, module, array)
    if "capacity" in subset or "all" in subset:
        gather("capacity", generate_capacity_dict, array)
    if "network" in subset or "all" in subset:
        gather("network", generate_network_dict, array, performance)
    if "subnet" in subset or "all" in subset:
        gather("subnet", generate_subnet_dict, array)
    if "interfaces" in subset or "all" in subset:
        gather("interfaces", generate_interfaces_dict, array)
    if "hosts" in subset or "all" in subset:
        gather("hosts", generate_host_dict, array, performance)
    if "volumes" in subset or "all" in subset:
        gather("volumes", generate_vol_dict, array, performance)
        gather("deleted_volumes", generate_del_vol_dict, array)
    if "snapshots" in subset or "all" in subset:
        gather("snapshots", generate_snap_dict, array)
        gather("deleted_snapshots", generate_del_snap_dict, array)
    if "hgroups" in subset or "all" in subset:
        gather("hgroups", generate_hgroups_dict, array, performance)
    if "pgroups" in subset or "all" in subset:
        gather("pgroups", generate_pgroups_dict, array)
        gather("deleted_pgroups", generate_del_pgroups_dict, array)
    if "pods" in subset or "all" in subset or "replication" in subset:
        gather("replica_links", generate_rl_dict, array)
        gather("pods", generate_pods_dict, array, performance)
        gather("deleted_pods", generate_del_pods_dict, array)
    if "admins" in subset or "all" in subset:
        gather("admins", generate_admin_dict, array)
    if "vgroups" in subset or "all" in subset:
        gather("vgroups", generate_vgroups_dict, array, performance)
        gather("deleted_vgroups", generate_del_vgroups_dict, array)
    if "offload" in subset or "all" in subset:
        gather("azure_offload", generate_azure_offload_dict, array)
        gather("nfs_offload", generate_nfs_offload_dict, array)
        gather("s3_offload", generate_s3_offload_dict, array)
    if "apps" in subset or "all" in subset:
        if "CBS" not in str(info["default"].get("array_model")):
            gather("apps", generate_apps_dict, array)
        else:
            info["apps"] = {}
        # The default section was read above only to tell CBS from a real
        # array; keep it when the caller actually asked for it
        if "minimum" not in subset and "all" not in subset:
            del info["default"]
            reduced[:] = []
    if "arrays" in subset or "all" in subset:
        gather("arrays", generate_conn_array_dict, array)
    if "certs" in subset or "all" in subset:
        gather("certs", generate_certs_dict, array)
    if "kmip" in subset or "all" in subset:
        gather("kmip", generate_kmip_dict, array)
    if "offload" in subset or "all" in subset:
        gather("google_offload", generate_google_offload_dict, array)
    if "filesystems" in subset or "all" in subset:
        if gather("filesystems", generate_filesystems_dict, array, performance):
            add_directory_quotas(array, info["filesystems"], api_version)
    if "policies" in subset or "all" in subset:
        user_map = bool(LooseVersion(NFS_USER_MAP_VERSION) <= LooseVersion(api_version))
        quota = bool(LooseVersion(DIR_QUOTA_API_VERSION) <= LooseVersion(api_version))
        autodir = bool(LooseVersion(AUTODIR_API_VERSION) <= LooseVersion(api_version))
        gather("policies", generate_policies_dict, array, quota, autodir, user_map)
    if "clients" in subset or "all" in subset:
        gather("clients", generate_clients_dict, array)
    if "dir_snaps" in subset or "all" in subset:
        gather("dir_snaps", generate_dir_snaps_dict, array)
    if "snapshots" in subset or "all" in subset:
        gather("pg_snapshots", generate_pgsnaps_dict, array)
    if "alerts" in subset or "all" in subset:
        gather("alerts", generate_alerts_dict, array)
    if LooseVersion(SUBS_API_VERSION) <= LooseVersion(api_version) and (
        "subscriptions" in subset or "all" in subset
    ):
        gather("subscriptions", generate_subs_dict, array)
    if LooseVersion(VM_VERSION) <= LooseVersion(api_version) and (
        "virtual_machines" in subset or "all" in subset
    ):
        gather("virtual_machines", generate_vm_dict, array)
        gather("virtual_machines_snaps", generate_vmsnap_dict, array)
    if LooseVersion(DSROLE_POLICY_API_VERSION) <= LooseVersion(api_version):
        if "realms" in subset or "all" in subset:
            gather("realms", generate_realms_dict, array, performance)
    if LooseVersion(CONTEXT_API_VERSION) <= LooseVersion(api_version) and (
        "fleet" in subset or "all" in subset
    ):
        gather("fleet", generate_fleet_dict, array)
    if LooseVersion(WORKLOAD_API_VERSION) <= LooseVersion(api_version):
        if "presets" in subset or "all" in subset:
            gather("presets", generate_preset_dict, array)
        if "workloads" in subset or "all" in subset:
            gather("workloads", generate_workload_dict, array)
    if LooseVersion(TGROUP_API_VERSION) <= LooseVersion(api_version) and (
        "tgroups" in subset or "all" in subset
    ):
        gather("tgroups", generate_tgroups_dict, array)
    if LooseVersion(SERVER_API_VERSION) <= LooseVersion(api_version) and (
        "servers" in subset or "all" in subset
    ):
        gather("servers", generate_servers_dict, module, array)
    if "replication" in subset or "all" in subset:
        gather(
            "replication_performance",
            generate_replication_perf_dict,
            array,
            api_version,
        )
    if "software" in subset or "all" in subset:
        gather("software", generate_software_dict, array, api_version)
    if "support" in subset or "all" in subset:
        gather("support", generate_support_dict, array, api_version)
    if left_out or reduced:
        module.warn(
            "The array refused reads this identity may not make. "
            "Left out: {0}. Reduced: {1}.".format(
                ", ".join(left_out) or "nothing", ", ".join(reduced) or "nothing"
            )
        )
    module.exit_json(changed=False, purefa_info=info)


if __name__ == "__main__":
    main()
