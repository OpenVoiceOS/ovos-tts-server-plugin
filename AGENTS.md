# AGENTS.md

OpenVoiceOS text-to-speech plugin. It sends text to an `ovos-tts-server` over HTTP and writes the returned audio to a file.

## Map

| Path | Holds |
| :--- | :--- |
| `ovos_tts_plugin_server/__init__.py` | All the code: `PUBLIC_TTS_SERVERS`, `OVOSServerTTS`, its validator and `OVOSServerTTSConfig`. |
| `ovos_tts_plugin_server/version.py` | The version block. The release workflows write it. |
| `pyproject.toml` | Package metadata, dependencies and the two `opm.*` entry points. |
| `test/main_test.py` | Unit tests. They mock the HTTP calls. |
| `test/e2e.py` | One test against a real server on `localhost:9666`. |
| `tests.sh` | A local lint and test script. No workflow runs it. |
| `docs/` | User documentation. `docs/index.md` gives the order of the pages. |

## Setup and tests

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e '.[test]'
.venv/bin/pytest test              # build-tests.yml and coverage.yml
uvx ruff check .                   # lint.yml
python3 docs/check_examples.py     # compares the README and docs with the code
```

`e2e_tests.yml` starts a TTS server container on port 9666 and runs `pytest test/e2e.py`.

## Rules that the tests enforce

- `v2` is `true`, `verify_ssl` is `true` and `tts_timeout` is `5` when the config does not set them.
- A `host` string becomes a list. The plugin passes a `host` list in its own order.
- Without `host`, the plugin uses the public server list.
- A missing `voice` argument, or `default`, sends no `voice` parameter.
- With `v2`, a failed server gets two requests: v2, then legacy.
- When all servers fail, the plugin raises `RemoteTTSException`.

Two more tests fix exact values:

- `test_v2_property_passing` compares the legacy URL, `<host>/synthesize/<text>`.
- `test_logged_warning` compares the SSL warning text.

## CI and releases

- Open pull requests against `dev`.

Checks and releases:

- `opm-check.yml` checks that `ovos-plugin-manager` finds the plugin.
- `license_check.yml` and `pip_audit.yml` check the dependencies.
- `release_workflow.yml` publishes an alpha release when a pull request merges into `dev`. It makes none when the pull request changes only documentation, or when `allcontributors[bot]` or `pre-commit-ci[bot]` opens it. Do not edit `version.py`.
- A change to a config key, a default, a public server or an entry point needs the same change in the README and `docs/`.
