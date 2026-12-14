import re
import subprocess
from unittest.mock import Mock

import pytest
from requests.exceptions import SSLError

from pteredactyl import support
from pteredactyl.exceptions import ModelDownloadCertificateError
from pteredactyl.regex_check_functions import is_nhs_number
from pteredactyl.regex_entities import REGEX_ENTITIES

nhs_numbers = {
    "999 000 0018": True,
    "999-000-0026": True,
    "999 000-0034": True,
    "999000 0042": True,
    "999-000 0050": True,
    "999 000 0069": True,
    "999-000-0077": True,
    "999 000-0085": True,
    "9990000093": True,
    "999-000-0107": True,
    "999 000 0000": False,
    "999-000-0140": False,
    "999 000-0280": False,
    "999-000 0310": False,
    "9990000450": False,
}


uk_postcodes = {
    "B1A 1AA": True,
    "SW1A 1AA": True,
    "AAA 1AA": False,
    "E20 1EJ": True,
    "W1A 1AA": True,
    "ABCD 123": False,
    "EC1A 1BB": True,
    "W1": False,
    "B33 8TH": True,
    "N1A 1AA": True,
    "CR2 6XH": True,
    "DN55 1PT": True,
    "E10": False,
    "SW10 9RJ": True,
    "NW1E 2BU": True,
    "SE9 6RJ": True,
    "LS111AA": True,
}

email_addresses = {
    "valid.email@gmail.com": True,
    "user.name+tag+sorting@live.com": True,
    "user@sub.yahoo.com": True,
    "user.name@company.co.uk": True,
    "firstname.lastname@business.com": True,
    "user1234@gmail.com": True,
    "user@localhost": False,
    "user@website.web": True,
    "user@.com": False,
    "user@domain": False,
    "user@exam_ple.com": False,
}


def test_is_nhs_number():
    for nhs_number, expected_match in nhs_numbers.items():
        assert is_nhs_number(nhs_number) == expected_match


def test_is_uk_postcode():
    postcode_pattern = REGEX_ENTITIES["POSTCODE"][0]
    for postcode, expected_match in uk_postcodes.items():
        assert bool(re.search(postcode_pattern, postcode)) == expected_match


def test_load_spacy_model_wraps_certificate_verification_error(monkeypatch):
    monkeypatch.setattr(support.spacy.util, "is_package", lambda _: False)
    result = subprocess.CompletedProcess(
        args=[],
        returncode=1,
        stdout="pip failed: [SSL: CERTIFICATE_VERIFY_FAILED] unable to get local issuer",
        stderr="",
    )
    run = Mock(return_value=result)
    monkeypatch.setattr(support.subprocess, "run", run)

    with pytest.raises(ModelDownloadCertificateError) as raised:
        support.load_spacy_model("en_core_web_sm")

    assert raised.value.model_name == "en_core_web_sm"
    assert isinstance(raised.value.__cause__, subprocess.CalledProcessError)
    assert r"uv pip install --python .venv\Scripts\python.exe pip-system-certs" in str(
        raised.value
    )
    run.assert_called_once_with(
        [
            support.sys.executable,
            "-m",
            "spacy",
            "download",
            "en_core_web_sm",
        ],
        capture_output=True,
        check=False,
        text=True,
    )


def test_load_transformers_recognizer_wraps_certificate_verification_error(
    monkeypatch,
):
    error = SSLError("certificate verify failed")

    class FakeRecognizer:
        def __init__(self, model_path):
            assert model_path == "example/model"
            raise error

    monkeypatch.setattr(support, "_get_config", Mock(return_value={}))
    monkeypatch.setattr(support, "TransformersRecogniser", FakeRecognizer)

    with pytest.raises(ModelDownloadCertificateError) as raised:
        support.load_transformers_recognizer("example/model")

    assert raised.value.model_name == "example/model"
    assert raised.value.__cause__ is error


def test_load_spacy_model_reraises_non_certificate_installer_failure(monkeypatch):
    monkeypatch.setattr(support.spacy.util, "is_package", lambda _: False)
    error = subprocess.CalledProcessError(
        1, ["python", "-m", "spacy", "download"], stderr="TLS handshake failed"
    )
    monkeypatch.setattr(support.subprocess, "run", Mock(return_value=error))

    with pytest.raises(subprocess.CalledProcessError) as raised:
        support.load_spacy_model("en_core_web_sm")

    assert raised.value is not error
    assert raised.value.returncode == error.returncode
    assert raised.value.stderr == error.stderr


if __name__ == "__main__":
    pytest.main([__file__])
