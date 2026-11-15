# Forensic SDK status

Pillow container decoding, orientation-aware sanitized previews and hash custody are integrated and tested.
ExifTool and official c2pa-python Reader/trust-anchor validation are not yet integrated. Their stage states are
UNSUPPORTED with explicit reason codes. No manifest scan is claimed, so no ABSENT/VALID/TRUSTED result is returned.

Next: add bounded isolated ExifTool extraction with GPS default redaction; integrate official C2PA Reader with remote
manifest fetching disabled; acquire/generate licensed trusted/untrusted/tampered/absent fixtures; verify the complete
presence/binding/trust truth table. Only then admit the corresponding findings to assessment/report templates.
