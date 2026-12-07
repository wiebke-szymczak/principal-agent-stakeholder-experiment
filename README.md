# Principal-agent stakeholder experiment (oTree)

oTree app of a principal-agent game with a stakeholder externality. A principal offers a contract to an agent; the agent chooses effort and can transfer value between the principal and a real charity. This is the version run with English instructions at Chapman University, Orange (California), in 2023.

The app `principal_agent` implements three treatments, selected through the session configuration:

- `incentive`: contractual performance pay
- `bonus`: discretionary bonus
- `flat_wage`: fixed wage

Each session has groups of two (principal and agent) and 12 rounds. Instructions for each treatment are in `principal_agent/instructions/`.

## Requirements and start

- Python 3.9 or newer and oTree 5 (`pip install -r requirements.txt`).
- Set the environment variables `OTREE_ADMIN_PASSWORD` and `OTREE_SECRET_KEY`.
- Run `otree devserver` and open the address shown.

## Citation

Please cite this software as described in `CITATION.cff`.

## License

MIT License, see `LICENSE`.
