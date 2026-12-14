# Principal-agent stakeholder experiment (oTree)

oTree app of a principal-agent game with a stakeholder externality. A principal offers a contract to an agent; the agent chooses effort and can transfer value between the principal and a real charity. It is based on the version with English instructions used at Chapman University, Orange (California), in 2023.

The app `principal_agent` implements three treatments, selected through the session configuration:

- `incentive`: contractual performance pay
- `bonus`: discretionary bonus
- `flat_wage`: fixed wage

Each session has groups of two (principal and agent) and 12 rounds. Instructions for each treatment are in `principal_agent/instructions/`.

## Payment

Amounts in the game are denominated in talers. At the start of each session, five of the 12 rounds are drawn at random; the same rounds apply to all participants of the session and determine the payoffs of Players A and B and the payment to Player C. Talers are converted at 40 talers = 1 USD (`real_world_currency_per_point = 0.025`).

## Tests

`otree test incentive 4` (likewise `bonus`, `flat_wage`) runs the bots in `principal_agent/tests.py`.

## Requirements and start

- Python 3.9 or newer and oTree 5 (`pip install -r requirements.txt`).
- Set the environment variables `OTREE_ADMIN_PASSWORD` and `OTREE_SECRET_KEY`.
- Run `otree devserver` and open the address shown.

## Citation

Please cite this software as described in `CITATION.cff`.

## License

MIT License, see `LICENSE`.
