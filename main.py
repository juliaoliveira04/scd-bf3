import argparse
import atexit
import sys

from byzantine import Order, simulate_naive, simulate_om

SEPARATOR = "\n" + "━" * 60 + "\n"


class Tee:
    """Escreve em vários streams (ex.: terminal + ficheiro)."""

    def __init__(self, *streams):
        self.streams = streams

    def write(self, data):
        for s in self.streams:
            s.write(data)
            s.flush()

    def flush(self):
        for s in self.streams:
            s.flush()


def cenario(titulo, n, traidores, comandante, ordem, *, verbose: bool):
    print(SEPARATOR)
    print(f"  CENÁRIO: {titulo}")
    simulate_naive(n, traidores, comandante, ordem, verbose=verbose)
    simulate_om(n, traidores, comandante, ordem, verbose=verbose)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Problema dos Generais Bizantinos – BF3",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemplos:
  python main.py              # resumo (sem cada linha [LOG])
  python main.py -v           # listar todas as mensagens [LOG]
  python main.py -o saida.txt # resumo no terminal + cópia no ficheiro
  python main.py -v -o full.txt
""".strip(),
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Listar cada linha [LOG] (saída longa, ex. n=7, m=2)",
    )
    parser.add_argument(
        "-o",
        "--output",
        metavar="FILE",
        help="Gravar uma cópia de toda a saída neste ficheiro (podes abrir no editor)",
    )
    args = parser.parse_args()

    if args.output:
        orig_stdout = sys.stdout
        log_fp = open(args.output, "w", encoding="utf-8")
        tee_out = Tee(orig_stdout, log_fp)
        sys.stdout = tee_out

        def _close_log():
            tee_out.flush()
            sys.stdout = orig_stdout
            log_fp.close()

        atexit.register(_close_log)

    verbose = args.verbose

    print("╔══════════════════════════════════════════════════════════╗")
    print("║       PROBLEMA DOS GENERAIS BIZANTINOS – BF3             ║")
    print("╚══════════════════════════════════════════════════════════╝")

    # ── Cenário 1: Comandante leal, 1 traidor (n=4, m=1 → 4 >= 4 ✅) ──
    cenario(
        titulo="Comandante leal + 1 traidor (n=4, m=1) → CONSENSO ESPERADO",
        n=4,
        traidores=[2],
        comandante=0,
        ordem=Order.ATTACK,
        verbose=verbose,
    )

    # ── Cenário 2: Comandante traidor, leais n=4, m=1 (só G0 traidor) ──
    cenario(
        titulo="Comandante traidor, leais (n=4, m=1) → FALHA INGÊNUA / OM com consenso leal",
        n=4,
        traidores=[0],
        comandante=0,
        ordem=Order.ATTACK,
        verbose=verbose,
    )

    # ── Cenário 3: 2 traidores, n insuficiente (n=5, precisa n>=7) ──
    cenario(
        titulo="2 traidores, n=5 (insuficiente, precisa n>=7) → FALHA ESPERADA",
        n=5,
        traidores=[1, 3],
        comandante=0,
        ordem=Order.RETREAT,
        verbose=verbose,
    )

    # ── Cenário 4: 2 traidores, n suficiente (n=7) ──
    cenario(
        titulo="2 traidores, n=7 (suficiente) → CONSENSO ESPERADO",
        n=7,
        traidores=[1, 3],
        comandante=0,
        ordem=Order.RETREAT,
        verbose=verbose,
    )

    # ── Cenário 5: Sem traidores ──
    cenario(
        titulo="Sem traidores (n=4) → CONSENSO TOTAL",
        n=4,
        traidores=[],
        comandante=0,
        ordem=Order.ATTACK,
        verbose=verbose,
    )

    print(SEPARATOR)
    print("  FIM DOS EXPERIMENTOS")
    print(SEPARATOR)
