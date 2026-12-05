from classify_spk import classify
V = {
 # genesis block coinbase output (real, from the chain)
 "4104678afdb0fe5548271967f1a67130b7105cd6a828e03909a67962e0ea1f61deb649f6bc3f4cef38c4f35504e51ec112de5c384df7ba0b8d578a4c702b6bf11d5fac": ("p2pk (uncompressed)", True),
 # hash160 of the genesis address 1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa
 "76a91462e907b15cbf27d5425399ebf6f0fb50ebb88f1888ac": ("p2pkh", False),
 # BIP173 vector BC1QW508D6QEJXTDG4Y5R3ZARVARY0C5XW7KV8F3T4
 "0014751e76e8199196d454941c45d1b3a323f1433bd6": ("p2wpkh", False),
 # BIP350 vector bc1p0xlxvlhemja6c4dqv22uapctqupfhlxm9h8z3k2e72q4k9hcz7vqzk5jj0
 "512079be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798": ("p2tr (output key is on-chain)", True),
 # BIP173 P2WSH vector
 "00201863143c14c5166804bd19203356da136c985678cd4d27a1b8c6329604903262": ("p2wsh", False),
 "a914" + "11"*20 + "87": ("p2sh", False),
 "5220" + "00"*32: ("witness v2 (proposed P2MR in BIP-360; not active)", False),
}
for h,(k,e) in V.items():
    assert classify(bytes.fromhex(h)) == (k,e), (h, classify(bytes.fromhex(h)))
print("ok", len(V))
