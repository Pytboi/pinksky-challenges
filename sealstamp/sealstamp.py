"""sealstamp: Schnorr signatures over the 2048-bit MODP group of RFC 3526."""
import argparse
import hashlib
import hmac
import json
import secrets

P = int(
    "FFFFFFFFFFFFFFFFC90FDAA22168C234C4C6628B80DC1CD129024E088A67CC74"
    "020BBEA63B139B22514A08798E3404DDEF9519B3CD3A431B302B0A6DF25F1437"
    "4FE1356D6D51C245E485B576625E7EC6F44C42E9A637ED6B0BFF5CB6F406B7ED"
    "EE386BFB5A899FA5AE9F24117C4B1FE649286651ECE45B3DC2007CB8A163BF05"
    "98DA48361C55D39A69163FA8FD24CF5F83655D23DCA3AD961C62F356208552BB"
    "9ED529077096966D670C354E4ABC9804F1746C08CA18217C32905E462E36CE3B"
    "E39E772C180E86039B2783A2EC07A28FB5C55DF06F4C52C9DE2BCBF695581718"
    "3995497CEA956AE515D2261898FA051015728E5A8AACAA68FFFFFFFFFFFFFFFF", 16)
Q = (P - 1) // 2
G = 4


def challenge(r, message):
    data = r.to_bytes(256, "big") + message.encode()
    return int.from_bytes(hashlib.sha256(data).digest(), "big")


def nonce(secret, message):
    """Derived from the key and the message, so a weak random source can't hurt us."""
    key = secret.to_bytes(256, "big")
    text = " ".join(message.lower().split()).encode()
    wide = b"".join(hmac.digest(key, bytes([i]) + text, "sha512") for i in range(5))
    return int.from_bytes(wide, "big") % Q


def keypair():
    secret = secrets.randbelow(Q - 1) + 1
    return secret, pow(G, secret, P)


def sign(secret, message):
    k = nonce(secret, message)
    r = pow(G, k, P)
    return {"message": message, "r": r, "s": (k + challenge(r, message) * secret) % Q}


def verify(public, signed):
    r, s = signed["r"], signed["s"]
    return pow(G, s, P) == r * pow(public, challenge(r, signed["message"]), P) % P


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("file", help="a JSON file with one signed message or a list of them")
    ap.add_argument("--public", default="public.json")
    args = ap.parse_args()
    public = json.load(open(args.public))["public"]
    items = json.load(open(args.file))
    for item in items if isinstance(items, list) else [items]:
        print("valid  " if verify(public, item) else "INVALID", repr(item["message"]))
