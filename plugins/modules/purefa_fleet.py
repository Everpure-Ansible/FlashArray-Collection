#!/usr/bin/python
# -*- coding: utf-8 -*-

# (c) 2024, Simon Dodsley (simon@everpuredata.com)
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
module: purefa_fleet
version_added: '1.33.0'
short_description: Manage Fusion Fleet
description:
- Create/Modify/Delete Fusion fleet and members
author:
- Everpure Ansible Team (@sdodsley) <pure-ansible-team@everpuredata.com>
options:
  name:
    description:
    - Name of the fleet.
    - If not provided local array will be used.
    type: str
  state:
    description:
    - Define whether to add or remove member from a fleet.
    - Create a new fleet if one does not exist.
      This will use the current array as the first member.
    - Fleet deletion can only occiur when the current array
      is the only fleet member.
    default: present
    choices: [ absent, present, create ]
    type: str
  member_url:
    description:
    - Management IP address/FQDN of array to add to fleet.
    type: str
  member_api:
    description:
    - API token for target array
    type: str
  rename:
    description:
    - new name for fleet
    type: str
extends_documentation_fragment:
- everpure.flasharray.everpure.fa
"""

EXAMPLES = r"""
- name: Create a new fleet
  everpure.flasharray.purefa_fleet:
    name: foo
    state: create
    fa_url: 10.10.10.2
    api_token: e31060a7-21fc-e277-6240-25983c6c4592

- name: Add a member to fleet foo
  everpure.flasharray.purefa_fleet:
    name: foo
    member_url: array2
    member_api: c6033033-fe69-2515-a9e8-966bb7fe4b40
    fa_url: 10.10.10.2
    api_token: e31060a7-21fc-e277-6240-25983c6c4592

- name: Delete a member from fleet foo
  everpure.flasharray.purefa_fleet:
    name: foo
    member_url: array2
    member_api: c6033033-fe69-2515-a9e8-966bb7fe4b40
    state: absent
    fa_url: 10.10.10.2
    api_token: e31060a7-21fc-e277-6240-25983c6c4592

- name: Delete fleet foo
  everpure.flasharray.purefa_fleet:
    name: foo
    state: absent
    fa_url: 10.10.10.2
    api_token: e31060a7-21fc-e277-6240-25983c6c4592
"""

RETURN = r"""
"""

HAS_URLLIB3 = True
try:
    import urllib3
except ImportError:
    HAS_URLLIB3 = False

HAS_DISTRO = True
try:
    import distro
except ImportError:
    HAS_DISTRO = False

HAS_PURESTORAGE = True
try:
    from pypureclient import flasharray
    from pypureclient import flashblade
    from pypureclient.flasharray import (
        FleetMemberPost,
        FleetmemberpostMember,
        FleetmemberpostMembers,
        FleetPatch,
    )
except ImportError:
    HAS_PURESTORAGE = False

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.everpure.flasharray.plugins.module_utils.purefa import (
    get_array,
    get_tls_arguments,
    purefa_argument_spec,
)
from ansible_collections.everpure.flasharray.plugins.module_utils.version import (
    LooseVersion,
)
from ansible_collections.everpure.flasharray.plugins.module_utils.api_helpers import (
    check_response,
)
import platform

VERSION = 1.5
USER_AGENT_BASE = "Ansible"
MIN_REQUIRED_API_VERSION = "2.38"
DELETE_FLEET_API_VERSION = "2.39"
FB_FLEET_API_VERSION = "2.42"


def create_fleet(module, array):
    """Create new fleet - only ever called once per fleet"""
    changed = True
    if not module.check_mode:
        res = array.post_fleets(names=[module.params["name"]])
        check_response(res, module, f"Failed to create fleet {module.params['name']}")
    module.exit_json(changed=changed)


def delete_fleet(module, array):
    """Delete the fleet.

    Only works when the current array is the only remaining
    member of the fleet'
    """
    changed = True
    api_version = array.get_rest_version()
    if LooseVersion(DELETE_FLEET_API_VERSION) <= LooseVersion(api_version):
        if not module.check_mode:
            res = array.delete_fleets(names=[module.params["name"]])
            check_response(res, module, f"Fleet {module.params['name']} deletion")
    else:
        module.fail_json(
            msg="Purity//FA version not supported. Minimum version required: 6.8.2"
        )
    module.exit_json(changed=changed)


def add_fleet_members(module, array):
    """Add new member to the fleet"""
    changed = False
    existing = False
    api_version = array.get_rest_version()
    if not module.params["member_url"] and not module.params["member_api"]:
        module.fail_json(msg="missing required arguments: member_api, member_url")
    if HAS_URLLIB3 and module.params["disable_warnings"]:
        urllib3.disable_warnings()
    if HAS_DISTRO:
        user_agent = "%(base)s %(class)s/%(version)s (%(platform)s)" % {
            "base": USER_AGENT_BASE,
            "class": __name__,
            "version": VERSION,
            "platform": distro.name(pretty=True),
        }
    else:
        user_agent = "%(base)s %(class)s/%(version)s (%(platform)s)" % {
            "base": USER_AGENT_BASE,
            "class": __name__,
            "version": VERSION,
            "platform": platform.platform(),
        }
    # FlashBlade API tokens start with "T-" so use that to differentiate
    # fleet member platform type
    if "T-" in module.params["member_api"]:
        if LooseVersion(FB_FLEET_API_VERSION) > LooseVersion(api_version):
            module.fail_json(
                msg="FlashArray must be a minimum of Purity//FA 6.8.5 to"
                " add FlashBlades to a fleet"
            )
        remote_system = flashblade.Client(
            target=module.params["member_url"],
            api_token=module.params["member_api"],
            user_agent=user_agent,
            **get_tls_arguments(module),
        )
    else:
        remote_system = flasharray.Client(
            target=module.params["member_url"],
            api_token=module.params["member_api"],
            user_agent=user_agent,
            **get_tls_arguments(module),
        )
    local_name = list(remote_system.get_arrays().items)[0].name
    members = list(array.get_fleets_members().items)
    for member in members:
        if member.member.name == local_name:
            existing = True
    if not existing:
        changed = True
        if not module.check_mode:
            # A new key invalidates the earlier ones, so one is made only
            # when a member is about to join
            res = array.post_fleets_fleet_key()
            if res.status_code == 200:
                fleet_key = list(res.items)[0].fleet_key
            else:
                module.fail_json(
                    msg="Fleet key generation failed. Error: {0}".format(
                        res.errors[0].message
                    )
                )
            res = remote_system.post_fleets_members(
                fleet_names=[module.params["name"]],
                members=FleetMemberPost(
                    members=[
                        FleetmemberpostMembers(
                            key=fleet_key,
                            member=FleetmemberpostMember(
                                name=local_name, resource_type="remote-arrays"
                            ),
                        )
                    ]
                ),
            )
            check_response(
                res,
                module,
                f"Joining array {local_name} to fleet {module.params['name']}",
            )
    module.exit_json(changed=changed)


def delete_fleet_members(module, array):
    """Delete member from a fleet"""
    changed = False
    if HAS_URLLIB3 and module.params["disable_warnings"]:
        urllib3.disable_warnings()
    if HAS_DISTRO:
        user_agent = "%(base)s %(class)s/%(version)s (%(platform)s)" % {
            "base": USER_AGENT_BASE,
            "class": __name__,
            "version": VERSION,
            "platform": distro.name(pretty=True),
        }
    else:
        user_agent = "%(base)s %(class)s/%(version)s (%(platform)s)" % {
            "base": USER_AGENT_BASE,
            "class": __name__,
            "version": VERSION,
            "platform": platform.platform(),
        }
    # FlashBlade API tokens start with "T-" so use that to differentiate
    # fleet member platform type
    if "T-" in module.params["member_api"]:
        remote_system = flashblade.Client(
            target=module.params["member_url"],
            api_token=module.params["member_api"],
            user_agent=user_agent,
            **get_tls_arguments(module),
        )
    else:
        remote_system = flasharray.Client(
            target=module.params["member_url"],
            api_token=module.params["member_api"],
            user_agent=user_agent,
            **get_tls_arguments(module),
        )
    local_name = list(remote_system.get_arrays().items)[0].name
    members = list(array.get_fleets_members().items)
    for member in members:
        if member.member.name == local_name:
            changed = True
            if not module.check_mode:
                if member.status not in [
                    "joined",
                    "connected",
                    "partially connected",
                ]:
                    res = array.delete_fleets_members(
                        member_names=[local_name], unreachable=True
                    )
                else:
                    res = array.delete_fleets_members(member_names=[local_name])
                check_response(
                    res,
                    module,
                    f"Removing array {module.params['member_url']} from fleet",
                )
    module.exit_json(changed=changed)


def rename_fleet(module, array, fleet):
    """Rename the fleet the array is in"""
    changed = False
    if module.params["rename"] != fleet:
        changed = True
        if not module.check_mode:
            res = array.patch_fleets(
                names=[fleet],
                fleet=FleetPatch(name=module.params["rename"]),
            )
            check_response(res, module, "Fleet rename")
    module.exit_json(changed=changed)


def main():
    argument_spec = purefa_argument_spec()
    argument_spec.update(
        dict(
            name=dict(type="str"),
            state=dict(
                type="str", default="present", choices=["absent", "present", "create"]
            ),
            member_url=dict(type="str"),
            member_api=dict(type="str", no_log=True),
            rename=dict(type="str"),
        )
    )

    required_together = [["member_url", "member_api"]]

    module = AnsibleModule(
        argument_spec,
        required_together=required_together,
        mutually_exclusive=[["rename", "member_url"]],
        supports_check_mode=True,
    )

    if not HAS_PURESTORAGE:
        module.fail_json(msg="py-pure-client sdk is required for this module")

    array = get_array(module)
    api_version = array.get_rest_version()
    if LooseVersion(MIN_REQUIRED_API_VERSION) > LooseVersion(api_version):
        module.fail_json(
            msg="FlashArray REST version not supported. "
            "Minimum version required: {0}".format(MIN_REQUIRED_API_VERSION)
        )
    state = module.params["state"]

    fleet = False
    fleet_res = array.get_fleets()
    if fleet_res.status_code == 404:
        module.fail_json(
            msg="Fusion is not enabled on this system. "
            "Please speak to Pure Support to enable this feature"
        )
    check_response(fleet_res, module, "Reading the fleet")
    fleet = list(fleet_res.items)

    if state == "create" and not fleet:
        create_fleet(module, array)
    elif state == "present" and module.params["rename"]:
        if not fleet:
            module.fail_json(
                msg="This array is not in a fleet, there is none to rename"
            )
        rename_fleet(module, array, fleet[0].name)
    elif state == "present" and fleet:
        if not module.params["member_url"] and module.params["name"] in (
            None,
            fleet[0].name,
        ):
            # Nothing to add: the fleet named, or the one the array is in, exists
            module.exit_json(changed=False)
        add_fleet_members(module, array)
    elif state == "present" and module.params["member_url"]:
        module.fail_json(
            msg="This array is not in a fleet. Create one first with state: create"
        )
    elif state == "absent" and fleet and module.params["member_url"]:
        delete_fleet_members(module, array)
    elif state == "absent" and fleet:
        delete_fleet(module, array)
    else:
        module.exit_json(changed=False)


if __name__ == "__main__":
    main()
