# Original input snapshots

For exact E1–E3 reproduction, copy the complete `inputs/` directory from `OntoRAG_Pilot_20261127.zip` into this directory. Do not substitute invented labels or data. The full archive contains the original `original_generate.py` required for `audit_router.py`.

The standalone `python replay_router_extract.py` replays the E4 finite-state contract using the extracted unchanged legacy router function. It records the extract hash rather than misrepresenting it as the original full generator hash. Original pilot output and replay output are separate files.
