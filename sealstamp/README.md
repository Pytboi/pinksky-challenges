# sealstamp

Signatures for release notes, with a well-known group and no random numbers to get wrong.

```
python3 sealstamp.py samples.json
```

`samples.json` holds messages signed with a private key that was thrown away. `public.json` is its public key.

Goal: make a signature for the exact message `ship it, signed by nobody` that `sealstamp.py` calls valid. Send the signature, how you made it, and how to fix the library.
