# Scope & Acceptance Criteria
## Goal
Implement a **MPC (Multi‑Party Computation) alternative** for the *control‑node* bounty in **UniflexAI/tinynav** that enables **offline validation** of a participant’s eligibility without exposing private data. The solution must integrate cleanly with the existing Python codebase, be fully unit‑tested, and satisfy the bounty board’s quality standards.

---
## Functional Requirements
1. **MPC Engine Wrapper**
   - Provide a thin wrapper (`tinynav/mpc.py`) exposing:
     - `initialize(parties: List[str]) -> MPCContext`
     - `run_protocol(context: MPCContext, inputs: Dict[str, Any]) -> Dict[str, Any]`
   - Use an existing pure‑Python MPC library (e.g., `mpyc`) to avoid external binaries.
2. **Offline Validation Flow**
   - Add a new function `validate_offline(candidate_id: str, proof: bytes) -> bool` that:
     - Loads the candidate’s public parameters from the repo.
     - Executes the MPC protocol locally to verify the proof.
     - Returns `True` only if the proof matches the expected result.
3. **Eligibility Check**
   - Extend `tinynav/eligibility.py` with `is_eligible(candidate_id: str) -> bool` that:
     - Calls `validate_offline`.
     - Falls back to the existing online check if offline validation fails **and** a flag `ALLOW_ONLINE_FALLBACK` is set.
4. **CLI Integration**
   - Add a sub‑command `tinynav mpc-validate <candidate_id> <proof_file>` that prints `VALID` or `INVALID` and exits with code `0`/`1`.
5. **Configuration**
   - New entries in `config.json`:
     ```json
     "mpc": {
       "enabled": true,
       "allow_online_fallback": false,
       "parties": ["control-node", "verifier"]
     }
     ```
6. **Documentation**
   - Update `README.md` with a *MPC Offline Validation* section and usage examples.
   - Add docstrings following the project’s style.

---
## Edge‑Case Handling
| Edge Case | Expected Behaviour |
|-----------|--------------------|
| Missing or corrupted proof file | Raise `FileNotFoundError` with clear message; CLI exits with code `2`.
| Candidate ID not present in the local registry | Return `False` and log a warning.
| MPC library not installed | Fail fast with an informative `ImportError` and suggest `pip install mpyc`.
| Protocol aborts due to mismatched inputs | Return `False` and capture the exception for debugging.
| Large proof (>5 MiB) | Reject early with `ValueError` to avoid memory blow‑up.
| Offline validation disabled via config | Skip MPC step and directly use the online check (if allowed).

---
## Success Metrics
- **Correctness**: 100 % of the provided test vectors (see `tests/test_mpc.py`) must pass.
- **Performance**: Offline validation of a typical proof (<1 MiB) must complete in ≤ 2 seconds on a standard CI runner.
- **Coverage**: New code must achieve ≥ 90 % line coverage (checked by `coverage run -m pytest`).
- **Zero Regression**: Existing test suite (`pytest -q`) must still pass with no new failures.
- **Documentation**: All new public functions appear in the generated Sphinx docs (if used) and the README contains a working example.

---
## Acceptance Criteria Checklist
- [ ] **MPC Wrapper** (`tinynav/mpc.py`) implemented and importable.
- [ ] **Offline validation** function returns correct boolean for all test cases.
- [ ] **Eligibility integration** respects config flags and falls back correctly.
- [ ] **CLI command** works, returns proper exit codes, and prints expected output.
- [ ] **Configuration** entries added and parsed without breaking existing config.
- [ ] **Unit tests** covering happy path, each edge case, and performance benchmark.
- [ ] **Coverage** ≥ 90 % for new modules.
- [ ] **Documentation** updated and passes linting (`ruff`/`flake8`).
- [ ] **CI** passes all existing workflows (`tests.yml`, `bounty.yml`).
- [ ] **No new security warnings** from `bandit` or similar tools.

---
## Maintainer Checklist (to be added to PR template)
- [ ] Run `ruff check .` and fix all reported issues.
- [ ] Verify `pytest -q` passes locally and in CI.
- [ ] Ensure `coverage report` shows ≥ 90 % for new files.
- [ ] Confirm `README.md` examples work end‑to‑end.
- [ ] Update `CHANGELOG.md` with a *MPC offline validation* entry.
- [ ] Tag the PR with `enhancement` and `mpc` labels.
- [ ] Add a short video/GIF demonstrating the CLI usage (optional but encouraged).
