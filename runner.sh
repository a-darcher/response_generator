#!/bin/bash -- expects conda env install as editable env 
# runs the generator to produce Set 2, or any other config outside of the grid-based sampling

if [ -z "$1" ]; then
  echo "Usage: $0 <DATASET_DIR>"
  exit 1
fi

DATASET_DIR="$1"

if [ ! -d "$DATASET_DIR" ]; then
  echo "Error: Directory '$DATASET_DIR' does not exist."
  exit 1
fi

for config in "$DATASET_DIR"/*.yaml; do
   echo "$config"
   python3 -m response_generator.pipeline.simulator --config "$config"
done