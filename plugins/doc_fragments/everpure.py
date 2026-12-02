# -*- coding: utf-8 -*-

# Copyright: (c) 2017, Simon Dodsley <simon@everpuredata.com>
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function

__metaclass__ = type


class ModuleDocFragment(object):
    # Standard Everpure documentation fragment
    DOCUMENTATION = r"""
options:
  - See separate platform section for more details
requirements:
  - See separate platform section for more details
notes:
  - Ansible modules are available for the following Everpure products: FlashArray, FlashBlade
"""

    # Documentation fragment for FlashArray
    FA = r"""
options:
  fa_url:
    description:
      - FlashArray management IPv4 address or Hostname.
    type: str
  api_token:
    description:
      - FlashArray API token for admin privileged user.
    type: str
  id_token:
    description:
      - A pre-signed JWT to authenticate with, as an alternative to I(api_token).
      - The token is exchanged by the array for a short-lived access token.
      - Requires a matching API Client to be registered on the array
        (see M(everpure.flasharray.purefa_apiclient)).
    type: str
    version_added: '1.43.0'
  private_key_file:
    description:
      - Path to the PEM RSA private key used to sign an identity token,
        as an alternative to I(api_token).
      - Requires I(client_id), I(key_id), I(issuer) and I(username).
    type: str
    version_added: '1.43.0'
  private_key_password:
    description:
      - Password protecting I(private_key_file), if encrypted.
    type: str
    version_added: '1.43.0'
  username:
    description:
      - Username the issued token should be granted to.
      - Must be a valid user on the array. Used with I(private_key_file).
    type: str
    version_added: '1.43.0'
  client_id:
    description:
      - ID of the API Client that issues the identity token.
      - Used with I(private_key_file).
    type: str
    version_added: '1.43.0'
  key_id:
    description:
      - Key ID of the API Client that issues the identity token.
      - Used with I(private_key_file).
    type: str
    version_added: '1.43.0'
  issuer:
    description:
      - The API Client's trusted identity issuer registered on the array.
      - Used with I(private_key_file).
    type: str
    version_added: '1.43.0'
  disable_warnings:
    description:
     - Disable insecure certificate warnings in debug logs
    type: bool
    default: false
    version_added: '1.29.0'
  validate_certs:
    description:
      - Verify the TLS certificate of the FlashArray, and of the second array
        that M(everpure.flasharray.purefa_connect) and
        M(everpure.flasharray.purefa_fleet) log in to.
      - When not set, the C(PUREFA_VALIDATE_CERTS) environment variable
        decides. Verification is off when neither is set, unless I(ca_path)
        is given.
      - With verification on, I(fa_url) has to be a name or an address that
        the certificate of the array lists.
    type: bool
    version_added: '1.47.0'
  ca_path:
    description:
      - Path to a PEM file of CA certificates to verify the certificate of the
        FlashArray against, in place of the system trust store.
      - Turns verification on unless I(validate_certs) is C(false).
      - The C(PUREFA_CA_PATH) environment variable is used when not set.
    type: path
    version_added: '1.47.0'
notes:
  - This module requires the C(py-pure-client) Python library.
  - Additional Python libraries may be required for specific modules.
  - You must set C(PUREFA_URL) and C(PUREFA_API) environment variables
    if I(fa_url) and I(api_token) arguments are not passed to the module directly.
  - Token-based authentication (I(id_token), or I(private_key_file) with
    I(client_id), I(key_id), I(issuer) and I(username)) may be used as an
    alternative to I(api_token), and requires a matching API Client registered
    on the array via M(everpure.flasharray.purefa_apiclient).
  - Only one of I(api_token), I(id_token) and I(private_key_file) can be set in
    a task, and the one that is set is used whatever the environment holds.
    I(private_key_file) takes the options it needs that the task leaves out
    from C(PUREFA_CLIENT_ID), C(PUREFA_KEY_ID), C(PUREFA_ISSUER),
    C(PUREFA_USERNAME) and C(PUREFA_PRIVATE_KEY_PASSWORD).
  - When the task sets none of the three, the environment is read in the order
    C(PUREFA_API), C(PUREFA_ID_TOKEN), C(PUREFA_PRIVATE_KEY_FILE).
requirements:
  - python >= 3.9
  - distro
  - py-pure-client >= 1.95.0
  - netaddr >= 1.2.0
  - requests
  - pycountry
  - pytz
  - urllib3
"""
