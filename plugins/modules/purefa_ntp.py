#!/usr/bin/python
# -*- coding: utf-8 -*-

# (c) 2018, Simon Dodsley (simon@everpuredata.com)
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
module: purefa_ntp
version_added: '1.0.0'
short_description: Configure Everpure FlashArray NTP settings
description:
- Set, erase or test NTP configuration for Everpure FlashArrays.
author:
- Everpure Ansible Team (@sdodsley) <pure-ansible-team@everpuredata.com>
options:
  state:
    description:
    - Create, delete or test NTP servers configuration
    type: str
    default: present
    choices: [ absent, present, test ]
  ntp_servers:
    type: list
    elements: str
    description:
    - A list of up to 4 alternate NTP servers. These may include IPv4,
      IPv6 or FQDNs. Invalid IP addresses will cause the module to fail.
      No validation is performed for FQDNs.
    - If more than 4 servers are provided, only the first 4 unique
      nameservers will be used.
    - if no servers are given a default of I(0.pool.ntp.org) will be used,
      unless only I(ntp_key) is given, which leaves the servers as they are.
  ntp_key:
    type: str
    description:
    - The NTP symmetric key to be used for NTP authentication.
    - If it is an ASCII string, it cannot contain the character "#"
      and cannot be longer than 20 characters.
    - If it is a hex-encoded string, it cannot be longer than 64 characters.
    - Use an empty string to remove the key.
    - Setting this parameter is not idempotent.
    version_added: "1.22.0"
  context:
    description:
    - Name of fleet member on which to perform the ntp operation.
    - This requires the array receiving the request is a member of a fleet
      and the context name to be a member of the same fleet.
    - I(state=test) with a context requires REST API 2.60 or higher.
    type: str
    default: ""
    version_added: '1.37.0'
extends_documentation_fragment:
- everpure.flasharray.everpure.fa
"""

EXAMPLES = r"""
- name: Delete existing NTP server entries
  everpure.flasharray.purefa_ntp:
    state: absent
    fa_url: 10.10.10.2
    api_token: e31060a7-21fc-e277-6240-25983c6c4592

- name: Set array NTP servers
  everpure.flasharray.purefa_ntp:
    state: present
    ntp_servers:
      - "0.pool.ntp.org"
      - "1.pool.ntp.org"
      - "2.pool.ntp.org"
      - "3.pool.ntp.org"
    fa_url: 10.10.10.2
    api_token: e31060a7-21fc-e277-6240-25983c6c4592

- name: Test the NTP servers of another fleet member
  everpure.flasharray.purefa_ntp:
    state: test
    context: array2
    fa_url: 10.10.10.2
    api_token: e31060a7-21fc-e277-6240-25983c6c4592
"""

RETURN = r"""
"""

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.everpure.flasharray.plugins.module_utils.purefa import (
    get_array,
    purefa_argument_spec,
)
from ansible_collections.everpure.flasharray.plugins.module_utils.version import (
    LooseVersion,
)
from ansible_collections.everpure.flasharray.plugins.module_utils.api_helpers import (
    get_with_context,
    check_response,
)

HAS_PURESTORAGE = True
try:
    from pypureclient.flasharray import Arrays
except ImportError:
    HAS_PURESTORAGE = False


KEY_API_VERSION = "2.26"
CONTEXT_API_VERSION = "2.38"
# The NTP test takes a fleet context from this version
TEST_CONTEXT_API_VERSION = "2.60"


def _is_cbs(array, is_cbs=False):
    """Is the selected array a Cloud Block Store"""
    # get_controllers takes no fleet context, so this is the model of the
    # array that receives the request
    model = list(array.get_controllers().items)[0].model
    is_cbs = bool("CBS" in model)
    return is_cbs


def remove(duplicate):
    final_list = []
    for num in duplicate:
        if num not in final_list:
            final_list.append(num)
    return final_list


def test_ntp(module, array):
    """Test NTP configuration"""
    test_response = []
    # main() has checked that the REST version in use takes a context here
    kwargs = {}
    if module.params["context"]:
        kwargs["context_names"] = [module.params["context"]]
    res = array.get_arrays_ntp_test(**kwargs)
    check_response(res, module, "Test of NTP servers")
    # The TestResult model only carries the fields the array chose to report,
    # so every field is read with a default (resource in particular may be
    # absent).
    for component in list(res.items):
        enabled = "true" if getattr(component, "enabled", False) else "false"
        success = "true" if getattr(component, "success", False) else "false"
        resource = getattr(component, "resource", None)
        test_response.append(
            {
                "component_address": getattr(component, "component_address", None),
                "component_name": getattr(component, "component_name", None),
                "description": getattr(component, "description", None),
                "destination": getattr(component, "destination", None),
                "enabled": enabled,
                "result_details": getattr(component, "result_details", ""),
                "success": success,
                "test_type": getattr(component, "test_type", None),
                "resource_name": getattr(resource, "name", None),
            }
        )
    # Running a test does not modify the array
    module.exit_json(changed=False, test_response=test_response)


def delete_ntp(module, array):
    """Delete NTP Servers, returning whether anything changes"""
    array_list = get_with_context(array, "get_arrays", CONTEXT_API_VERSION, module)
    if list(array_list.items)[0].ntp_servers == []:
        return False
    if not module.check_mode:
        res = get_with_context(
            array,
            "patch_arrays",
            CONTEXT_API_VERSION,
            module,
            array=Arrays(ntp_servers=[]),
        )
        check_response(res, module, "Deletion of NTP servers")
    return True


def create_ntp(module, array):
    """Set NTP Servers, returning whether anything changes"""
    if not module.check_mode:
        res = get_with_context(
            array,
            "patch_arrays",
            CONTEXT_API_VERSION,
            module,
            array=Arrays(ntp_servers=module.params["ntp_servers"][0:4]),
        )
        check_response(res, module, "Update of NTP servers")
    return True


def update_ntp_key(module, array):
    """Update NTP Symmetric Key, returning whether anything changes"""
    ntp_key = module.params["ntp_key"]
    array_list = get_with_context(array, "get_arrays", CONTEXT_API_VERSION, module)
    if ntp_key == "" and not getattr(
        list(array_list.items)[0], "ntp_symmetric_key", None
    ):
        return False
    try:
        int(ntp_key, 16)
        if len(ntp_key) > 64:
            module.fail_json(msg="HEX string cannot be longer than 64 characters")
    except ValueError:
        if len(ntp_key) > 20:
            module.fail_json(msg="ASCII string cannot be longer than 20 characters")
        if "#" in ntp_key:
            module.fail_json(msg="ASCII string cannot contain # character")
        if not all(ord(c) < 128 for c in ntp_key):
            module.fail_json(msg="NTP key is non-ASCII")
    # The key reads back masked, so a key that is given always counts as a change
    if not module.check_mode:
        res = get_with_context(
            array,
            "patch_arrays",
            CONTEXT_API_VERSION,
            module,
            array=Arrays(ntp_symmetric_key=ntp_key),
        )
        check_response(res, module, "Failed to update NTP Symmetric Key")
    return True


def main():
    argument_spec = purefa_argument_spec()
    argument_spec.update(
        dict(
            ntp_servers=dict(type="list", elements="str"),
            ntp_key=dict(type="str", no_log=True),
            state=dict(
                type="str", default="present", choices=["absent", "present", "test"]
            ),
            context=dict(type="str", default=""),
        )
    )

    module = AnsibleModule(argument_spec, supports_check_mode=True)
    if not HAS_PURESTORAGE:
        module.fail_json(msg="py-pure-client sdk is required for this module")

    array = get_array(module)
    api_version = array.get_rest_version()
    if _is_cbs(array):
        module.warn("NTP settings are not necessary for a CBS array - ignoring...")
        module.exit_json(changed=False)

    state = module.params["state"]
    key_given = module.params.get("ntp_key") is not None
    if state == "test":
        if module.params["context"] and LooseVersion(
            TEST_CONTEXT_API_VERSION
        ) > LooseVersion(api_version):
            module.fail_json(
                msg="NTP testing with context needs REST API {0} or higher, from "
                "both the array and py-pure-client (1.101.0 or higher). REST API "
                "{1} is in use.".format(TEST_CONTEXT_API_VERSION, api_version)
            )
        # test_ntp reports the result and exits
        test_ntp(module, array)
        return
    if key_given and LooseVersion(KEY_API_VERSION) > LooseVersion(api_version):
        module.fail_json(msg="REST API does not support setting NTP Symmetric Key")

    changed = False
    if state == "absent":
        changed = delete_ntp(module, array)
    elif module.params["ntp_servers"] or not key_given:
        # The documented default when no servers are given. A task that
        # gives only the key leaves the server list alone.
        if not module.params["ntp_servers"]:
            module.params["ntp_servers"] = ["0.pool.ntp.org"]
        module.params["ntp_servers"] = remove(module.params["ntp_servers"])
        array_list = get_with_context(array, "get_arrays", CONTEXT_API_VERSION, module)
        if sorted(list(array_list.items)[0].ntp_servers) != sorted(
            module.params["ntp_servers"][0:4]
        ):
            changed = create_ntp(module, array)
    if key_given:
        changed = update_ntp_key(module, array) or changed
    module.exit_json(changed=changed)


if __name__ == "__main__":
    main()
