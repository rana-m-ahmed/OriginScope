# Local C2PA trust policy

The default anchor is a newly generated self-signed CA certificate whose private key was discarded. It supplies a
syntactically valid, explicit deny policy: no real publisher is deliberately trusted by default. This is necessary
because the pinned SDK rejects an empty PEM bundle. It is not a public C2PA trust list or an identity-verification service.

To use an administrator-approved local root bundle, set `ORIGINSCOPE_TRUST_ANCHORS` to an absolute PEM file path in
the API process. The public roots and their hash are frozen into each analysis config; existing analyses do not change.
Reports expose only the policy/root digest, not the PEM body. The worker uses the frozen policy, not changing defaults.

SDK verification after read and trust checks are on. Remote-manifest fetching and OCSP fetching are off; the allowed
network host list is empty. Tests use ephemeral QA roots and leaves generated in memory, never these default anchors
or production credentials. Neither trusted signatures nor unsigned files establish the factual truth of a scene.
