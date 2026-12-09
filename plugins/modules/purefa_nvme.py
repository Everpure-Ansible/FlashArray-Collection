#!/usr/bin/python
# -*- coding: utf-8 -*-

# Copyright: (c) 2026, Everpure Ansible Team <pure-ansible-team@everpuredata.com>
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
module: purefa_nvme
version_added: '1.47.0'
short_description: Manage the NVMe configuration of a FlashArray
description:
- Allow or stop volumes in stretched pods being connected over NVMe to hosts
  whose operating system does not support dispersed namespaces.
- A host uses this with O(everpure.flasharray.purefa_host#module:nvme_stretch=allow-only-with-fleet).
- Requires REST API 2.60 or higher and py-pure-client 1.101.0 or higher.
author:
- Everpure Ansible Team (@sdodsley) <pure-ansible-team@everpuredata.com>
notes:
- The array applies a change in the background. A task that asks for a state
  the array is already moving to reports no change.
- While this is enabled the array cannot be removed from its fleet.
options:
  state:
    description:
    - Whether such hosts may connect over NVMe to volumes in stretched pods.
    type: str
    default: enabled
    choices: [ enabled, disabled ]
  context:
    description:
    - Name of fleet member on which to perform the operation.
    - This requires the array receiving the request is a member of a fleet
      and the context name to be a member of the same fleet.
    type: str
    default: ""
extends_documentation_fragment:
- everpure.flasharray.everpure.fa
"""

EXAMPLES = r"""
- name: Allow NVMe hosts without dispersed namespaces to use stretched volumes
  everpure.flasharray.purefa_nvme:
    state: enabled
    fa_url: 10.10.10.2
    api_token: e31060a7-21fc-e277-6240-25983c6c4592

- name: Stop it, so that the array can leave its fleet
  everpure.flasharray.purefa_nvme:
    state: disabled
    fa_url: 10.10.10.2
    api_token: e31060a7-21fc-e277-6240-25983c6c4592
"""

RETURN = r"""
nvme_config:
  description: The NVMe configuration of the array.
  returned: success
  type: dict
  contains:
    stretch_allow_only_with_fleet:
      description:
      - Whether hosts without dispersed namespaces may connect over NVMe to
        volumes in stretched pods.
      type: dict
      contains:
        status:
          description: One of V(enabled), V(enabling), V(disabling) and V(disabled).
          type: str
          sample: enabling
        status_details:
          description: More about the status, when the array has any.
          type: str
          sample: ""
"""

HAS_PYPURECLIENT = True
try:
    from pypureclient.flasharray import NvmeConfigPatch
except ImportError:
    HAS_PYPURECLIENT = False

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
    get_cached_api_version,
)

MIN_REQUIRED_API_VERSION = "2.60"
# What to ask the array for, and the statuses that already satisfy it
REQUESTS = {
    "enabled": ("enable", ("enabled", "enabling")),
    "disabled": ("disable", ("disabled", "disabling")),
}


def _facts(config):
    """The NVMe configuration as plain data"""
    stretch = getattr(config, "nvme_stretch_allow_only_with_fleet", None)
    return {
        "stretch_allow_only_with_fleet": {
            "status": getattr(stretch, "status", None),
            "status_details": getattr(stretch, "status_details", None),
        }
    }


def update_nvme(module, array):
    """Bring the NVMe configuration to the requested state"""
    res = get_with_context(
        array, "get_arrays_nvme_config", MIN_REQUIRED_API_VERSION, module
    )
    check_response(res, module, "Reading the NVMe configuration")
    current = list(getattr(res, "items", None) or [])
    if not current:
        module.fail_json(msg="The array did not report an NVMe configuration.")
    facts = _facts(current[0])
    request, settled = REQUESTS[module.params["state"]]
    changed = facts["stretch_allow_only_with_fleet"]["status"] not in settled
    if changed and not module.check_mode:
        res = get_with_context(
            array,
            "patch_arrays_nvme_config",
            MIN_REQUIRED_API_VERSION,
            module,
            nvme_config=NvmeConfigPatch(
                requested_nvme_stretch_allow_only_with_fleet_state=request
            ),
        )
        check_response(res, module, "Changing the NVMe configuration")
        updated = list(getattr(res, "items", None) or [])
        if updated:
            facts = _facts(updated[0])
    module.exit_json(changed=changed, nvme_config=facts)


def main():
    argument_spec = purefa_argument_spec()
    argument_spec.update(
        dict(
            state=dict(type="str", default="enabled", choices=["enabled", "disabled"]),
            context=dict(type="str", default=""),
        )
    )

    module = AnsibleModule(argument_spec, supports_check_mode=True)

    if not HAS_PYPURECLIENT:
        module.fail_json(
            msg="py-pure-client 1.101.0 or higher is required for this module"
        )

    array = get_array(module)
    api_version = get_cached_api_version(array)
    if LooseVersion(MIN_REQUIRED_API_VERSION) > LooseVersion(api_version):
        module.fail_json(
            msg="The NVMe configuration needs REST API {0} or higher, from both "
            "the array and py-pure-client (1.101.0 or higher). REST API {1} is "
            "in use.".format(MIN_REQUIRED_API_VERSION, api_version)
        )

    update_nvme(module, array)


if __name__ == "__main__":
    main()
