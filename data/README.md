# Example Data Files

This directory contains example input files for testing CyteOnto's term mapping functionality.

## Files

### `example_cell_types.txt`
Simple text file with one cell type per line. Use with the `load_from_text()` function in the notebook.

### `example_cell_types.json`
JSON file with cell types in an array. Use with the `load_from_json()` function in the notebook.

### `example_cell_types.csv`
CSV file with cell types and additional metadata (cluster IDs and cell counts). Use with the `load_from_csv()` function in the notebook.

## Usage

See `/notebooks/map_terms_to_cl.ipynb` for examples of how to load these files.

### Example: Loading from text file
```python
my_terms = load_from_text("../data/example_cell_types.txt")
```

### Example: Loading from JSON
```python
my_terms = load_from_json("../data/example_cell_types.json", key="cell_types")
```

### Example: Loading from CSV
```python
my_terms = load_from_csv("../data/example_cell_types.csv", column="cell_type")
```

## Creating Your Own Files

You can create your own input files in any of these formats with your cell type annotations.