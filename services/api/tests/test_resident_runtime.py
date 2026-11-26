"""Transport probes test process safety, not synthetic forensic model predictions."""

import gc
import sys
import time

import pytest

from services.worker.inference.resident import ResidentChannel
from services.worker.processes import ProcessFailure


def channel(script, **kwargs):
    return ResidentChannel(
        [sys.executable, "-u", "-c", script], startup_timeout=3, request_timeout=0.2, **kwargs
    )


def test_resident_protocol_reuses_process_and_gc_closes_it():
    runtime = channel(
        "import json,sys,os; print(json.dumps({'ready':True,'model':{}}),flush=True)\nfor line in sys.stdin:\n b=json.loads(line); print(json.dumps({'ok':True,'request_id':b['request_id'],'result':os.getpid()}),flush=True)"
    )
    first = runtime.request({"operation": "probe"})
    assert runtime.request({"operation": "probe"}) == first
    process = runtime.process
    del runtime
    gc.collect()
    assert process.wait(timeout=5) is not None


def test_native_hang_is_killed_with_a_hard_deadline():
    runtime = channel("import time; print('{\"ready\":true}',flush=True); input(); time.sleep(20)")
    process = runtime.process
    with pytest.raises(ProcessFailure, match="MODEL_TIMEOUT"):
        runtime.request({"operation": "probe"})
    assert process.poll() is not None


def test_resident_honors_remaining_stage_budget():
    runtime = ResidentChannel(
        [sys.executable, "-u", "-c", "import time; print('{\"ready\":true}'); input(); time.sleep(20)"],
        request_timeout=5,
    )
    process = runtime.process
    started = time.perf_counter()
    with pytest.raises(ProcessFailure, match="MODEL_TIMEOUT"):
        runtime.request({"operation": "probe"}, deadline=started + 0.1)
    assert time.perf_counter() - started < 3
    assert process.poll() is not None


@pytest.mark.parametrize(
    "response,code",
    [
        ("'garbage'", "MODEL_PROTOCOL_ERROR"),
        ("'x'*1000", "MODEL_OUTPUT_LIMIT"),
        ('\'{"ok":true,"request_id":999,"result":0}\'', "MODEL_PROTOCOL_ERROR"),
        ('\'{"ok":true,"request_id":true,"result":0}\'', "MODEL_PROTOCOL_ERROR"),
        ('\'{"ok":1,"request_id":1,"result":0}\'', "MODEL_EXECUTION_FAILED"),
    ],
)
def test_malformed_oversized_and_stale_responses_fail_closed(response, code):
    runtime = channel(
        "print('{\"ready\":true}',flush=True); input(); print(" + response + ",flush=True); input()",
        max_output=256,
    )
    process = runtime.process
    with pytest.raises(ProcessFailure, match=code):
        runtime.request({"operation": "probe"})
    assert process.poll() is not None


def test_dead_runtime_restarts_before_next_request():
    runtime = channel(
        "import sys,json,os; print('{\"ready\":true}',flush=True)\nfor line in sys.stdin:\n b=json.loads(line); print(json.dumps({'ok':True,'request_id':b['request_id'],'result':os.getpid()}),flush=True)"
    )
    try:
        original = runtime.process
        original.kill()
        original.wait(timeout=5)
        assert runtime.request({"operation": "probe"}) != original.pid
    finally:
        runtime.close()
