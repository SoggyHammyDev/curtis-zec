# AxeZEC Local Notes

- `docker-compose.yml` follows the Umbrel packaging pattern used by `willitmod-btc`, but swaps in `zcashd` and local Python services for the app and pool scaffold.
- `templates/zcash.conf.template` is the current source of truth for generated node config.
- `app/server.py` provides `/api/about`, `/api/widget/sync`, `/api/widget/pool`, and `/api/status` so the Umbrel app can boot without the private AxeBTC UI image.
- `pool/stub_pool.py` is not a mining pool. It only writes persistent state to `/data/ui/state/axezec_pool_state.json` and keeps the compose wiring stable.
- `umbrel-app.yml` still uses a placeholder icon URL and should be updated once AxeZEC assets are published.
- The next substantive step is replacing `pool/stub_pool.py` with a real Equihash stratum/job service that consumes `getblocktemplate` and submits solved blocks with `submitblock`.