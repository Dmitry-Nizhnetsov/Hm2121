#!/bin/bash

echo "=== Running all tests ==="
python -m src.main tests/config1.txt tests/out1.yaml
python -m src.main tests/config2.txt tests/out2.yaml
python -m src.main tests/config3.txt tests/out3.yaml
echo "=== Done ==="