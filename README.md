[![Release](https://img.shields.io/github/v/tag/Everpure-Ansible/FlashArray-Collection?label=release)](https://github.com/Everpure-Ansible/FlashArray-Collection/releases/latest)
[![License](https://img.shields.io/badge/license-GPL%20v3.0-brightgreen.svg)](https://github.com/Everpure-Ansible/FlashArray-Collection/blob/master/COPYING.GPLv3)
[![CLA assistant](https://cla-assistant.io/readme/badge/Everpure-Ansible/FlashArray-Collection)](https://cla-assistant.io/Everpure-Ansible/FlashArray-Collection)
[![Everpure Ansible CI](https://github.com/Everpure-Ansible/FlashArray-Collection/workflows/Everpure%20Ansible%20CI/badge.svg)](https://github.com/Everpure-Ansible/FlashArray-Collection/actions)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![Tests](https://img.shields.io/badge/tests-passing-brightgreen.svg)](https://github.com/Everpure-Ansible/FlashArray-Collection/actions)

# Everpure FlashArray Collection

## Description

The Everpure FlashArray collection consists of the latest versions of the FlashArray modules and also includes support for Cloud Block Store

## Requirements

- Everpure FlashArray system running Purity 6.1.0 or later
    - some modules require higher versions of Purity
- Some modules require specific Purity versions
- distro
- py-pure-client >= 1.95.0
- python >= 3.9
- netaddr >= 1.2.0
- requests
- pycountry
- pytz
- urllib3

## Installation

As Red Hat Ansible Certified Content, this collection is available from
[Red Hat Ansible Automation Hub](https://console.redhat.com/ansible/automation-hub/repo/published/everpure/flasharray).
Once your Automation Hub credentials are configured in `ansible.cfg`, install it with:

```
ansible-galaxy collection install everpure.flasharray
```

You can also include it in a `requirements.yml` file and install it with `ansible-galaxy collection install -r requirements.yml`, using the format:

```
collections:
  - name: everpure.flasharray
```

Note that the collection is not upgraded automatically when you upgrade the Ansible Automation Platform.

To upgrade the collection to the latest available version, run the following command:

```
ansible-galaxy collection install everpure.flasharray --upgrade
```

You can also install a specific version of the collection, for example, if you need to downgrade when something is broken in the latest version (please report an issue in this repository). Use the following syntax to install version 1.0.0:

```
ansible-galaxy collection install everpure.flasharray:==1.0.0
```

For configuring Automation Hub as a collection source, see
[Configuring Red Hat automation hub as your primary source](https://docs.redhat.com/en/documentation/red_hat_ansible_automation_platform/2.5/html/getting_started_with_automation_hub/proc-configure-automation-hub-server).

The collection is also published on
[Ansible Galaxy](https://galaxy.ansible.com/ui/repo/published/everpure/flasharray/)
for community users. See
[using Ansible collections](https://docs.ansible.com/ansible/devel/user_guide/collections_using.html)
for more details.

## Use Cases

This collection can be used to perform any task that you would normally perform using the command-line or GUI on a FlashArray. This also includes using the collection in larger playbooks to perform actions with storage-related components, such as:
* Infrastructure Drift Control
* Database Cloning
* Disaster Recovery

## Contributing

There are many ways in which you can participate in the project, for example:

* Submit bugs and feature requests, and help us verify as they are checked in
* Review source code changes
* Review the documentation and make pull requests for anything from typos to new content
* If you are interested in fixing issues and contributing directly to the code base, please see the details below:
    1. Fork this project into your account if you are a first-time contributor.
    2. Create a branch based on the latest `master` branch, commit your changes on this branch.
    3. You may merge the Pull Request in once you have the sign-off of two other developers, or if you do not have permission to do that, you may request the second reviewer to merge it for you.
 
## Support

Only the latest release of this collection is supported.

As Red Hat Ansible Certified Content, this collection is entitled to support through the Ansible Automation Platform (AAP) using the **Create issue** button on the top right corner. This is the Primary Support Route for a Certified Collection.

Community-Only help may be available on the [Ansible Forum](https://forum.ansible.com/) or raise a [GitHub issue](https://github.com/Everpure-Ansible/FlashArray-Collection/issues) in the Collection repo.

## Release Notes

The full changelog is shipped with the collection as `CHANGELOG.rst` and is also available
[in the repository](https://github.com/Everpure-Ansible/FlashArray-Collection/blob/master/CHANGELOG.rst).

Per-release notes can be found on the
[releases page](https://github.com/Everpure-Ansible/FlashArray-Collection/releases).

## Related Information
### Known Issues
* **purefa_info** - Volume tags information is only provided for the ``default`` namespace. Tags created in other namespaces are not visible to the current APIs. This is to be addressed in a future release of Purity//FA. 

### Idempotency

All modules are idempotent with the exception of modules that change or set passwords. Due to security requirements exisitng passwords can be validated against and therefore will always be modified, even if there is no change.

### Available Modules

- purefa_ad - manage FlashArray Active Directoy accounts
- purefa_admin - Configure Everpure FlashArray Global Admin settings
- purefa_alert - manage email alert settings on the FlashArray
- purefa_apiclient - manage FlashArray API clients
- purefa_arrayname - manage the name of the FlashArray
- purefa_audits - get FlashArray audit events
- purefa_banner - manage the CLI and GUI login banner of the FlashArray
- purefa_cbsexpand - manage CBS FlashArray capacity expansion
- purefa_certs - manage FlashArray SSL certificates
- purefa_connect - manage FlashArrays connecting for replication purposes
- purefa_console - manage Console Lock setting for the FlashArray
- purefa_default_protection - manage FlashArray default protections
- purefa_directory - manage FlashArray managed file system directories
- purefa_dirsnap - manage FlashArray managed file system directory snapshots
- purefa_dns - manage the DNS settings of the FlashArray
- purefa_ds - manage the Directory Services of the FlashArray
- purefa_dsrole - manage the Directory Service Roles of the FlashArray
- purefa_dsrole_old - manage the Directory Service Roles of the FlashArray for Purity//FA 6.6.3 and lower
- purefa_endpoint - manage VMware protocol-endpoints on the FlashArray
- purefa_eradication - manage eradication timer for deleted items
- purefa_eula - sign, or resign, FlashArray EULA
- purefa_export - manage FlashArrray managed file system exports
- purefa_file - copy file between managed directories
- purefa_fleet - manage FlashArray Fusion fleets and members
- purefa_fs - manage FlashArray managed file systems
- purefa_hardware - manage component identification LEDs
- purefa_hg - manage hostgroups on the FlashArray
- purefa_host - manage hosts on the FlashArray
- purefa_info - get information regarding the configuration of the Flasharray
- purefa_inventory - get hardware inventory information from a FlashArray
- purefa_kmip - manage FlashArray KMIP server objects
- purefa_lds - manage the Local Directory Services of the FlashArray
- purefa_localgroup - manage local groups on the FlashArray
- purefa_localuser - manage local users on the FlashArray
- purefa_logging - get audit and session logs from a FlashArray
- purefa_maintenance - manage FlashArray maintenance windows
- purefa_messages - list FlashArray alert messages
- purefa_metrics - collect OpenMetrics data from the FlashArray
- purefa_network - manage the physical and virtual network settings on the FlashArray
- purefa_network_access_policy - manage FlashArray network-access policies
- purefa_ntp - manage the NTP settings on the FlashArray
- purefa_nvme - manage the NVMe configuration of the FlashArray
- purefa_offload - manage the offload targets for a FlashArray
- purefa_pg - manage protection groups on the FlashArray
- purefa_pgsched - manage protection group snapshot and replication schedules on the FlashArray
- purefa_pgsnap - manage protection group snapshots (local and remote) on the FlashArray
- purefa_phonehome - manage the phonehome setting for the FlashArray
- purefa_pod - manage ActiveCluster pods in FlashArrays
- purefa_pod_replica - manage ActiveDR pod replica links in FlashArrays
- purefa_policy - manage FlashArray NFS, SMB and snapshot policies
- purefa_policy_management_access - manage FlashArray management-access (RBAC) policies
- purefa_preset - manage Fusion block workload presets in a Fleet
- purefa_proxy - manage the phonehome HTTPS proxy setting for the FlashArray
- purefa_qos_policy - manage FlashArray QoS policies and their managed-directory attachments
- purefa_ra - manage the Remote Assist setting for the FlashArray
- purefa_realm - manage the FlashArray realms
- purefa_saml - manage FlashArray SAML2 service and identity providers
- purefa_server - manage file servers on the FlashArray
- purefa_sessions - get FlashArray sessions log
- purefa_smis - manage SMI-S settings on the FlashArray
- purefa_smtp - manage SMTP settings on the FlashArray
- purefa_snap - manage local snapshots on the FlashArray
- purefa_snmp - manage SNMP Manager settings on the FlashArray
- purefa_snmp_agent - manage SNMP Agent settings on the FlashArray
- purefa_sso - set Single Sign-On from Pure1 Manage state
- purefa_subnet - manage network subnets on the FlashArray
- purefa_syslog - manage the Syslog settings on the FlashArray
- purefa_syslog_settings - manage the global syslog server settings on the FlashArray
- purefa_tags - manage tags on FlashArray resources
- purefa_tgroup - manage topology groups and their memberships on the FlashArray
- purefa_timeout - manage the GUI idle timeout on the FlashArray
- purefa_tls_policy - manage FlashArray TLS policies and their file-server attachments
- purefa_token - manage FlashArray user API tokens
- purefa_user - manage local user accounts on the FlashArray
- purefa_vg - manage volume groups on the FlashArray
- purefa_vlan - manage VLAN interfaces on the FlashArray
- purefa_vnc - manage VNC for installed applications on the FlashArray
- purefa_volume - manage volumes on the FlashArray
- purefa_volume_tags - manage volume tags on the FlashArray
- purefa_workload - manage Fusion workloads in a Fleet
- purefa_zte - perform Zero Touch Erasure (ZTE) factory reset on the FlashArray

## License Information

[BSD-2-Clause](https://directory.fsf.org/wiki?title=License:FreeBSD)

[GPL-3.0-or-later](https://www.gnu.org/licenses/gpl-3.0.en.html)

## Author

This collection was created in 2019 by [Simon Dodsley](https://github.com/sdodsley) for, and on behalf of, the [Everpure Ansible Team](mailto:pure-ansible-team@everpuredata.com)
