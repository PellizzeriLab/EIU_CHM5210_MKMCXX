# EIU CHM5210: Run MKMCXX in your browser

This repository lets you run [MKMCXX](https://www.mkmcxx.nl/) simulations
without installing Python or other software. You will use a free
[Binder](https://mybinder.org/) computer in your web browser.

## 1. Start Binder

Open the course Binder launcher directly:

<https://mybinder.org/v2/gh/PellizzeriLab/EIU_CHM5210_MKMCXX/main>

Wait for the JupyterLab window to open.

## 2. Upload your input file

In JupyterLab:

1. Click the **Upload files** button (up-arrow) near the top-left.
2. Choose your MKMCXX input file ending in `.mkx`.
3. Double-click the uploaded file to check that it is in the main folder.

You can start with one of the prepared files in `examples`, especially
`examples/co-ox-simple.mkx`. Do not change the `output` folder to a folder
that already contains results unless you intend to replace those results.

## 3. Run the simulation

Open **File > New > Terminal** in JupyterLab, then copy and paste this command.
Replace `YOUR_FILE.mkx` with the name of your uploaded file:

```bash
chmod +x bin/mkmcxx
./bin/mkmcxx -i YOUR_FILE.mkx -f
```

Press **Enter** after each line and wait for `All done!` (larger examples may
take several minutes). Binder may not preserve the executable permission when
it checks out the repository, so the first command fixes the
`Permission denied` message. The input file determines the results folder. For example,
`co-ox-simple.mkx` creates `results_co_ox_simple`.

## 4. View the results

When the simulation finishes, expand the new results folder in the left
JupyterLab file browser. The most useful file is usually `results.h5`.

To make plots, open **File > New > Notebook**, choose the Python kernel, and
open `analysis/mkmcxx_results_analysis.ipynb`. Change `RESULTS_FILE` near the
top to point to your results file, then choose **Run > Run All Cells**. The
notebook makes the main plots automatically. Alternatively, paste the plotting
examples from the
[MKMCXX results and interpretation tutorial](https://www.mkmcxx.nl/tutorials/basic_simulation/#results-plotting-and-interpretation).
Change only the filename in the examples to point to your results file, for
example:

```python
import h5py
import matplotlib.pyplot as plt

with h5py.File("results_co_ox_simple/results.h5", "r") as file:
    data = file["aggregated/kinetics/concentrations"]
    values = data[:]
    labels = data.attrs["column_labels"]
    for column in range(1, values.shape[1]):
        label = labels[column].decode() if isinstance(labels[column], bytes) else labels[column]
        if "*" in label:
            plt.plot(values[:, 0], values[:, column], "-o", label=label)
    plt.xlabel("Temperature [K]")
    plt.ylabel("Surface concentration [-]")
    plt.grid(linestyle="--")
    plt.legend()
    plt.show()
```

The tutorial also provides ready-to-copy plots for turnover frequency,
reaction orders, apparent activation energy, and degree of rate control.

## Prepared examples

| File | What it demonstrates |
| --- | --- |
| `basic.mkx` | Small CO oxidation temperature sweep |
| `co-ox-simple.mkx` | Compact CO oxidation example |
| `co-ox.mkx` | Extended CO oxidation mechanism |
| `co-methanation.mkx` | CO methanation and TDRC analysis |
| `steady-state.mkx` | Direct steady-state calculation |
| `package-smoke.mkx` | Small test that runs quickly |

These `.mkx` files are for MKMCXX v3.

## If something goes wrong

- **`No such file`**: check the spelling and capitalization of the filename.
- **Results already exist**: keep `-f` in the command to allow replacement.
- **The run is still working**: wait for `All done!`; do not close Binder.
- **Binder stopped**: relaunch Binder and upload the input file again.
