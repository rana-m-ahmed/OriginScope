import hashlib
import json
import sys
import threading
from dataclasses import replace
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

from services.api.app.forensic_policy import snapshot
from services.worker.forensics.metadata import inspect_metadata, tool_info
from services.worker.forensics.provenance import inspect_provenance
from services.worker.pipeline import Worker
from services.worker.processes import ProcessFailure, run_bounded

from .conftest import authorization, image_bytes, upload
from .forensic_fixtures import signed_jpeg
from .test_analysis import start


def test_real_c2pa_absent_is_completed_scan(app, tmp_path):
    image = tmp_path / "unsigned.png"
    image.write_bytes(image_bytes())
    before = image.read_bytes()
    result = inspect_provenance(image, "image/png", snapshot(app.state.settings)["c2pa"])
    assert result.presence == "ABSENT" and result.validation == "NOT_APPLICABLE"
    assert result.trust == "UNASSESSED"
    assert image.read_bytes() == before


def test_real_c2pa_trusted_untrusted_and_invalid_binding(app, tmp_path):
    asset, root = signed_jpeg()
    image = tmp_path / "signed.jpg"
    image.write_bytes(asset)
    policy = snapshot(app.state.settings)["c2pa"]
    untrusted = inspect_provenance(image, "image/jpeg", policy)
    assert (untrusted.presence, untrusted.validation, untrusted.trust) == ("PRESENT", "VALID", "UNTRUSTED")
    assert "signingCredential.untrusted" in untrusted.validation_codes
    assert untrusted.assertions[0]["actions"][0]["action"] == "c2pa.created"
    roots = tmp_path / "qa-roots.pem"
    roots.write_text(root)
    trusted_policy = snapshot(replace(app.state.settings, trust_anchors=roots))["c2pa"]
    trusted = inspect_provenance(image, "image/jpeg", trusted_policy)
    assert trusted.validation == "VALID" and trusted.trust == "TRUSTED_UNDER_POLICY"
    assert trusted.anchors_sha256 != untrusted.anchors_sha256
    modified = bytearray(asset)
    offset = modified.index(b"\xff\xdb") + 5
    modified[offset] = modified[offset] + 1 if modified[offset] < 254 else modified[offset] - 1
    image.write_bytes(modified)
    invalid = inspect_provenance(image, "image/jpeg", trusted_policy)
    assert invalid.presence == "PRESENT" and invalid.validation == "INVALID"
    assert "assertion.dataHash.mismatch" in invalid.validation_codes


def test_corrupt_manifest_is_parser_error_not_absent(app, tmp_path):
    import c2pa
    asset, _ = signed_jpeg()
    image = tmp_path / "broken-claim.jpg"
    image.write_bytes(asset.replace(b"c2pa.actions.v2", b"c2pa.actions.x2", 1))
    with pytest.raises(c2pa.C2paError):
        inspect_provenance(image, "image/jpeg", snapshot(app.state.settings)["c2pa"])


def test_remote_credentials_never_fetch_network(app, tmp_path):
    calls = []

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            calls.append(self.path)
            self.send_response(500)
            self.end_headers()

        def log_message(self, *args):
            pass

    server = HTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        asset, _ = signed_jpeg(remote_url=f"http://127.0.0.1:{server.server_port}/private-manifest")
        image = tmp_path / "remote.jpg"
        image.write_bytes(asset)
        result = inspect_provenance(image, "image/jpeg", snapshot(app.state.settings)["c2pa"])
        assert result.presence == "UNKNOWN" and result.validation == "UNSUPPORTED"
        assert result.validation_codes == ["REMOTE_MANIFEST_FETCH_DISABLED"]
        assert calls == []
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)


def test_actual_exiftool_excludes_gps_and_handles_unsafe_text(tmp_path):
    tool = tool_info()
    if not tool:
        pytest.skip("Portable ExifTool not installed; SDK tests remain real")
    image = tmp_path / "metadata.jpg"
    image.write_bytes(image_bytes("JPEG"))
    # This writes only a disposable generated fixture, never a submitted original.
    run_bounded(
        [
            tool["path"],
            "-overwrite_original",
            "-Make=<script>alert(1)</script>",
            "-Model=café camera",
            "-GPSLatitude=33.6",
            "-GPSLongitude=73.0",
            str(image),
        ]
    )
    digest = hashlib.sha256(image.read_bytes()).hexdigest()
    result = inspect_metadata(image, tool)
    assert result["fields"]["IFD0:Make"] == "<script>alert(1)</script>"
    assert not any("GPS" in key for key in result["fields"])
    assert hashlib.sha256(image.read_bytes()).hexdigest() == digest
    assert len(json.dumps(result)) < 10000


@pytest.mark.parametrize(
    "command,code",
    [
        ([sys.executable, "-c", "import time; time.sleep(10)"], "PARSER_TIMEOUT"),
        ([sys.executable, "-c", "print('x'*10000)"], "PARSER_OUTPUT_LIMIT"),
    ],
)
def test_parser_budgets(command, code):
    with pytest.raises(ProcessFailure, match=code):
        run_bounded(command, timeout=0.3, max_output=100)


def test_timeout_also_bounds_blocked_stdin_writer():
    with pytest.raises(ProcessFailure, match="PARSER_TIMEOUT"):
        run_bounded([sys.executable, "-c", "import time; time.sleep(10)"], timeout=0.3, stdin=b"x" * 1000000)


def test_policy_change_creates_distinct_immutable_analysis(app, client, tmp_path):
    asset, root = signed_jpeg()
    receipt = upload(client, asset, media="image/jpeg").json()
    first = start(client, receipt, "trust-revision-first")
    original_worker = Worker(app.state.settings, app.state.database, app.state.store)
    assert original_worker.process_one()
    roots = tmp_path / "roots.pem"
    roots.write_text(root)
    from services.api.app.analysis import create_analysis

    settings = replace(app.state.settings, trust_anchors=roots)
    second_id = create_analysis(
        app.state.database, settings, receipt["evidence_id"], receipt["access_token"], "trust-revision-second"
    )
    assert Worker(settings, app.state.database, app.state.store).process_one()
    first_result = client.get(f"/v1/analyses/{first['analysis_id']}", headers=authorization(receipt)).json()
    second_result = client.get(f"/v1/analyses/{second_id}", headers=authorization(receipt)).json()
    find = lambda r: next(f for f in r["findings"] if f["method_id"] == "c2pa-reader")
    assert find(first_result)["value"]["trust"] == "UNTRUSTED"
    assert find(second_result)["value"]["trust"] == "TRUSTED_UNDER_POLICY"
    assert first_result["config_sha256"] != second_result["config_sha256"]
