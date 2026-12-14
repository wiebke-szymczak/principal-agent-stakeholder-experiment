from otree.api import Bot, Submission, expect, cu
from . import *


class PlayerBot(Bot):
    def play_round(self):
        treatment = self.participant.vars['treatment']
        if self.round_number == 1:
            yield Submission(Introduction)
            yield Submission(Questionnaire, {f"{treatment}_q_{i}": 1 for i in range(1, 5)})

        if self.player.id_in_group == 1:
            offer = dict(principal_return_target=cu(60), agent_fixed_pay=cu(20))
            if treatment == 'incentive':
                offer['agent_bonus_fix'] = cu(20)
            if treatment == 'bonus':
                offer['agent_bonus_var_exp'] = cu(20)
            yield Submission(Offer, offer)
            yield Submission(PrincipalEffort, dict(principal_work_effort=5, principal_transfer=0))
            if treatment == 'bonus':
                yield Submission(ResultsPrincipal, dict(agent_bonus_var=cu(10)))
        else:
            yield Submission(Accept, dict(contract_accepted=True))
            yield Submission(AgentEffort, dict(agent_work_effort=6, agent_transfer=0))

        yield Submission(Results)
        paying = self.session.vars['paying_rounds']
        expect(len(paying), 5)
        expect(all(1 <= r <= C.NUM_ROUNDS for r in paying), True)
        if self.round_number not in paying:
            expect(self.player.payoff, 0)
        if self.round_number == C.NUM_ROUNDS:
            yield Submission(FinalResults)
