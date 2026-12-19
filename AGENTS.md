# nvda-addon-testkit

Python test kit that drives a real NVDA screen reader from pytest through an RPC "spy" add-on, for testing NVDA add-ons. Human contributors: see [`.github/CONTRIBUTING.md`](.github/CONTRIBUTING.md).

# Layout
- `src/nvda_testkit/`: the host side (client, RPC client, process control, provisioning, DSL in `dsl/`, namespaces in `namespaces/`).
- `spy/globalPlugins/nvda_testkit_spy/`: the add-on that runs inside NVDA. Run `python tools/build_spy.py` after any change under `spy/`.
- `tests/`: host and spy unit tests against `tests/fake_nvda.py`; `tests_spy/`: spy tests; `tests_e2e/`: real NVDA, Windows only, serial.
- Docs: Antora pages in `docs/modules/ROOT/pages`.

# Verification
- `ruff check .`, `ruff format --check .`, `pytest -n auto`.
- Never edit a test to make it pass.

# Python Standards
- `tests/fake_nvda.py` mirrors the real spy's contract: the same `exec()` namespace semantics, the same error wrapping and the same ordering of `exec_in_nvda_nowait` work. A change to the spy's contract changes the fake and its contract test in the same PR.
- Catch the narrowest error: transport failures raise `ConnectionLost`, and code that expects a restart suppresses only that.
- Every wait has a budget, and each step gets only the time left in it; timeout messages report the scaled timeout actually used.
- Validate RPC values and settings at the boundary (`SettingsError` for bad settings; timeouts finite and above zero) and check Win32 call results (`SendInput`) before reporting success. Declare `argtypes` and `restype` for every `ctypes` call.
- The spy server is a security boundary: create the handshake file with mode `0600` at creation, bound unauthorised reads by size and time, and allow redirects only to `https` NV Access hosts.
- `...` bodies of `Protocol` members and `@overload` stubs are intended; leave them when a code-quality check flags them.

# Docs
- Docs claims match the code: name the platform a guarantee holds on (owner-only files hold on POSIX only), list every public error in `errors.adoc`, and keep version ranges and example steps identical across pages.
- README and docs examples end with the assertion the guide recommends (`nvda.should_have_no_errors()`).

# Git
- PR titles: short imperative subject with a `fix:` / `feat:` / `ci:` / `chore:` / `docs:` prefix, ending in the issue id (`(#12)`) or `NO_ISSUE`.
- Name branches `<type>/<issue>_<snake_case_description>` (`<issue>` is the bare number, e.g. `116`), or `<type>/NO_ISSUE_<snake_case_description>` when no issue exists.
- Keep pre-existing issues unrelated to the assigned issue out of the change; file an issue for them instead.
- Releases go through `prepare-release.yaml`; never tag by hand. See "Cutting a release" in `.github/CONTRIBUTING.md`.

# Org rules
These hold in every ZirekHQ repository. The reasons are in the [decision records](https://github.com/ZirekHQ/.github/blob/main/docs/decisions/README.md); the full list is [`ZirekHQ/.github/AGENTS.md`](https://github.com/ZirekHQ/.github/blob/main/AGENTS.md). If a rule here and a rule above disagree, open an issue in `ZirekHQ/.github` instead of choosing one.
- Nothing derived from eSpeak NG outside espeak-ng-oxide and the current Kurmanji data in eDeng's `edeng-kmr`: no code, data files, rules or recorded output.
- espeak-ng-oxide is a bridge for languages eDeng lacks: only dengjen's `espeak` feature reaches it, App Store builds leave it out, and it retires one language at a time.
- Text-to-phoneme rules, lexicons and normalization belong in eDeng. dengjen picks a language's phonemizer only in `dengjen-phonemizer`.
- eDeng is MPL-2.0 (`edeng-kmr` GPL until the clean pack). App Store builds use only permissive or MPL-2.0 dependencies.
- Every language data file names its real source and licence.
- A language moves to eDeng only with voices trained on its sound set.
- Each feature has one owning repository; check the [ownership table](https://github.com/ZirekHQ/.github/blob/main/docs/architecture.md#who-owns-what) before adding one.
