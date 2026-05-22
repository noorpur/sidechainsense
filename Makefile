.PHONY: install run laptop test report annotate explain tune

install:
	pip install -e ".[dev]"

run:
	bash scripts/run_full_pipeline.sh configs/default.yaml

laptop:
	bash scripts/run_laptop_pipeline.sh

test:
	pytest -q

tune:
	python3 -m sidechainsense.tune --config configs/default.yaml

report:
	python3 -m sidechainsense.report --config configs/default.yaml

annotate:
	python3 -m sidechainsense.agent annotate --config configs/default.yaml --pdb-id 1UBQ --output results/example_annotations.csv

explain:
	python3 -m sidechainsense.agent explain --config configs/default.yaml --pdb-id 1UBQ --chain A --residue 13
