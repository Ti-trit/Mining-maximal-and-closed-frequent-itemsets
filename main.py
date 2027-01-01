import argparse

from data_loader import Data
from vertical_db import VerticalDB
from genmax import GenMax
from charm import Charm


ALGORITHMS = {
    "genmax": GenMax,
    "charm": Charm
}


def parse_arguments():
    parser = argparse.ArgumentParser(
        description="Ejecución de los algoritmos GenMax y CHARM."
    )

    parser.add_argument(
        "algorithm",
        choices=ALGORITHMS,
        help="Algoritmo que se desea ejecutar."
    )

    parser.add_argument(
        "dataset",
        type=str,
        help="Ruta al fichero con el conjunto de datos."
    )

    parser.add_argument(
        "min_sup",
        type=int,
        help="Soporte mínimo absoluto."
    )

    parser.add_argument(
        "--no-show",
        action="store_true",
        help="No mostrar los itemsets encontrados."
    )

    args = parser.parse_args()

    if args.min_sup <= 0:
        parser.error("El soporte mínimo debe ser un entero positivo.")

    return args


def execute_algorithm(args):
    # Cargar los datos
    data = Data(args.dataset)
    n_transactions = len(data.transactions)

    if args.min_sup > n_transactions:
        raise ValueError(
            "El soporte mínimo no puede superar el número de transacciones."
        )

    # Construir la representación vertical
    vertical_db = VerticalDB(data.transactions)

    # Ejecutar el algoritmo seleccionado
    algorithm = ALGORITHMS[args.algorithm](vertical_db, args.min_sup)

    return algorithm.run(), n_transactions


def show_results(args, results, n_transactions):
    print("\n========== RESULTADOS ==========")
    print(f"Algoritmo: {args.algorithm.upper()}")
    print(f"Dataset: {args.dataset}")
    print(f"Número de transacciones: {n_transactions}")
    print(f"Soporte mínimo: {args.min_sup}")
    print(f"Itemsets encontrados: {len(results)}")

    if not args.no_show:
        print("--------------------------------")
        for itemset in sorted(results, key=lambda x: (len(x), sorted(x))):
            print(sorted(itemset))

    print("================================")


def main():
    args = parse_arguments()

    results, n_transactions = execute_algorithm(args)

    show_results(args, results, n_transactions)


if __name__ == "__main__":
    main()