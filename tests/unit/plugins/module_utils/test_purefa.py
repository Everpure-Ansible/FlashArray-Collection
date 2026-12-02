# Copyright: (c) 2026, Everpure Ansible Team <pure-ansible-team@everpuredata.com>
# GNU General Public License v3.0+ (see COPYING.GPLv3 or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Unit tests for purefa module utilities."""

from __future__ import absolute_import, division, print_function

__metaclass__ = type

import os
import re
import sys
from unittest.mock import Mock, patch, MagicMock

import pytest

# Mock external dependencies before importing purefa
sys.modules["pypureclient"] = MagicMock()
sys.modules["pypureclient.flasharray"] = MagicMock()
sys.modules["urllib3"] = MagicMock()
sys.modules["distro"] = MagicMock()

from plugins.module_utils.purefa import (
    MIN_PYPURECLIENT_VERSION,
    check_sdk_version,
    get_array,
    get_credentials,
    get_tls_arguments,
    get_tls_settings,
    purefa_argument_spec,
    session_api_token,
)


def _module(**params):
    """A module whose fail_json ends the run, as the real one does"""
    module = Mock()
    module.params = {
        "fa_url": "flasharray.example.com",
        "api_token": None,
        "disable_warnings": False,
    }
    module.params.update(params)
    module.fail_json.side_effect = SystemExit("fail_json called")
    return module


def _failure(module):
    """The message of the single fail_json call"""
    module.fail_json.assert_called_once()
    return module.fail_json.call_args[1]["msg"]


PRIVATE_KEY_SET = {
    "private_key_file": "/run/secrets/aap.pem",
    "username": "automation",
    "client_id": "cid-123",
    "key_id": "kid-456",
    "issuer": "AAP",
}


class TestPurefaArgumentSpec:
    """Tests for purefa_argument_spec function."""

    def test_returns_dict(self):
        """Test that function returns a dictionary."""
        assert isinstance(purefa_argument_spec(), dict)

    def test_contains_fa_url(self):
        """Test that spec contains fa_url."""
        result = purefa_argument_spec()
        assert "fa_url" in result
        assert result["fa_url"] == {}

    def test_contains_api_token(self):
        """Test that spec contains api_token with no_log."""
        result = purefa_argument_spec()
        assert "api_token" in result
        assert result["api_token"]["no_log"] is True

    def test_contains_disable_warnings(self):
        """Test that spec contains disable_warnings with defaults."""
        result = purefa_argument_spec()
        assert result["disable_warnings"]["type"] == "bool"
        assert result["disable_warnings"]["default"] is False

    def test_all_expected_keys(self):
        """Test that spec contains exactly the expected keys."""
        result = purefa_argument_spec()
        expected_keys = {
            "fa_url",
            "api_token",
            "id_token",
            "private_key_file",
            "private_key_password",
            "username",
            "client_id",
            "key_id",
            "issuer",
            "disable_warnings",
            "validate_certs",
            "ca_path",
        }
        assert set(result.keys()) == expected_keys

    def test_validate_certs_has_no_default(self):
        """An unset validate_certs has to stay None for the environment fallback."""
        result = purefa_argument_spec()
        assert result["validate_certs"] == {"type": "bool"}
        assert result["ca_path"] == {"type": "path"}

    def test_token_auth_secrets_no_log(self):
        """Secret token-auth params must be marked no_log."""
        result = purefa_argument_spec()
        assert result["id_token"]["no_log"] is True
        assert result["private_key_password"]["no_log"] is True

    def test_non_secret_params_no_log_false(self):
        """Non-secret params that trip the no_log heuristic are silenced."""
        result = purefa_argument_spec()
        assert result["private_key_file"]["no_log"] is False
        assert result["key_id"]["no_log"] is False


class TestGetArray:
    """Tests for get_array function."""

    @patch("plugins.module_utils.purefa.flasharray.Client")
    @patch("plugins.module_utils.purefa.HAS_PYPURECLIENT", True)
    def test_with_module_params(self, mock_client_class):
        """Test get_array with api_token module parameters."""
        mock_module = Mock()
        mock_module.params = {
            "fa_url": "flasharray.example.com",
            "api_token": "test-token-123",
            "disable_warnings": False,
        }
        mock_client = Mock()
        mock_client_class.return_value = mock_client

        result = get_array(mock_module)

        call_kwargs = mock_client_class.call_args[1]
        assert call_kwargs["target"] == "flasharray.example.com"
        assert call_kwargs["api_token"] == "test-token-123"
        assert "user_agent" in call_kwargs
        mock_client.get_hardware.assert_called_once()
        assert result == mock_client

    @patch("plugins.module_utils.purefa.flasharray.Client")
    @patch("plugins.module_utils.purefa.HAS_PYPURECLIENT", True)
    @patch("plugins.module_utils.purefa.environ")
    def test_with_environment_vars(self, mock_environ, mock_client_class):
        """Test get_array with environment variables."""
        mock_module = Mock()
        mock_module.params = {
            "fa_url": None,
            "api_token": None,
            "disable_warnings": False,
        }
        env_vars = {
            "PUREFA_URL": "env-flasharray.example.com",
            "PUREFA_API": "env-token-456",
        }
        mock_environ.get.side_effect = env_vars.get
        mock_client = Mock()
        mock_client_class.return_value = mock_client

        result = get_array(mock_module)

        call_kwargs = mock_client_class.call_args[1]
        assert call_kwargs["target"] == "env-flasharray.example.com"
        assert call_kwargs["api_token"] == "env-token-456"
        assert result == mock_client

    @patch("plugins.module_utils.purefa.HAS_PYPURECLIENT", True)
    @patch("plugins.module_utils.purefa.environ")
    def test_missing_credentials(self, mock_environ):
        """Test that missing credentials causes failure."""
        mock_module = Mock()
        mock_module.params = {
            "fa_url": None,
            "api_token": None,
            "disable_warnings": False,
        }
        mock_module.fail_json.side_effect = SystemExit("fail_json called")
        mock_environ.get.return_value = None

        try:
            get_array(mock_module)
        except SystemExit:
            pass

        mock_module.fail_json.assert_called_once()
        msg = mock_module.fail_json.call_args[1]["msg"]
        assert "PUREFA_URL" in msg
        assert "PUREFA_API" in msg

    @patch("plugins.module_utils.purefa.HAS_PYPURECLIENT", False)
    def test_missing_pypureclient(self):
        """Test that missing pypureclient causes failure."""
        mock_module = Mock()
        mock_module.params = {
            "fa_url": "flasharray.example.com",
            "api_token": "test-token",
            "disable_warnings": False,
        }
        mock_module.fail_json.side_effect = SystemExit("fail_json called")

        try:
            get_array(mock_module)
        except SystemExit:
            pass

        mock_module.fail_json.assert_called_once()
        assert "py-pure-client" in mock_module.fail_json.call_args[1]["msg"]

    @patch("plugins.module_utils.purefa.flasharray.Client")
    @patch("plugins.module_utils.purefa.HAS_PYPURECLIENT", True)
    def test_authentication_failure(self, mock_client_class):
        """Test that authentication failure is handled."""
        mock_module = Mock()
        mock_module.params = {
            "fa_url": "flasharray.example.com",
            "api_token": "invalid-token",
            "disable_warnings": False,
        }
        mock_module.fail_json.side_effect = SystemExit("fail_json called")
        mock_client = Mock()
        mock_client.get_hardware.side_effect = Exception("auth failed")
        mock_client_class.return_value = mock_client

        try:
            get_array(mock_module)
        except SystemExit:
            pass

        mock_module.fail_json.assert_called_once()
        assert (
            "authentication failed" in mock_module.fail_json.call_args[1]["msg"].lower()
        )

    @patch("plugins.module_utils.purefa.flasharray.Client")
    @patch("plugins.module_utils.purefa.HAS_PYPURECLIENT", True)
    @patch("plugins.module_utils.purefa.environ")
    def test_with_id_token(self, mock_environ, mock_client_class):
        """Test get_array authenticates with a pre-signed id_token."""
        mock_environ.get.return_value = None
        mock_module = Mock()
        mock_module.params = {
            "fa_url": "flasharray.example.com",
            "api_token": None,
            "id_token": "eyJhbGciOiJSUzI1NiJ9.payload.sig",
            "disable_warnings": False,
        }
        mock_client = Mock()
        mock_client_class.return_value = mock_client

        result = get_array(mock_module)

        call_kwargs = mock_client_class.call_args[1]
        assert call_kwargs["target"] == "flasharray.example.com"
        assert call_kwargs["id_token"] == "eyJhbGciOiJSUzI1NiJ9.payload.sig"
        assert "api_token" not in call_kwargs
        assert result == mock_client

    @patch("plugins.module_utils.purefa.flasharray.Client")
    @patch("plugins.module_utils.purefa.HAS_PYPURECLIENT", True)
    @patch("plugins.module_utils.purefa.environ")
    def test_with_private_key(self, mock_environ, mock_client_class):
        """Test get_array authenticates with the private-key app flow."""
        mock_environ.get.return_value = None
        mock_module = Mock()
        mock_module.params = {
            "fa_url": "flasharray.example.com",
            "api_token": None,
            "id_token": None,
            "private_key_file": "/run/secrets/aap.pem",
            "private_key_password": "s3cret",
            "username": "automation",
            "client_id": "cid-123",
            "key_id": "kid-456",
            "issuer": "AAP",
            "disable_warnings": False,
        }
        mock_client = Mock()
        mock_client_class.return_value = mock_client

        result = get_array(mock_module)

        call_kwargs = mock_client_class.call_args[1]
        assert call_kwargs["target"] == "flasharray.example.com"
        assert call_kwargs["private_key_file"] == "/run/secrets/aap.pem"
        assert call_kwargs["private_key_password"] == "s3cret"
        assert call_kwargs["username"] == "automation"
        assert call_kwargs["client_id"] == "cid-123"
        assert call_kwargs["key_id"] == "kid-456"
        assert call_kwargs["issuer"] == "AAP"
        assert "api_token" not in call_kwargs
        assert result == mock_client

    @patch("plugins.module_utils.purefa.flasharray.Client")
    @patch("plugins.module_utils.purefa.HAS_PYPURECLIENT", True)
    @patch("plugins.module_utils.purefa.environ")
    def test_incomplete_private_key_set_fails(self, mock_environ, mock_client_class):
        """An incomplete private-key set (no username) must fail cleanly."""
        mock_module = Mock()
        mock_module.params = {
            "fa_url": "flasharray.example.com",
            "api_token": None,
            "id_token": None,
            "private_key_file": "/run/secrets/aap.pem",
            "private_key_password": None,
            "username": None,  # missing -> not a complete set
            "client_id": "cid-123",
            "key_id": "kid-456",
            "issuer": "AAP",
            "disable_warnings": False,
        }
        mock_module.fail_json.side_effect = SystemExit("fail_json called")
        mock_environ.get.return_value = None

        try:
            get_array(mock_module)
        except SystemExit:
            pass

        mock_module.fail_json.assert_called_once()
        mock_client_class.assert_not_called()


@patch("plugins.module_utils.purefa.environ")
class TestCredentialOrder:
    """The task decides the authentication mode before the environment does."""

    def test_task_id_token_beats_environment_api_token(self, mock_environ):
        mock_environ.get.side_effect = {"PUREFA_API": "env-token"}.get
        module = _module(id_token="task-jwt")

        assert get_credentials(module) == ("id_token", {"id_token": "task-jwt"})
        assert session_api_token(module) is None

    def test_task_private_key_beats_environment_tokens(self, mock_environ):
        mock_environ.get.side_effect = {
            "PUREFA_API": "env-token",
            "PUREFA_ID_TOKEN": "env-jwt",
        }.get
        module = _module(**PRIVATE_KEY_SET)

        mode, credentials = get_credentials(module)

        assert mode == "private_key_file"
        assert "api_token" not in credentials
        assert "id_token" not in credentials
        assert credentials["username"] == "automation"

    def test_private_key_set_is_completed_from_the_environment(self, mock_environ):
        mock_environ.get.side_effect = {
            "PUREFA_USERNAME": "env-user",
            "PUREFA_ISSUER": "env-issuer",
            "PUREFA_PRIVATE_KEY_PASSWORD": "env-secret",
        }.get
        module = _module(
            private_key_file="/run/secrets/aap.pem",
            client_id="cid-123",
            key_id="kid-456",
            issuer="AAP",
        )

        credentials = get_credentials(module)[1]

        assert credentials["username"] == "env-user"
        assert credentials["issuer"] == "AAP"
        assert credentials["private_key_password"] == "env-secret"

    def test_missing_private_key_members_are_named(self, mock_environ):
        mock_environ.get.return_value = None
        module = _module(private_key_file="/run/secrets/aap.pem", key_id="kid-456")

        with pytest.raises(SystemExit):
            get_credentials(module)

        message = _failure(module)
        assert "client_id, issuer, username" in message
        assert "key_id" not in message

    def test_two_modes_in_one_task_fail(self, mock_environ):
        mock_environ.get.return_value = None
        module = _module(api_token="task-token", id_token="task-jwt")

        with pytest.raises(SystemExit):
            get_credentials(module)

        assert "api_token, id_token" in _failure(module)

    def test_environment_order_without_task_options(self, mock_environ):
        mock_environ.get.side_effect = {
            "PUREFA_API": "env-token",
            "PUREFA_ID_TOKEN": "env-jwt",
        }.get
        module = _module()

        assert get_credentials(module) == ("api_token", {"api_token": "env-token"})
        assert session_api_token(module) == "env-token"

    def test_username_alone_selects_no_mode(self, mock_environ):
        """purefa_ad passes username for its own purpose."""
        mock_environ.get.side_effect = {"PUREFA_API": "env-token"}.get
        module = _module(username="ad-join-user")

        assert get_credentials(module) == ("api_token", {"api_token": "env-token"})

    def test_nothing_set(self, mock_environ):
        mock_environ.get.return_value = None

        assert get_credentials(_module()) == (None, {})


@patch("plugins.module_utils.purefa.pure_configuration")
@patch("plugins.module_utils.purefa.environ")
class TestTlsSettings:
    """Certificate verification is opt-in and travels in a Configuration."""

    def test_off_by_default(self, mock_environ, mock_configuration):
        mock_environ.get.return_value = None
        module = _module()

        assert get_tls_settings(module) == (False, None)
        assert get_tls_arguments(module) == {}
        mock_configuration.Configuration.assert_not_called()

    def test_validate_certs_uses_the_system_trust_store(
        self, mock_environ, mock_configuration
    ):
        mock_environ.get.return_value = None

        arguments = get_tls_arguments(_module(validate_certs=True))

        mock_configuration.Configuration.assert_called_once_with(ssl_ca_cert=None)
        assert arguments == {
            "configuration": mock_configuration.Configuration.return_value
        }
        assert arguments["configuration"].verify_ssl is True

    def test_ca_path_turns_verification_on(self, mock_environ, mock_configuration):
        mock_environ.get.return_value = None

        arguments = get_tls_arguments(_module(ca_path="/etc/pki/lab-ca.pem"))

        mock_configuration.Configuration.assert_called_once_with(
            ssl_ca_cert="/etc/pki/lab-ca.pem"
        )
        assert arguments["configuration"].verify_ssl is True

    def test_explicit_false_wins_over_ca_path(self, mock_environ, mock_configuration):
        mock_environ.get.return_value = None
        module = _module(validate_certs=False, ca_path="/etc/pki/lab-ca.pem")

        assert get_tls_arguments(module) == {}

    @pytest.mark.parametrize(
        "value, expected",
        [("true", True), ("1", True), ("False", False), ("no", False)],
    )
    def test_environment_switch(
        self, mock_environ, mock_configuration, value, expected
    ):
        mock_environ.get.side_effect = {"PUREFA_VALIDATE_CERTS": value}.get

        assert get_tls_settings(_module())[0] is expected

    def test_task_value_wins_over_the_environment(
        self, mock_environ, mock_configuration
    ):
        mock_environ.get.side_effect = {
            "PUREFA_VALIDATE_CERTS": "true",
            "PUREFA_CA_PATH": "/etc/pki/env-ca.pem",
        }.get

        assert get_tls_settings(_module(validate_certs=False)) == (
            False,
            "/etc/pki/env-ca.pem",
        )
        assert get_tls_settings(_module()) == (True, "/etc/pki/env-ca.pem")

    def test_unreadable_environment_value_fails(self, mock_environ, mock_configuration):
        """A typo must not switch verification off silently."""
        mock_environ.get.side_effect = {"PUREFA_VALIDATE_CERTS": "ture"}.get
        module = _module()

        with pytest.raises(SystemExit):
            get_tls_settings(module)

        assert "PUREFA_VALIDATE_CERTS" in _failure(module)

    @patch("plugins.module_utils.purefa.flasharray.Client")
    @patch("plugins.module_utils.purefa.HAS_PYPURECLIENT", True)
    def test_configuration_reaches_the_client(
        self, mock_client_class, mock_environ, mock_configuration
    ):
        mock_environ.get.return_value = None

        get_array(_module(api_token="task-token", validate_certs=True))

        call_kwargs = mock_client_class.call_args[1]
        assert (
            call_kwargs["configuration"]
            is mock_configuration.Configuration.return_value
        )
        assert "verify_ssl" not in call_kwargs
        assert "ssl_cert" not in call_kwargs

    @patch("plugins.module_utils.purefa.flasharray.Client")
    @patch("plugins.module_utils.purefa.HAS_PYPURECLIENT", True)
    def test_no_configuration_when_off(
        self, mock_client_class, mock_environ, mock_configuration
    ):
        mock_environ.get.return_value = None

        get_array(_module(api_token="task-token"))

        assert "configuration" not in mock_client_class.call_args[1]


class _TokenFileClient:
    """Stands in for the SDK client, which drops its access token in the cwd"""

    def __init__(self, **kwargs):
        self.kwargs = kwargs
        self.built_in = os.getcwd()
        with open("oauth21.0token.access_token", "w") as handle:
            handle.write("bearer-token")
        self._token_man = Mock(_access_token_file="oauth21.0token.access_token")

    def get_hardware(self):
        return None


@patch("plugins.module_utils.purefa.HAS_PYPURECLIENT", True)
@patch("plugins.module_utils.purefa.environ")
class TestTokenLoginLeavesNoFile:
    """A token login must not leave the bearer token in the working directory."""

    @patch("plugins.module_utils.purefa.flasharray.Client", new=_TokenFileClient)
    def test_id_token_login(self, mock_environ, tmp_path, monkeypatch):
        mock_environ.get.return_value = None
        monkeypatch.chdir(tmp_path)

        system = get_array(_module(id_token="task-jwt"))

        assert os.getcwd() == str(tmp_path)
        assert os.listdir(str(tmp_path)) == []
        assert system.built_in != str(tmp_path)
        assert not os.path.exists(system.built_in)
        assert system._token_man._access_token_file == os.devnull

    @patch("plugins.module_utils.purefa.flasharray.Client", new=_TokenFileClient)
    def test_relative_private_key_path_still_resolves(
        self, mock_environ, tmp_path, monkeypatch
    ):
        mock_environ.get.return_value = None
        monkeypatch.chdir(tmp_path)
        module = _module(**PRIVATE_KEY_SET)
        module.params["private_key_file"] = "keys/aap.pem"

        system = get_array(module)

        assert system.kwargs["private_key_file"] == str(tmp_path / "keys" / "aap.pem")
        assert os.listdir(str(tmp_path)) == []

    @patch("plugins.module_utils.purefa.flasharray.Client")
    def test_working_directory_restored_when_login_fails(
        self, mock_client_class, mock_environ, tmp_path, monkeypatch
    ):
        mock_environ.get.return_value = None
        monkeypatch.chdir(tmp_path)
        mock_client_class.side_effect = RuntimeError("token exchange refused")
        module = _module(id_token="task-jwt")

        with pytest.raises(SystemExit):
            get_array(module)

        assert os.getcwd() == str(tmp_path)
        assert "token exchange refused" in _failure(module)

    @patch("plugins.module_utils.purefa.tempfile.mkdtemp")
    @patch("plugins.module_utils.purefa.flasharray.Client")
    def test_api_token_login_does_not_change_directory(
        self, mock_client_class, mock_mkdtemp, mock_environ
    ):
        mock_environ.get.return_value = None

        get_array(_module(api_token="task-token"))

        mock_mkdtemp.assert_not_called()


@patch("plugins.module_utils.purefa.HAS_PYPURECLIENT", True)
@patch("plugins.module_utils.purefa.environ")
@patch("plugins.module_utils.purefa.flasharray.Client")
class TestLoginFailure:
    """An error raised while the client is built is a message, not a traceback."""

    def test_refused_login(self, mock_client_class, mock_environ):
        mock_environ.get.return_value = None
        mock_client_class.side_effect = RuntimeError(
            "Unable to list user for API token."
        )
        module = _module(api_token="wrong-token")

        with pytest.raises(SystemExit):
            get_array(module)

        message = _failure(module)
        assert message.startswith("FlashArray login to flasharray.example.com failed")
        assert "Unable to list user for API token." in message

    def test_no_common_rest_version(self, mock_client_class, mock_environ):
        mock_environ.get.return_value = None
        mock_client_class.side_effect = ValueError("No compatible REST version found")
        module = _module(api_token="task-token")

        with pytest.raises(SystemExit):
            get_array(module)

        message = _failure(module)
        assert message.startswith("FlashArray login to flasharray.example.com failed")
        assert "No compatible REST version found" in message

    def test_task_id_token_is_used_with_api_token_in_environment(
        self, mock_client_class, mock_environ
    ):
        mock_environ.get.side_effect = {"PUREFA_API": "env-token"}.get

        get_array(_module(id_token="task-jwt"))

        call_kwargs = mock_client_class.call_args[1]
        assert call_kwargs["id_token"] == "task-jwt"
        assert "api_token" not in call_kwargs


@patch("plugins.module_utils.purefa.pypureclient")
class TestSdkVersionCheck:
    """An SDK below the floor is refused with a message that names both versions."""

    @pytest.mark.parametrize("installed", ["1.88.0", "1.94.2", "1.9.0"])
    def test_older_sdk_fails(self, mock_sdk, installed):
        mock_sdk.__version__ = installed
        module = _module()

        with pytest.raises(SystemExit):
            check_sdk_version(module)

        message = _failure(module)
        assert MIN_PYPURECLIENT_VERSION in message
        assert installed in message

    @pytest.mark.parametrize("installed", ["1.95.0", "1.99.0", "1.100.0", "2.0.0rc1"])
    def test_supported_sdk_passes(self, mock_sdk, installed):
        mock_sdk.__version__ = installed
        module = _module()

        check_sdk_version(module)

        module.fail_json.assert_not_called()

    def test_unreadable_version_is_not_a_failure(self, mock_sdk):
        del mock_sdk.__version__
        module = _module()

        check_sdk_version(module)

        module.fail_json.assert_not_called()

    @patch("plugins.module_utils.purefa.flasharray.Client")
    @patch("plugins.module_utils.purefa.HAS_PYPURECLIENT", True)
    @patch("plugins.module_utils.purefa.environ")
    def test_login_is_not_attempted_with_an_old_sdk(
        self, mock_environ, mock_client_class, mock_sdk
    ):
        mock_environ.get.return_value = None
        mock_sdk.__version__ = "1.94.0"
        module = _module(api_token="task-token")

        with pytest.raises(SystemExit):
            get_array(module)

        mock_client_class.assert_not_called()

    def test_floor_matches_requirements(self, mock_sdk):
        """The enforced floor is the one requirements.txt states."""
        root = os.path.dirname(os.path.abspath(__file__))
        for _level in range(4):
            root = os.path.dirname(root)
        path = os.path.join(root, "requirements.txt")
        if not os.path.isfile(path):
            pytest.skip("requirements.txt is not in this tree")
        with open(path, encoding="utf-8") as handle:
            stated = re.findall(r"py-pure-client\s*>=\s*([0-9.]+)", handle.read())

        assert stated == [MIN_PYPURECLIENT_VERSION]
