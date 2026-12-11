""" 
matlab.io
=========

Helper functions for making pandas DataFrames Matlab-interpretable. 

Use:
----
...
dataset = pd.concat((df_nc, df_c))
dataset_randomized = dataset.sample(frac=1, random_state=rng.integers(1e9)).reset_index(drop=True)

mat_dict = {col: dataset_randomized[col].to_numpy() for col in dataset_randomized.columns}

cell_cols = ["rasters", "supp_rasters"]  # adjust as needed
matdict = force_cells_for_columns(dataset_randomized, cell_cols)

savemat(path_save / f"{datetime.today().strftime('%Y-%m-%d')}_{int(n_samples)}_simulated_responses.mat", mat_dict)
"""
from pathlib import Pah


import numpy as np
from scipy.io import savemat

def normalize_trials(x):
    """Force common trial format.

    Args:
        x (list-like): set of trials

    Returns:
        np.array: np.array of trials shaped to have at least one dimension
    """
    if x is None:
        return []
    if isinstance(x, (list, tuple)):
        return [np.atleast_1d(np.asarray(t, float)) for t in x]
    if isinstance(x, np.ndarray):
        return [np.atleast_1d(x.astype(float))]

    return [np.atleast_1d(np.asarray(x, float))]

def inner_cell_row(trials):
    """Forces trials to have cell-like format. 

    Args:
        trials (np.array): at least 1D numpy array

    Returns:
        np.array: 1xK array, where each element along the array is a trial
    """
    K = max(1, len(trials))
    cell = np.empty((1, K), dtype=object)
    if len(trials) == 0:
        cell[0, 0] = np.array([], float)  
    else:
        for j, t in enumerate(trials):
            cell[0, j] = np.asarray(t, float)  
    return cell

def force_cells_for_columns(df, cell_cols):
    """Format an existing DataFrame to a Matlab-friendly format.

    Args:
        df (pd.DataFrame): simulated data
        cell_cols (list of strings): columns to be reformatted

    Returns:
        pd.DataFrame: DataFrame with data columns modified to maintain cell structure when imported to Matlab
    """
    out = {}
    n = len(df)

    for c in df.columns.difference(cell_cols):
        out[c] = df[c].to_numpy()

    for c in cell_cols:
        col = np.empty((n, 1), dtype=object)
        for i, x in enumerate(df[c].tolist()):
            trials = normalize_trials(x)
            col[i, 0] = inner_cell_row(trials)
        out[c] = col
    return out

##################
# for the simulator pipeline
# helpers for converting to a matlab-friendly format

def _is_sequence(x):
    return isinstance(x, (list, tuple, np.ndarray))

def _as_numeric_vector(x):
    """Convert x to a 1D float vector (numpy array)."""
    v = np.asarray(x, dtype=float).ravel()
    return v

def _as_cell_of_scalars(x):
    """Convert 1D numeric x -> numpy object array of python floats (cell-of-scalars)."""
    v = np.asarray(x, dtype=float).ravel()
    return np.array([float(z) for z in v], dtype=object)

def _as_cell_of_vectors(seq):
    """Sequence of segments -> object array of 1D float vectors (a cell of vectors)."""
    out = np.empty(len(seq), dtype=object)
    for i, seg in enumerate(seq):
        out[i] = _as_numeric_vector(seg)
    return out




def _force_matlab_cell_structure(df, col="rasters"):
    src = df[col].to_numpy(dtype=object)

    # Outer cell: one entry per trial
    out = np.empty(src.shape[0], dtype=object)

    for i, r in enumerate(src):
        if r is None:
            out[i] = np.empty(0, dtype=object)
            continue

        # If r is a numpy array with dtype != object and ndim == 1: it's flat numeric
        if isinstance(r, np.ndarray) and r.dtype != object:
            out[i] = _as_cell_of_scalars(r)
            continue

        # If r is a list/tuple or object-array, decide whether it’s nested:
        # nested means: at least one element is itself a sequence/array (and not a string)
        if _is_sequence(r):
            # Make it easy to iterate elements (works for list/tuple/object-array)
            elems = list(r)

            nested = any(_is_sequence(e) and not isinstance(e, (str, bytes)) for e in elems)

            if nested:
                # Preserve grouping: cell of vectors
                out[i] = _as_cell_of_vectors(elems)
            else:
                # Flat: cell of scalars
                out[i] = np.array([float(e) for e in elems], dtype=object)
            continue

        # Fallback: scalar
        out[i] = np.array([float(r)], dtype=object)

    mat_dict = {c: df[c].to_numpy() for c in df.columns}
    mat_dict[col] = out
    return mat_dict

def parse_save_by_language(cfg, save_path, df, fname):
    if cfg.save_language == "python":
        df.to_parquet(save_path / f"{fname}.parquet")
    elif cfg.save_language == "matlab":
        mat_dict = _force_matlab_cell_structure(df)
        savemat(save_path / f"{fname}.mat", {"data": mat_dict})
    elif cfg.save_language == "both":
        df.to_parquet(save_path / f"{fname}.parquet")

        # force cell structure for single-spike trials
        mat_dict = _force_matlab_cell_structure(df)

        savemat(save_path / f"{fname}.mat", {"data": mat_dict})