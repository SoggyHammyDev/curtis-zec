# AxeZEC

Umbrel app scaffold for a Zcash solo-mining stack.

## Current status

- Umbrel app packaging is in place.
- `zcashd` service wiring is in place.
- Local widget/API service is in place.
- The Equihash pool layer is still a scaffold and is not production mining software yet.

## Repository layout

- `umbrel-app.yml`: Umbrel app manifest
- `docker-compose.yml`: app services and runtime wiring
- `templates/`: generated node config and entrypoint helpers
- `app/`: local status API/UI service
- `pool/`: current pool stub and future Equihash integration point

## Install in an Umbrel app store repo

Place this directory inside your app store repository root, then reference it from the store as a normal app folder.

## Important note

This repo is a scaffold for AxeZEC. Replace `pool/stub_pool.py` with a real Equihash stratum/job service before treating it as a working solo miner.