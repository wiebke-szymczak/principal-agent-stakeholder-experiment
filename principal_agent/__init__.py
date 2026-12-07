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
    CONVERSION_RATE = 40
    PAYING_ROUNDS = (2, 4, 9, 11, 13)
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
            [True, 'Annehmen'],
            [False, 'Ablehnen'],
        ],
    )


class Player(BasePlayer):
    treatment = models.StringField()
    result = models.CurrencyField(initial=0)
    own_spillover = models.CurrencyField(initial=0)
    incentive_q_1 = models.IntegerField(
        choices=[
            [0, 'Die Pauschalzahlung zahlen Sie nur, wenn Spieler B das Angebot annimmt.'],
            [0, 'Die Bonuszahlung ist abhängig von den Entscheidungen von Spieler B.'],
            [1, 'Die Höhe der Pauschalzahlung hängt von den Entscheidungen von Spieler B ab.'],
            [0, "Unter bestimmten Umständen ist es möglich, dass die Vergütung den Gewinn übersteigt."]
        ],
        verbose_name='Angenommen Sie sind Spieler A und werden aufgefordert, ein Vergütungsangebot zu erstellen. Welche der Aussagen ist falsch?',
        widget=widgets.RadioSelect
    )
    incentive_q_2 = models.IntegerField(
        choices=[
            [
                0,
                'Wenn Sie das Angebot annehmen, erhalten Sie in jedem Fall die Pauschalzahlung sowie Ihre Anfangsausstattung.',
            ],
            [0, 'Wenn Sie nichts tun, lehnen Sie das Angebot automatisch ab.'],
            [0, 'Wenn Sie das Angebot ablehnen, erhalten Sie lediglich Ihre Anfangsausstattung.'],
            [
                1,
                'Sie erhalten die vertragliche Bonuszahlung in jedem Fall, unabhängig von Ihren Entscheidungen.',
            ],
        ],
        verbose_name='Angenommen Sie sind Spieler B und werden gefragt, ob Sie das Vergütungsangebot von Spieler A annehmen wollen. Welche der Aussagen ist falsch?',
        widget=widgets.RadioSelect,
    )
    incentive_q_3 = models.IntegerField(
        choices=[
            [0, 'Sie können zwischen 1 und 10 Einheiten Aufwand investieren.'],
            [0, 'Jede eingesetzte Einheit erhöht den Gewinn der Runde um 10 Taler.'],
            [0, 'Die Aufwandseinheiten werden teurer je mehr Sie davon investieren.'],
            [
                1,
                'Sie sind verpflichtet mindestens so viele Einheiten einsetzen, wie nötig sind, um das Gewinnziel zu erreichen.',
            ],
        ],
        verbose_name='Angenommen Sie sind Spieler B und werden gefragt, wie viel Aufwand Sie investieren möchten. Welche der Aussagen ist falsch?',
        widget=widgets.RadioSelect,
    )
    incentive_q_4 = models.IntegerField(
        choices=[
            [
                0,
                'Der Gewinn wird je nach vereinbarter Vergütung zwischen Spieler A und Spieler B verteilt.',
            ],
            [0, 'Spieler B kann das Ergebnis von Spieler C sowohl erhöhen als auch reduzieren.'],
            [
                0,
                'Ein positiver Transferbetrag erhöht den Gewinn und reduziert die Auszahlung von Spieler C.',
            ],
            [1, 'Die Zahlung an Spieler C ist fiktiv und kann nicht nachgeprüft werden.'],
        ],
        verbose_name='Welche der folgenden Aussagen ist falsch?',
        widget=widgets.RadioSelect,
    )

    bonus_q_1 = models.IntegerField(
        choices=[
            [
                1,
                'Die Pauschalzahlung zahlen Sie in jedem Fall, auch wenn Spieler B das Angebot nicht annimmt.',
            ],
            [
                0,
                'Die freiwillige Bonuszahlung können Sie noch einmal anpassen, nachdem das Rundenergebnis bekannt ist.',
            ],
            [
                0,
                'Unter bestimmten Umständen ist es möglich, dass die Vergütung den Gewinn übersteigt.',
            ],
            [
                0,
                'Die freiwillige Bonuszahlung wird auf jeden Fall gezahlt, wenn das Gewinnziel erreicht wird.',
            ],
        ],
        verbose_name='Angenommen Sie sind Spieler A und werden aufgefordert, ein Vergütungsangebot zu erstellen. Welche der Aussagen ist falsch?',
        widget=widgets.RadioSelect,
    )
    bonus_q_2 = models.IntegerField(
        choices=[
            [
                0,
                'Wenn Sie das Angebot annehmen, erhalten Sie in jedem Fall die Pauschalzahlung sowie Ihre Anfangsausstattung.',
            ],
            [0, 'Wenn Sie nichts tun, lehnen Sie das Angebot automatisch ab.'],
            [0, 'Wenn Sie das Angebot ablehnen, erhalten Sie lediglich Ihre Anfangsausstattung.'],
            [
                1,
                'Sie erhalten die im Angebot angekündigte Bonuszahlung in jedem Fall, unabhängig von Ihren Entscheidungen.',
            ],
        ],
        verbose_name='Angenommen Sie sind Spieler B und werden gefragt, ob Sie das Vergütungsangebot von Spieler A annehmen wollen. Welche der Aussagen ist falsch?',
        widget=widgets.RadioSelect,
    )
    bonus_q_3 = models.IntegerField(
        choices=[
            [
                0,
                'Sie können frei wählen, wie viele der verfügbaren Aufwandseinheiten Sie investieren.',
            ],
            [0, 'Jede eingesetzte Einheit erhöht den Gewinn der Runde um 10 Taler.'],
            [0, 'Die Aufwandseinheiten werden teurer je mehr Sie davon investieren.'],
            [
                1,
                'Sie sind verpflichtet mindestens so viele Einheiten einsetzen, wie nötig sind, um das Gewinnziel zu erreichen.',
            ],
        ],
        verbose_name='Angenommen Sie sind Spieler B und werden gefragt, wie viel Aufwand Sie investieren möchten. Welche der Aussagen ist falsch?',
        widget=widgets.RadioSelect,
    )
    bonus_q_4 = models.IntegerField(
        choices=[
            [
                0,
                'Der Gewinn wird je nach vereinbarter Vergütung zwischen Spieler A und Spieler B verteilt.',
            ],
            [0, 'Spieler B kann das Ergebnis von Spieler C sowohl erhöhen als auch reduzieren.'],
            [
                0,
                'Ein positiver Transferbetrag erhöht den Gewinn und reduziert die Auszahlung von Spieler C.',
            ],
            [1, 'Die Zahlung an Spieler C ist fiktiv und kann nicht nachgeprüft werden.'],
        ],
        verbose_name='Welche der folgenden Aussagen ist falsch?',
        widget=widgets.RadioSelect,
    )
    flat_wage_q_1 = models.IntegerField(
        choices=[
            [0, 'Die Pauschalzahlung zahlen Sie nur, wenn Spieler B das Angebot annimmt.'],
            [0, 'Die Pauschalzahlung kann höchstens dem Gewinnziel entsprechen.'],
            [
                1,
                'Die Höhe der Pauschalzahlung hängt von den Entscheidungen zu Aufwand und Transfer von Spieler B ab.',
            ],
            [
                0,
                'Unter bestimmten Umständen ist es möglich, dass die Vergütung den Gewinn übersteigt.',
            ],
        ],
        verbose_name='Angenommen Sie sind Spieler A und werden aufgefordert, ein Vergütungsangebot zu erstellen. Welche der Aussagen ist falsch?',
        widget=widgets.RadioSelect,
    )
    flat_wage_q_2 = models.IntegerField(
        choices=[
            [
                0,
                'Wenn Sie das Angebot annehmen, erhalten Sie in jedem Fall die Pauschalzahlung sowie Ihre Anfangsausstattung.',
            ],
            [0, 'Wenn Sie nichts tun, lehnen Sie das Angebot automatisch ab.'],
            [0, 'Wenn Sie das Angebot ablehnen, erhalten Sie lediglich Ihre Anfangsausstattung.'],
            [1, 'Das Gewinnziel ist verpflichtend.'],
        ],
        verbose_name='Angenommen Sie sind Spieler B und werden gefragt, ob Sie das Vergütungsangebot von Spieler A annehmen wollen. Welche der Aussagen ist falsch?',
        widget=widgets.RadioSelect,
    )
    flat_wage_q_3 = models.IntegerField(
        choices=[
            [0, 'Sie können zwischen 1 und 10 Einheiten Aufwand investieren.'],
            [0, 'Jede eingesetzte Einheit erhöht den Gewinn der Runde um 10 Taler.'],
            [1, 'Die Aufwandseinheiten werden günstiger je mehr Sie davon investieren.'],
            [
                0,
                'Ein positiver Transferbetrag erhöht den Gewinn und reduziert die Auszahlung von Spieler C.',
            ],
        ],
        verbose_name='Angenommen Sie sind Spieler B und werden nach Ihren Entscheidungen zu Aufwand und Transferbetrag gefragt. Welche der Aussagen ist falsch?',
        widget=widgets.RadioSelect,
    )
    flat_wage_q_4 = models.IntegerField(
        choices=[
            [
                0,
                'Der Gewinn wird je nach vereinbarter Vergütung zwischen Spieler A und Spieler B verteilt.',
            ],
            [0, 'Spieler B kann das Ergebnis von Spieler C sowohl erhöhen als auch reduzieren.'],
            [
                1,
                'Die Teilnehmer der Session können nicht entscheiden, an wen die Zahlungen für Spieler C gehen werden.',
            ],
            [
                0,
                'Die Auszahlung aus dem Hauptexperiment basiert auf fünf zufällig ausgewählten Runden.',
            ],
        ],
        verbose_name='Welche der folgenden Aussagen ist falsch?',
        widget=widgets.RadioSelect,
    )


# FUNCTIONS
def creating_session(subsession: Subsession):
    subsession.group_randomly(fixed_id_in_group=True)

    if subsession.round_number == 1:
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
            return 'Eine oder mehrere Antworten sind nicht korrekt.'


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
                return 'Die Summe Ihrer angekündigten Bonuszahlungen übersteigt den erwarteten Gewinn.'
        if treatment == 'bonus':
            if values["agent_bonus_var_exp"] > values["principal_return_target"]:
                return 'Die Summe Ihrer angekündigten Bonuszahlungen übersteigt den erwarteten Gewinn.'
        if treatment == "flat_wage":
            if values["agent_fixed_pay"] > values["principal_return_target"]:
                return 'Die Pauschalzahlung an Spieler B übersteigt den erwarteten Gewinn.'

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
            body_text = "Sie sind Spieler B. Spieler A wird Ihnen in Kürze ein Angebot machen."
        else:
            body_text = "Spieler B wird Ihnen in Kürze antworten."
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
            return 'Ihr Transfer an Spieler C übersteigt den Gewinn, den Sie mit dem gewählten Aufwand erzielen.'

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
            return 'Ihr Transfer an Spieler C würden den Gewinn übersteigen, den Sie mit dem gewählten Aufwand erzielen würden.'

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
        is_paid = bool(player.round_number in C.PAYING_ROUNDS)
        player.payoff = is_paid * player.result / C.CONVERSION_RATE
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
             'payoff': float(sum(p.payoff for p in player.in_all_rounds()))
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
            'received': player.payoff - C.BASE_PAY,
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
            body_text = "Spieler A entscheidet derzeit über die Höhe Ihrer Bonuszahlung."
        else:
            body_text = "Spieler B wird Ihnen in Kürze antworten."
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
