from enum import Enum

class Order(Enum):
    ATTACK = "ATACAR"
    RETREAT = "RECUAR"

def opposite(order: Order) -> Order:
    return Order.RETREAT if order == Order.ATTACK else Order.ATTACK

# ─── Etapa 1: Simulação sem consenso garantido ───────────────────────────────

def simulate_naive(
    n_generals: int,
    traitor_ids: list[int],
    commander_id: int,
    commander_order: Order,
    *,
    verbose: bool = False,
):
    print("\n" + "="*60)
    print("ETAPA 1 – Simulação Ingênua (sem garantia de consenso)")
    print("="*60)
    print(f"Generais: {n_generals} | Traidores: {traitor_ids} | Comandante: G{commander_id}")
    print(f"Ordem do comandante: {commander_order.value}\n")

    received = {}  # general_id -> order received
    for g in range(n_generals):
        if g == commander_id:
            continue
        if commander_id in traitor_ids:
            # Traidor envia ordens opostas para metade dos generais
            sent = opposite(commander_order) if g % 2 == 0 else commander_order
        else:
            sent = commander_order
        received[g] = sent
        if verbose:
            print(f"  [LOG] G{commander_id} → G{g}: {sent.value}")

    print()
    decisions = {}
    for g in range(n_generals):
        if g == commander_id:
            decisions[g] = commander_order
            print(f"  G{g} (comandante{'*traidor*' if g in traitor_ids else ''}): {commander_order.value}")
            continue
        decision = received[g]
        decisions[g] = decision
        tag = " *traidor*" if g in traitor_ids else ""
        print(f"  G{g}{tag}: {decision.value}")

    loyal_decisions = [v for k, v in decisions.items() if k not in traitor_ids]
    consensus = len(set(loyal_decisions)) == 1
    print(f"\n  Consenso entre leais: {'✅ SIM' if consensus else '❌ NÃO'}")
    return decisions, consensus


# ─── Etapa 2: Algoritmo Oral Messages OM(m) ──────────────────────────────────

class OralMessages:
    def __init__(self, n_generals: int, traitor_ids: list[int], log_messages: bool = False):
        self.n = n_generals
        self.traitors = set(traitor_ids)
        self.log_messages = log_messages
        self.logs: list[str] = []

    def _is_traitor(self, gid):
        return gid in self.traitors

    def _send(self, sender, receiver, order, path):
        if self._is_traitor(sender):
            # Traidor alterna a ordem dependendo do receptor
            sent = opposite(order) if receiver % 2 == 0 else order
        else:
            sent = order
        route = " → ".join(f"G{x}" for x in path + [receiver])
        if self.log_messages:
            self.logs.append(f"  [LOG] {route}: {sent.value}")
        return sent

    def _majority(self, votes: list[Order]) -> Order:
        return (
            Order.ATTACK
            if votes.count(Order.ATTACK) >= len(votes) / 2
            else Order.RETREAT
        )

    def om(self, m: int, commander: int, lieutenants: list[int], order: Order) -> dict[int, Order]:
        """Retorna mapa {general_id: decision} para este subproblema (Lamport OM(m))."""
        if m == 0:
            result = {}
            for lt in lieutenants:
                received = self._send(commander, lt, order, [commander])
                result[lt] = received
            return result

        # Rodada 1: comandante envia a cada tenente
        from_commander: dict[int, Order] = {}
        for lt in lieutenants:
            from_commander[lt] = self._send(commander, lt, order, [commander])

        # Cada tenente j retransmite v_j via OM(m-1); o tenente i vota pela maioria de
        # { v_i } ∪ { o que i recebeu de cada j ≠ i }.
        result: dict[int, Order] = {}
        for lt in lieutenants:
            votes = [from_commander[lt]]
            for j in lieutenants:
                if j == lt:
                    continue
                others = [x for x in lieutenants if x != j]
                sub = self.om(m - 1, j, others, from_commander[j])
                votes.append(sub[lt])
            result[lt] = self._majority(votes)
        return result

    def run(self, commander: int, order: Order) -> dict[int, Order]:
        m = len(self.traitors)  # tolerância = número de traidores
        lieutenants = [g for g in range(self.n) if g != commander]
        decisions = self.om(m, commander, lieutenants, order)
        decisions[commander] = order
        return decisions


def simulate_om(
    n_generals: int,
    traitor_ids: list[int],
    commander_id: int,
    commander_order: Order,
    *,
    verbose: bool = False,
):
    print("\n" + "="*60)
    print("ETAPA 2 – Algoritmo Oral Messages OM(m)")
    print("="*60)
    m = len(traitor_ids)
    print(f"Generais: {n_generals} | Traidores: {traitor_ids} | m={m}")
    print(f"Comandante: G{commander_id} | Ordem: {commander_order.value}")
    print(f"Condição para consenso: n >= 3m+1 → {n_generals} >= {3*m+1}: {'✅' if n_generals >= 3*m+1 else '❌ INSUFICIENTE'}\n")

    om = OralMessages(n_generals, traitor_ids, log_messages=verbose)
    decisions = om.run(commander_id, commander_order)

    if verbose:
        for log in om.logs:
            print(log)

    print()
    for g in range(n_generals):
        tag = " *traidor*" if g in traitor_ids else ""
        role = " (comandante)" if g == commander_id else ""
        print(f"  G{g}{role}{tag}: {decisions[g].value}")

    loyal_decisions = [v for k, v in decisions.items() if k not in traitor_ids]
    consensus = len(set(loyal_decisions)) == 1
    print(f"\n  Consenso entre leais: {'✅ SIM' if consensus else '❌ NÃO'}")
    return decisions, consensus
