# Bitcoin script type

Classify a Bitcoin scriptPubKey (hex) and say whether a public key is already on-chain. The shapes follow `Solver()` in Bitcoin Core's `src/script/solver.cpp`, with a note for witness v2 (proposed P2MR in BIP-360, not an active output type).

Educational only. This is not a wallet, not financial advice, and not a full script interpreter. Python 3, standard library only. From PTS.

In-browser notes, when published: [agents.paxtechnologyservices.com/tools](https://agents.paxtechnologyservices.com/tools/?utm_source=github&utm_medium=readme&utm_campaign=btc-script-type).

## Install

```bash
curl -fsSL -o btc_script_type.py https://raw.githubusercontent.com/paxtechnologyservices/agent-blast-radius/v0.2.0/tools/btc_script_type.py
python3 btc_script_type.py --help
```

Or install from the git subdirectory:

```bash
pip install "git+https://github.com/paxtechnologyservices/agent-blast-radius.git@v0.2.0#subdirectory=tools/btc-script-type"
btc-script-type --help
```

## Usage

```bash
python3 btc_script_type.py 76a91462e907b15cbf27d5425399ebf6f0fb50ebb88f1888ac
# p2pkh  key hidden until spent

python3 btc_script_type.py --json 4104678afdb0fe5548271967f1a67130b7105cd6a828e03909a67962e0ea1f61deb649f6bc3f4cef38c4f35504e51ec112de5c384df7ba0b8d578a4c702b6bf11d5fac
python3 btc_script_type.py --file scripts.txt
```

`--file` reads one hex value per line. Blank lines and `#` comments are skipped. Use `-` for stdin. A `0x` prefix is allowed.

## Example output

```text
p2pk (uncompressed)                            PUBKEY VISIBLE
p2pkh                                          key hidden until spent
p2tr (output key is on-chain)                  PUBKEY VISIBLE
witness v2 (proposed P2MR in BIP-360; not active)  key hidden until spent
```

JSON for a single input:

```json
{
  "hex": "76a91462e907b15cbf27d5425399ebf6f0fb50ebb88f1888ac",
  "note": "key hidden until spent",
  "pubkey_onchain": false,
  "type": "p2pkh"
}
```

## Exit codes

| Code | Meaning |
| --- | --- |
| 0 | every input was classified |
| 2 | usage error |
| 3 | an input was not valid hex, or a file could not be read |

## CI usage

This repository does not ship GitHub Actions workflows. To run the tests in your own workflow:

```yaml
- name: Test Bitcoin script type
  run: python3 -m unittest discover -s tools/tests -p 'test_btc_script_type.py'
```

## Limits

- This classifies standard scriptPubKey shapes. It does not evaluate arbitrary scripts, redeem scripts, or witness stacks.
- "Key hidden until spent" means the public key is not in the output script. It can still appear on-chain later, when the output is spent.
- Witness v2 is classified as a proposed type from BIP-360. It is not an active Bitcoin output type.
- Address strings are not accepted. Pass the scriptPubKey hex.

If someone emails you a "quantum-safe wallet upgrade" or a claim link related to old coins, treat it as a scam until you have checked the official project channels. The free [Don't Get Drained](https://paxtechservices.gumroad.com/l/dont-get-drained?utm_source=github&utm_medium=readme&utm_campaign=btc-script-type) guide covers that kind of message.

## License

MIT. See the repo [LICENSE](../../LICENSE).
