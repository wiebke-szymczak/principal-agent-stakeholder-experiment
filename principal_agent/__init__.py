import random

from otree.api import *

doc = """
The principal offers a contract to the agent, who can decide if to reject or
accept. The agent then chooses an effort level. The implementation is based on
<a href="http://www.nottingham.ac.uk/cedex/documents/papers/2006-04.pdf">
    Gaechter and Koenigstein (2006)
</a>.
"""


# based on Inscentive

class C(BaseConstants):
    NAME_IN_URL = 'principal_agent'
    PLAYERS_PER_GROUP = 2
    NUM_ROUNDS = 12
    CONVERSION_RATE = 40  # talers per USD (must match real_world_currency_per_point in settings.py)
    NUM_PAYING_ROUNDS = 5  # drawn at random once per session, the same for all participants
    BASE_PAY = cu(40)
    CHARITY_ENDOWMENT = cu(40)
    MIN_FIXED_PAYMENT = cu(0)
    MAX_FIXED_PAYMENT = cu(40)
    MIN_RETURN = cu(0)
    MAX_RETURN = cu(140)
    # """Amount principal gets if contract is rejected"""
    REJECT_PRINCIPAL_PAY = cu(0)
    REJECT_AGENT_PAY = cu(0)
    EFFORT_TO_RETURN = {1: 10, 2: 20, 3: 30, 4: 40, 5: 50, 6: 60, 7: 70, 8: 80, 9: 90, 10: 100}
    EFFORT_TO_COST = {1: 0, 2: 1, 3: 2, 4: 4, 5: 6, 6: 8, 7: 10, 8: 13, 9: 16, 10: 20}

    PRINCIPAL_ROLE = 'principal'
    AGENT_ROLE = 'agent'


def cost_from_effort(effort):
    return cu(C.EFFORT_TO_COST[effort]) * (1 if effort > 0 else 0)


def return_from_effort(effort):
    return cu(C.EFFORT_TO_RETURN[effort]) * (1 if effort > 0 else 0)


class Subsession(BaseSubsession):
    pass

class Group(BaseGroup):
    bonus_paid = models.CurrencyField()
    total_return = models.CurrencyField(
        doc="""Total return from agent's effort = [Return for single unit of
            agent's work effort] * [Agent's work effort]"""
    )
    principal_return_target = models.CurrencyField(
        min=C.MIN_RETURN,
        max=C.MAX_RETURN,
    )
    agent_fixed_pay = models.CurrencyField(
        doc="""Amount offered as fixed pay to agent""",
        min=C.MIN_FIXED_PAYMENT,
        max=C.MAX_FIXED_PAYMENT,
    )
    agent_bonus_fix = models.CurrencyField(
        doc="Amount offered as fixed pay to agent",
        min=C.MIN_FIXED_PAYMENT,
        initial=0,
    )
    agent_bonus_var_exp = models.CurrencyField(
        doc="""Amount offered as fixed pay to agent""",
        min=C.MIN_FIXED_PAYMENT,
        initial=0,
    )
    agent_bonus_var = models.CurrencyField(
        doc="""Amount offered as fixed pay to agent""",
        min=C.MIN_FIXED_PAYMENT,
        initial=0,
    )
    agent_work_effort = models.IntegerField(
        initial=1,
        choices=range(1, 10 + 1),
        doc="""Agent's work effort, [1, 10]""",
        widget=widgets.RadioSelectHorizontal,
    )
    agent_work_cost = models.CurrencyField(initial=0, doc="""Agent's cost of work effort""")
    agent_transfer = models.CurrencyField(initial=0, max=C.CHARITY_ENDOWMENT)
    principal_work_effort = models.IntegerField(
        choices=range(1, 10 + 1),
        doc="""Agent's work effort, [1, 10]""",
        widget=widgets.RadioSelectHorizontal,
    )
    principal_transfer = models.CurrencyField(initial=0, max=C.CHARITY_ENDOWMENT)
    contract_accepted = models.BooleanField(
        doc="""Whether agent accepts proposal""",
        widget=widgets.RadioSelect,
        choices=[
            [True, 'Accept'],
            [False, 'Reject'],
        ],
    )


class Player(BasePlayer):
    treatment = models.StringField()
    result = models.CurrencyField(initial=0)
    own_spillover = models.CurrencyField(initial=0)
    incentive_q_1 = models.IntegerField(
        choices=[
            [0, 'You only pay the lump-sum payment if Player B accepts the offer.'],
            [0, 'The bonus payment depends on the decisions of Player B.'],
            [1, 'The amount of the lump-sum payment depends on the decisions of Player B.'],
            [0, "Under certain circumstances, the compensation may exceed the profit."]
        ],
        verbose_name='Suppose you are Player A and are asked to make a compensation offer. Which of the following statements is false?',
        widget=widgets.RadioSelect
    )
    incentive_q_2 = models.IntegerField(
        choices=[
            [
                0,
                'If you accept the offer, you receive the lump-sum payment and your initial endowment in any case.',
            ],
            [0, 'If you do nothing, you automatically reject the offer.'],
            [0, 'If you reject the offer, you only receive your initial endowment.'],
            [
                1,
                'You receive the contractual bonus in any case, regardless of your decisions.',
            ],
        ],
        verbose_name='Suppose you are Player B and are asked whether you want to accept the compensation offer from Player A. Which of the following statements is false?',
        widget=widgets.RadioSelect,
    )
    incentive_q_3 = models.IntegerField(
        choices=[
            [0, 'You can invest between 1 and 10 units of effort.'],
            [0, 'Each unit of effort invested increases the profit of the round by 10 talers.'],
            [0, 'Units of effort become more expensive the more of them you invest.'],
            [
                1,
                'You are obliged to invest at least as many units as are needed to reach the profit target.',
            ],
        ],
        verbose_name='Suppose you are Player B and are asked how much effort you want to invest. Which of the following statements is false?',
        widget=widgets.RadioSelect,
    )
    incentive_q_4 = models.IntegerField(
        choices=[
            [
                0,
                'The profit is divided between Player A and Player B according to the agreed compensation.',
            ],
            [0, 'Player B can both increase and reduce the payoff of Player C.'],
            [
                0,
                'A positive transfer amount increases the profit and reduces the payoff of Player C.',
            ],
            [1, 'The payment to Player C is fictitious and cannot be verified.'],
        ],
        verbose_name='Which of the following statements is false?',
        widget=widgets.RadioSelect,
    )

    bonus_q_1 = models.IntegerField(
        choices=[
            [
                1,
                'You pay the lump-sum payment in any case, even if Player B does not accept the offer.',
            ],
            [
                0,
                'You can adjust the voluntary bonus once the result of the round is known.',
            ],
            [
                0,
                'Under certain circumstances, the compensation may exceed the profit.',
            ],
            [
                0,
                'The voluntary bonus is paid in any case if the profit target is reached.',
            ],
        ],
        verbose_name='Suppose you are Player A and are asked to make a compensation offer. Which of the following statements is false?',
        widget=widgets.RadioSelect,
    )
    bonus_q_2 = models.IntegerField(
        choices=[
            [
                0,
                'If you accept the offer, you receive the lump-sum payment and your initial endowment in any case.',
            ],
            [0, 'If you do nothing, you automatically reject the offer.'],
            [0, 'If you reject the offer, you only receive your initial endowment.'],
            [
                1,
                'You receive the bonus announced in the offer in any case, regardless of your decisions.',
            ],
        ],
        verbose_name='Suppose you are Player B and are asked whether you want to accept the compensation offer from Player A. Which of the following statements is false?',
        widget=widgets.RadioSelect,
    )
    bonus_q_3 = models.IntegerField(
        choices=[
            [
                0,
                'You can freely choose how many of the available units of effort you invest.',
            ],
            [0, 'Each unit of effort invested increases the profit of the round by 10 talers.'],
            [0, 'Units of effort become more expensive the more of them you invest.'],
            [
                1,
                'You are obliged to invest at least as many units as are needed to reach the profit target.',
            ],
        ],
        verbose_name='Suppose you are Player B and are asked how much effort you want to invest. Which of the following statements is false?',
        widget=widgets.RadioSelect,
    )
    bonus_q_4 = models.IntegerField(
        choices=[
            [
                0,
                'The profit is divided between Player A and Player B according to the agreed compensation.',
            ],
            [0, 'Player B can both increase and reduce the payoff of Player C.'],
            [
                0,
                'A positive transfer amount increases the profit and reduces the payoff of Player C.',
            ],
            [1, 'The payment to Player C is fictitious and cannot be verified.'],
        ],
        verbose_name='Which of the following statements is false?',
        widget=widgets.RadioSelect,
    )
    flat_wage_q_1 = models.IntegerField(
        choices=[
            [0, 'You only pay the lump-sum payment if Player B accepts the offer.'],
            [0, 'The lump-sum payment can at most equal the profit target.'],
            [
                1,
                'The amount of the lump-sum payment depends on the effort and transfer decisions of Player B.',
            ],
            [
                0,
                'Under certain circumstances, the compensation may exceed the profit.',
            ],
        ],
        verbose_name='Suppose you are Player A and are asked to make a compensation offer. Which of the following statements is false?',
        widget=widgets.RadioSelect,
    )
    flat_wage_q_2 = models.IntegerField(
        choices=[
            [
                0,
                'If you accept the offer, you receive the lump-sum payment and your initial endowment in any case.',
            ],
            [0, 'If you do nothing, you automatically reject the offer.'],
            [0, 'If you reject the offer, you only receive your initial endowment.'],
            [1, 'The profit target is binding.'],
        ],
        verbose_name='Suppose you are Player B and are asked whether you want to accept the compensation offer from Player A. Which of the following statements is false?',
        widget=widgets.RadioSelect,
    )
    flat_wage_q_3 = models.IntegerField(
        choices=[
            [0, 'You can invest between 1 and 10 units of effort.'],
            [0, 'Each unit of effort invested increases the profit of the round by 10 talers.'],
            [1, 'Units of effort become cheaper the more of them you invest.'],
            [
                0,
                'A positive transfer amount increases the profit and reduces the payoff of Player C.',
            ],
        ],
        verbose_name='Suppose you are Player B and are asked for your decisions on effort and transfer amount. Which of the following statements is false?',
        widget=widgets.RadioSelect,
    )
    flat_wage_q_4 = models.IntegerField(
        choices=[
            [
                0,
                'The profit is divided between Player A and Player B according to the agreed compensation.',
            ],
            [0, 'Player B can both increase and reduce the payoff of Player C.'],
            [
                1,
                'The participants in the session cannot decide who will receive the payments for Player C.',
            ],
            [
                0,
                'The payout from the main experiment is based on five randomly selected rounds.',
            ],
        ],
        verbose_name='Which of the following statements is false?',
        widget=widgets.RadioSelect,
    )


# FUNCTIONS
def creating_session(subsession: Subsession):
    subsession.group_randomly(fixed_id_in_group=True)

    if subsession.round_number == 1:
        session = subsession.session
        session.vars['paying_rounds'] = sorted(
            random.sample(range(1, C.NUM_ROUNDS + 1), C.NUM_PAYING_ROUNDS)
        )
        for player in subsession.get_players():
            participant = player.participant
            # bonus, incentive, flat_wage
            participant.vars['treatment'] = subsession.session.config['treatment']
            player.treatment = subsession.session.config['treatment']

def set_bonus(group: Group):
    principal = group.get_player_by_role(C.PRINCIPAL_ROLE)
    agent = group.get_player_by_role(C.AGENT_ROLE)
    principal.result += group.agent_bonus_var * (-1)
    agent.result += group.agent_bonus_var



def set_payoffs(group: Group):
    principal = group.get_player_by_role(C.PRINCIPAL_ROLE)
    agent = group.get_player_by_role(C.AGENT_ROLE)
    treatment = principal.participant.vars['treatment'] or 0
    total_return = group.field_maybe_none('total_return') or 0
    group.bonus_paid = bool(total_return >= group.principal_return_target) * group.agent_bonus_fix

    # def bonus_paid(self):
    #     return bool(self.total_return >= self.principal_return_target)*self.agent_bonus_fix
    if not group.contract_accepted:
        principal.result = C.REJECT_PRINCIPAL_PAY
        agent.result = C.REJECT_AGENT_PAY
    else:
            group.agent_work_cost = cost_from_effort(group.agent_work_effort)
            group.total_return = return_from_effort(group.agent_work_effort) + group.agent_transfer
            within_target = bool(group.total_return >= group.principal_return_target)
            money_to_agent = (
                        group.agent_fixed_pay + group.agent_bonus_fix * within_target + group.agent_bonus_var
            )
            agent.result = money_to_agent - group.agent_work_cost
            if agent.result < 0: # edited: prevent payoff to be negative
                agent.result = 0
            principal.result = group.total_return - money_to_agent

    principal.result += C.BASE_PAY
    agent.result += C.BASE_PAY

def role(player: Player):
    if player.id_in_group == 1:
        return 'principal'
    if player.id_in_group == 2:
        return 'agent'


# PAGES
class Introduction(Page):
    @staticmethod
    def is_displayed(player: Player):
        return player.round_number == 1

    def vars_for_template(player: Player):
        return {
            'instruction_template': f"principal_agent/instructions/{player.participant.vars['treatment']}.html"
        }

class Questionnaire(Page):


    @staticmethod
    def is_displayed(player: Player):
        return player.round_number == 1

    timeout_seconds = 5 * 60

    def vars_for_template(player: Player):
        return {
            'instruction_template': f"principal_agent/instructions/{player.participant.vars['treatment']}.html"
        }

    form_model = 'player'
    def get_form_fields(player):
        treatment = player.participant.vars['treatment']
        form_fields = ['q_1', 'q_2', 'q_3', 'q_4']

        treatment_form_fields = [f"{treatment}_{f}" for f in form_fields]
        return treatment_form_fields

    @staticmethod
    def error_message(player: Player, values):
        treatment = player.participant.vars['treatment']

        if values[f"{treatment}_q_1"] + values[f"{treatment}_q_2"] + values[f"{treatment}_q_3"] + values[f"{treatment}_q_4"] != 4:
            return 'One or more answers are not correct.'


class Offer(Page):
    @staticmethod
    def is_displayed(player: Player):
        return role(player) == 'principal'

    form_model = 'group'

    @staticmethod
    def vars_for_template(player: Player):
            return {
                'treatment': player.participant.vars['treatment'],
                'instruction_template': f"principal_agent/instructions/{player.participant.vars['treatment']}.html"
            }

    def get_form_fields(player):
        treatment = player.participant.vars['treatment']
        if treatment == 'incentive':
            return ['principal_return_target', 'agent_fixed_pay', 'agent_bonus_fix']
        if treatment == 'bonus':
            return ['principal_return_target', 'agent_fixed_pay', 'agent_bonus_var_exp']
        if treatment == "flat_wage":
            return ['principal_return_target', 'agent_fixed_pay']

    @staticmethod
    def error_message(player: Player, values):
        treatment = player.participant.vars['treatment']
        if treatment == 'incentive':
            if values["agent_bonus_fix"] > values["principal_return_target"]:
                return 'The sum of your announced bonus payments exceeds the profit target.'
        if treatment == 'bonus':
            if values["agent_bonus_var_exp"] > values["principal_return_target"]:
                return 'The sum of your announced bonus payments exceeds the profit target.'
        if treatment == "flat_wage":
            if values["agent_fixed_pay"] > values["principal_return_target"]:
                return 'The lump-sum payment to Player B exceeds the profit target.'

    timeout_seconds = 60

    def before_next_page(player, timeout_happened):
        treatment = player.participant.vars['treatment']
        group = player.group
        if timeout_happened:
            if treatment == 'incentive':
                    group.principal_return_target = 0
                    group.agent_fixed_pay = 0
                    group.agent_bonus_fix = 0
            if treatment == 'bonus':
                    group.principal_return_target = 0
                    group.agent_fixed_pay= 0
                    group.agent_bonus_var_exp= 0
            if treatment == "flat_wage":
                    group.principal_return_target = 0
                    group.agent_fixed_pay = 0





class OfferWaitPage(WaitPage):
    @staticmethod
    def vars_for_template(player: Player):
        if role(player) == 'agent':
            body_text = "You are Player B. Player A will make you an offer shortly."
        else:
            body_text = "Player B will respond shortly."
        return {'body_text': body_text}


class Accept(Page):
    @staticmethod
    def is_displayed(player: Player):
        return role(player) == 'agent'

    form_model = 'group'
    form_fields = ['contract_accepted']
    timeout_seconds = 30
    timeout_submission = {
        'contract_accepted': False,
    }
    def vars_for_template(player: Player):
            return {
                'treatment': player.participant.vars['treatment'],
                'instruction_template': f"principal_agent/instructions/{player.participant.vars['treatment']}.html"
    }





class AgentEffort(Page):
    @staticmethod
    def is_displayed(player: Player):
        return role(player) == 'agent' and player.group.contract_accepted == True

    form_model = 'group'
    form_fields = ['agent_work_effort', 'agent_transfer']
    timeout_seconds = 60
    timeout_submission = {
        'agent_work_effort': 1,
        'agent_transfer': 0,
    }

    @staticmethod
    def error_message(player: Player, values):
        if 10 * values["agent_work_effort"] < (-1) * values["agent_transfer"]:
            return 'Your transfer to Player C exceeds the profit you generate with the chosen effort.'

    @staticmethod
    def vars_for_template(player: Player):
            return {
                'treatment': player.participant.vars['treatment'],
                'instruction_template': f"principal_agent/instructions/{player.participant.vars['treatment']}.html"
            }



class PrincipalEffort(Page):
    @staticmethod
    def is_displayed(player: Player):
        return role(player) == 'principal' and player.group.contract_accepted == True

    form_model = 'group'
    form_fields = ['principal_work_effort', 'principal_transfer']

    @staticmethod
    def error_message(player: Player, values):
        if 10 * values["principal_work_effort"] < values["principal_transfer"]:
            return 'Your transfer to Player C would exceed the profit you would generate with the chosen effort.'

    timeout_seconds = 60
    timeout_submission = {
        'principal_work_effort': 1,
        'principal_transfer': 0,
    }

    def vars_for_template(player: Player):
            return {
                'instruction_template': f"principal_agent/instructions/{player.participant.vars['treatment']}.html"
    }

class ResultsWaitPage(WaitPage):
    @staticmethod
    def after_all_players_arrive(group: Group):
        set_payoffs(group)


class Results(Page):
    timeout_seconds = 15

    @staticmethod
    def vars_for_template(player: Player):
        is_paid = player.round_number in player.session.vars['paying_rounds']
        player.payoff = player.result if is_paid else cu(0)  # in talers; converted via real_world_currency_per_point
        player.own_spillover = is_paid * (40 - player.group.agent_transfer)
        return {
            'received': player.result - C.BASE_PAY,
            'effort_cost': cost_from_effort(player.group.agent_work_effort),
            'treatment': player.participant.vars['treatment'],
            'instruction_template': f"principal_agent/instructions/{player.participant.vars['treatment']}.html"
        }



class FinalResults(Page):
    @staticmethod
    def is_displayed(player: Player):
        return player.round_number == C.NUM_ROUNDS

    @staticmethod
    def vars_for_template(player: Player):
        total_spillover = 0.5 * sum(p.own_spillover for p in player.in_all_rounds())
        player.participant.vars['total_spillover'] = round(float(total_spillover/C.CONVERSION_RATE),2)

        return {
             'total_spillover': player.participant.vars['total_spillover'],
             'payoff': player.participant.payoff_in_real_world_currency(),
             'paying_rounds': ', '.join(str(r) for r in player.session.vars['paying_rounds']),
        }



class ResultsPrincipal(Page):
    @staticmethod
    def is_displayed(player: Player):
        return role(player) == 'principal' and player.group.contract_accepted == True and player.participant.vars['treatment'] == "bonus"

    timeout_seconds = 30
    form_model = 'group'

    @staticmethod
    def get_form_fields(player: Player):
        if player.group.contract_accepted == True:
            return ['agent_bonus_var']

    @staticmethod
    def vars_for_template(player: Player):
        return {
            'received': player.result - C.BASE_PAY,
            'instruction_template': f"principal_agent/instructions/{player.participant.vars['treatment']}.html"
        }

    @staticmethod
    def before_next_page(player: Player, timeout_happened):
        set_bonus(player.group)


class BonusWaitPage(WaitPage):
    def is_displayed(player: Player):
        return player.participant.vars['treatment'] == "bonus"
    @staticmethod
    def vars_for_template(player: Player):
        if role(player) == 'agent':
            body_text = "Player A is currently deciding on the amount of your bonus."
        else:
            body_text = "Player B will respond shortly."
        return {'body_text': body_text}

page_sequence = [
    Introduction,
    Questionnaire,
    Offer,
    OfferWaitPage,
    Accept,
    OfferWaitPage,
    PrincipalEffort,
    AgentEffort,
    ResultsWaitPage,
    ResultsPrincipal,
    BonusWaitPage,
    Results,
    FinalResults,
]
