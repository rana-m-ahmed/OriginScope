"""Locally generated QA material. Keys are ephemeral, never production credentials or real-world provenance."""

import io
import json
from datetime import UTC, datetime, timedelta

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import ExtendedKeyUsageOID, NameOID
from PIL import Image


def signed_jpeg(*, remote_url=None, source_bytes=None, source_type="trainedAlgorithmicMedia"):
    import c2pa

    now = datetime.now(UTC)
    ca_key, leaf_key = ec.generate_private_key(ec.SECP256R1()), ec.generate_private_key(ec.SECP256R1())
    ca_name = x509.Name(
        [x509.NameAttribute(NameOID.COMMON_NAME, "OriginScope QA root - NOT production trust")]
    )
    leaf_name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "OriginScope QA signer")])
    ca = (
        x509.CertificateBuilder()
        .subject_name(ca_name)
        .issuer_name(ca_name)
        .public_key(ca_key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - timedelta(days=1))
        .not_valid_after(now + timedelta(days=30))
        .add_extension(x509.BasicConstraints(ca=True, path_length=0), critical=True)
        .add_extension(x509.KeyUsage(True, False, False, False, False, True, True, None, None), critical=True)
        .add_extension(x509.SubjectKeyIdentifier.from_public_key(ca_key.public_key()), critical=False)
        .sign(ca_key, hashes.SHA256())
    )
    leaf = (
        x509.CertificateBuilder()
        .subject_name(leaf_name)
        .issuer_name(ca_name)
        .public_key(leaf_key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - timedelta(days=1))
        .not_valid_after(now + timedelta(days=7))
        .add_extension(x509.BasicConstraints(ca=False, path_length=None), critical=True)
        .add_extension(
            x509.KeyUsage(True, False, False, False, False, False, False, None, None), critical=True
        )
        .add_extension(x509.ExtendedKeyUsage([ExtendedKeyUsageOID.EMAIL_PROTECTION]), critical=False)
        .add_extension(x509.SubjectKeyIdentifier.from_public_key(leaf_key.public_key()), critical=False)
        .add_extension(
            x509.AuthorityKeyIdentifier.from_issuer_public_key(ca_key.public_key()), critical=False
        )
        .sign(ca_key, hashes.SHA256())
    )
    root_pem = ca.public_bytes(serialization.Encoding.PEM)
    chain = leaf.public_bytes(serialization.Encoding.PEM) + root_pem
    private = leaf_key.private_bytes(
        serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()
    )
    source = io.BytesIO()
    if source_bytes is None:
        Image.new("RGB", (48, 32), (110, 170, 220)).save(source, format="JPEG")
    else:
        source.write(source_bytes)
    source.seek(0)
    dest = io.BytesIO()
    policy = {
        "verify": {"verify_after_sign": False, "remote_manifest_fetch": False, "ocsp_fetch": False},
        "builder": {"thumbnail": {"enabled": False}},
    }
    definition = {
        "claim_generator_info": [{"name": "OriginScope QA"}],
        "title": "QA raster - no scene origin claim",
        "assertions": [
            {
                "label": "c2pa.actions",
                "data": {
                    "actions": [
                        {
                            "action": "c2pa.created",
                            "digitalSourceType": "http://cv.iptc.org/newscodes/digitalsourcetype/" + source_type,
                        }
                    ]
                },
            }
        ],
    }
    with (
        c2pa.Context.from_dict(policy) as context,
        c2pa.Signer.from_info(c2pa.C2paSignerInfo(c2pa.C2paSigningAlg.ES256, chain, private, None)) as signer,
        c2pa.Builder(json.dumps(definition), context=context) as builder,
    ):
        if remote_url:
            builder.set_remote_url(remote_url)
            builder.set_no_embed()
        builder.sign(signer, "image/jpeg", source, dest)
    return dest.getvalue(), root_pem.decode()


def tamper_jpeg_quantization(asset: bytes) -> bytes:
    data = bytearray(asset)
    offset = 2
    while offset + 4 < len(data):
        if data[offset] != 0xFF:
            raise ValueError("Expected JPEG segment marker")
        marker = data[offset + 1]
        if marker == 0xDB:
            position = offset + 5
            data[position] = data[position] + 1 if data[position] < 254 else data[position] - 1
            return bytes(data)
        if marker == 0xDA:
            break
        length = int.from_bytes(data[offset + 2 : offset + 4], "big")
        offset += 2 + length
    raise ValueError("No JPEG quantization segment found")
