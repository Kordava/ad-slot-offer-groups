# Ad Slot Offer Groups

A media planner can compare quotes for the same three-slot delivery profile. Synthetic offers A and B use [1.00, 2, 0] and [1.0, 2, 0]; they share a group. Offer C uses [0, 2, 1] and forms a separate group.

[Run and verify the demo](#run-and-verify-the-demo)

## Run and verify the demo

Verified on Linux with CPython 3.12.3, pip 24.0, and setuptools 80.9.0. The build interpreter needs setuptools 68 or newer. The installed command uses only the Python standard library.

Open Bash in the checkout root and install a wheel into a temporary environment. The commands below run the installed CLI from outside the checkout.

```bash
PROJECT="$(pwd)"
RUN_DIR="$(mktemp -d)"
python3.12 -m pip wheel --no-build-isolation --no-deps --wheel-dir "$RUN_DIR" .
python3.12 -m venv "$RUN_DIR/venv"
. "$RUN_DIR/venv/bin/activate"
python -m pip install --no-index --no-deps "$RUN_DIR"/*.whl
cd "$RUN_DIR"
```

```bash
ad-slot-offer-groups "$PROJECT/examples/offers.csv" > offers.json
python -c 'import json; r=json.load(open("offers.json")); assert [[(q["id"],q["price"]) for q in g["offers"]] for g in r] == [[("C","145.00")],[("A","150.00"),("B","165.75")]]; print("Two exact profiles, three original quotes")'
```

Each CSV row contains a unique offer ID, three nonnegative decimal slot values, and an original price. Groups sort by numeric profile and quotes sort by ID. Profile spelling comes from the first quote in that ID order. Price strings keep their input spelling.

## Engineering decision

Grouping by total delivery puts offers with different delivery schedules together. Grouping by raw text splits numerically equivalent slot values. The tuple of three exact Decimal values captures both numeric equality and slot position.

See the [implementation](src/ad_slot_offer_groups.py) and the [regression tests](tests/test_cli.py).

## Run the tests

Run the full suite from the same temporary directory with its environment active.

```bash
python -m unittest discover -s "$PROJECT/tests" -v
```
