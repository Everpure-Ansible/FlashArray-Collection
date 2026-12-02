# -*- coding: utf-8 -*-

# This code is part of Ansible, but is an independent component.
# This particular file snippet, and this file snippet only, is BSD licensed.
# Modules you write using this snippet, which is embedded dynamically by Ansible
# still belong to the author of the module, and may assign their own license
# to the complete work.
#
# Copyright (c), Simon Dodsley <simon@everpuredata.com>,2017
# All rights reserved.
#
# Redistribution and use in source and binary forms, with or without modification,
# are permitted provided that the following conditions are met:
#
#    * Redistributions of source code must retain the above copyright
#      notice, this list of conditions and the following disclaimer.
#    * Redistributions in binary form must reproduce the above copyright notice,
#      this list of conditions and the following disclaimer in the documentation
#      and/or other materials provided with the distribution.
#
# THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS" AND
# ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED
# WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE DISCLAIMED.
# IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT,
# INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO,
# PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS
# INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT
# LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE
# USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.

from __future__ import absolute_import, division, print_function

__metaclass__ = type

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

HAS_PYPURECLIENT = True
try:
    import pypureclient
    from pypureclient import flasharray
    from pypureclient import configuration as pure_configuration
except ImportError:
    HAS_PYPURECLIENT = False

import os
from os import environ
import platform
import re
import shutil
import tempfile

VERSION = 1.5
USER_AGENT_BASE = "Ansible"
# Older releases cannot send the quota and QoS updates the modules make, and
# do not back off when the array rate limits requests.
MIN_PYPURECLIENT_VERSION = "1.95.0"

# The options that select an authentication mode, with their environment
# variables, in the order used when the environment has to pick the mode.
AUTH_MODES = (
    ("api_token", "PUREFA_API"),
    ("id_token", "PUREFA_ID_TOKEN"),
    ("private_key_file", "PUREFA_PRIVATE_KEY_FILE"),
)
# What private_key_file needs besides the key itself.
PRIVATE_KEY_SET = (
    ("client_id", "PUREFA_CLIENT_ID"),
    ("key_id", "PUREFA_KEY_ID"),
    ("issuer", "PUREFA_ISSUER"),
    ("username", "PUREFA_USERNAME"),
)
ENV_TRUE = ("1", "true", "yes", "on", "y", "t")
ENV_FALSE = ("0", "false", "no", "off", "n", "f")


def _version_key(version):
    """The leading numbers of a version string, as a tuple that compares"""
    key = []
    for part in str(version).split(".")[:3]:
        number = re.match(r"\d+", part)
        key.append(int(number.group()) if number else 0)
    return tuple(key)


def check_sdk_version(module):
    """Fail when the installed py-pure-client is older than the modules need

    Too old an SDK otherwise shows as a traceback from one of its models, or
    as a task that reports a change the array never received.
    """
    installed = getattr(pypureclient, "__version__", None)
    if isinstance(installed, str) and _version_key(installed) < _version_key(
        MIN_PYPURECLIENT_VERSION
    ):
        module.fail_json(
            msg="py-pure-client >= {0} is required, found {1}".format(
                MIN_PYPURECLIENT_VERSION, installed
            )
        )


def get_credentials(module):
    """Return the authentication mode of the task and its Client() keywords

    Three mutually exclusive modes are supported:
      1. api_token - static API token (default, backwards compatible).
      2. id_token - a pre-signed JWT, exchanged by the array for an access
         token.
      3. private_key_file with client_id, key_id, issuer and username - the
         SDK signs the JWT locally before exchange.
    Modes 2 and 3 require a matching API Client registered on the array
    (see the purefa_apiclient module).

    A mode named in the task wins over the PUREFA_* environment variables,
    so a task that passes id_token or private_key_file never logs in with
    an API token found in the environment. The environment picks the mode
    only when the task names none. The mode is None when nothing is set.
    """
    params = module.params
    in_task = [name for name, _env in AUTH_MODES if params.get(name)]
    if len(in_task) > 1:
        module.fail_json(
            msg="Only one of api_token, id_token and private_key_file can be "
            "set in a task, found: {0}".format(", ".join(in_task))
        )
    mode = value = None
    if in_task:
        mode = in_task[0]
        value = params.get(mode)
    else:
        for name, env in AUTH_MODES:
            if environ.get(env):
                mode = name
                value = environ.get(env)
                break
    if mode != "private_key_file":
        return mode, ({mode: value} if mode else {})
    credentials = {
        "private_key_file": value,
        "private_key_password": params.get("private_key_password")
        or environ.get("PUREFA_PRIVATE_KEY_PASSWORD"),
    }
    missing = []
    for name, env in PRIVATE_KEY_SET:
        credentials[name] = params.get(name) or environ.get(env)
        if not credentials[name]:
            missing.append(name)
    if missing:
        module.fail_json(
            msg="private_key_file also requires {0} (or the matching PUREFA_* "
            "environment variables)".format(", ".join(missing))
        )
    return mode, credentials


def session_api_token(module):
    """Return the API token the task logs in with, None for a token login"""
    mode, credentials = get_credentials(module)
    if mode == "api_token":
        return credentials["api_token"]
    return None


def get_tls_settings(module):
    """Return whether to verify the array certificate, and the CA bundle

    validate_certs set in the task decides. Unset, PUREFA_VALIDATE_CERTS
    decides, and without either verification is on only when a CA bundle
    is given.
    """
    ca_path = module.params.get("ca_path") or environ.get("PUREFA_CA_PATH")
    validate = module.params.get("validate_certs")
    if validate is None:
        from_env = (environ.get("PUREFA_VALIDATE_CERTS") or "").strip().lower()
        if from_env in ENV_TRUE:
            validate = True
        elif from_env in ENV_FALSE:
            validate = False
        elif from_env:
            module.fail_json(
                msg="PUREFA_VALIDATE_CERTS must be true or false, not "
                "'{0}'".format(from_env)
            )
        else:
            validate = bool(ca_path)
    return bool(validate), ca_path or None


def get_tls_arguments(module):
    """Return the Client() keywords that switch certificate verification on

    Empty when verification is off, which leaves the SDK default in place.
    The CA bundle only reaches the transport through a Configuration; the
    ssl_cert keyword of Client() is ignored by the SDK.
    """
    validate, ca_path = get_tls_settings(module)
    if not validate:
        return {}
    config = pure_configuration.Configuration(ssl_ca_cert=ca_path)
    config.verify_ssl = True
    return {"configuration": config}


def _token_login(arguments):
    """Log in with an identity token and leave no access token on disk

    The SDK writes the access token the array issues to a world-readable
    file in the working directory and never reads it back. The client is
    built inside a private temporary directory that is removed straight
    away, and a later refresh of the token is pointed at the null device.
    """
    if arguments.get("private_key_file"):
        arguments["private_key_file"] = os.path.abspath(
            os.path.expanduser(arguments["private_key_file"])
        )
    try:
        previous = os.getcwd()
    except OSError:
        previous = tempfile.gettempdir()
    workdir = tempfile.mkdtemp(prefix="purefa-")
    try:
        os.chdir(workdir)
        system = flasharray.Client(**arguments)
    finally:
        os.chdir(previous)
        shutil.rmtree(workdir, ignore_errors=True)
    token_manager = getattr(system, "_token_man", None)
    if hasattr(token_manager, "_access_token_file"):
        setattr(token_manager, "_access_token_file", os.devnull)
    return system


def get_array(module):
    """Return System Object or Fail"""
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
    if not HAS_PYPURECLIENT:
        module.fail_json(msg="py-pure-client and/or requests are not installed.")
    check_sdk_version(module)

    target = module.params["fa_url"] or environ.get("PUREFA_URL")
    mode, credentials = get_credentials(module)
    if not target or not mode:
        module.fail_json(
            msg="You must set PUREFA_URL and PUREFA_API environment variables "
            "or the fa_url and api_token module arguments. Alternatively, use "
            "token-based authentication via id_token, or private_key_file with "
            "client_id, key_id, issuer and username (or the matching PUREFA_* "
            "environment variables)."
        )
    arguments = {"target": target, "user_agent": user_agent}
    arguments.update(credentials)
    arguments.update(get_tls_arguments(module))
    try:
        if mode == "api_token":
            system = flasharray.Client(**arguments)
        else:
            system = _token_login(arguments)
    except Exception as exc:
        module.fail_json(msg="FlashArray login to {0} failed: {1}".format(target, exc))
    try:
        system.get_hardware()
    except Exception:
        module.fail_json(
            msg="Everpure FlashArray authentication failed. Check your credentials"
        )
    return system


def purefa_argument_spec():
    """Return standard base dictionary used for the argument_spec argument in AnsibleModule"""

    return dict(
        fa_url=dict(),
        api_token=dict(no_log=True),
        # OAuth2 / API-client token authentication (alternatives to api_token).
        # See the purefa_apiclient module for registering the trusted key.
        id_token=dict(no_log=True),
        private_key_file=dict(no_log=False),
        private_key_password=dict(no_log=True),
        username=dict(),
        client_id=dict(),
        key_id=dict(no_log=False),
        issuer=dict(),
        disable_warnings=dict(type="bool", default=False),
        # No default: an unset value falls back to PUREFA_VALIDATE_CERTS.
        validate_certs=dict(type="bool"),
        ca_path=dict(type="path"),
    )
